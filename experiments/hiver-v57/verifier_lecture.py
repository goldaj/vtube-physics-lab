"""Vérification facultative hors ligne des films et du lecteur, après encodage."""

import argparse
import json
from pathlib import Path
import subprocess
import time
from playwright.sync_api import sync_playwright
from lecteur import digest, read

EXPORTS = [("Comparatif-Jade-Hiver", 1920, 1080, 1590), ("Plans-synchronises", 2560, 1440, 1470)]


def check_stream(root, name, w, h, count):
    movie = root / (name + ".mp4")
    side = movie.with_suffix(".json")
    if not side.is_file():
        side = root / "donnees" / side.name
    report = read(side)
    assert report["frames"] == count and digest(movie) == report["sha256"]
    data = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,avg_frame_rate,duration,nb_frames,pix_fmt,color_space",
                "-of",
                "json",
                str(movie),
            ]
        )
    )
    (stream,) = data["streams"]
    assert stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "30/1"
    assert stream["color_space"] == "bt709" and stream["pix_fmt"] == "yuv420p"
    assert [stream["width"], stream["height"], int(stream["nb_frames"])] == [w, h, count]
    assert abs(float(stream["duration"]) - count / 30) < 0.001
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-i",
            str(movie),
            "-map",
            "0:v:0",
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print(name, count, "images décodées", report["sha256"], flush=True)


def check_page(root, chrome, proof=None):
    errors = []
    with (
        sync_playwright() as pw,
        pw.chromium.launch(
            headless=True,
            executable_path=str(chrome),
            args=[
                "--disable-background-networking",
                "--no-first-run",
                "--disable-extensions",
                "--disable-component-update",
            ],
        ) as browser,
    ):
        with browser.new_context(
            viewport={"width": 1280, "height": 800}, reduced_motion="reduce"
        ) as ctx:
            page = ctx.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.set_default_timeout(12000)
            page.goto((root / "Comparer.html").as_uri())

            def wait_video(condition, arg=None):
                deadline = time.monotonic() + 12
                while not page.evaluate(condition, arg):
                    if time.monotonic() > deadline:
                        raise TimeoutError(condition)
                    page.wait_for_timeout(40)

            wait_video("()=>source.readyState>=2||!!source.error")
            print(
                "Lecteur",
                browser.version,
                page.evaluate(
                    "[source.videoWidth,source.videoHeight,source.duration,source.error?.code]"
                ),
            )
            assert not page.is_visible("#help")

            def move(i):
                wait_video(
                    "f=>!source.seeking && source.readyState>=2 && Math.floor(source.currentTime*30)===f",
                    i,
                )

            page.locator("#timeline").evaluate(
                "el=>{el.value=122;el.dispatchEvent(new Event('input'))}"
            )
            move(122)
            if proof:
                page.screenshot(path=str(proof / "lecture.png"))
            page.click("#prev")
            move(121)
            page.click("#next")
            move(122)
            page.select_option("#a", "2")
            assert page.input_value("#b") == "0"
            page.click("#swap")
            assert page.input_value("#b") == "2"
            page.click("#bow")
            page.select_option("#speed", ".5")
            page.click("#idle")
            move(390)
            page.click("#play")
            wait_video("()=>source.currentTime>13.24")
            page.click("#play")
            assert page.evaluate("source.paused && source.playbackRate===0.5")
            page.click("#test")
            move(0)
            page.click("#cue")
            wait_video("()=>source.currentTime>3.32")
            page.click("#play")
            if proof:
                page.screenshot(path=str(proof / "lecture-detail.png"))
            page.click("#blind")
            assert not page.is_visible("#a")
            for answer in [0, -1, 1, 1, -1, 0]:
                page.click(f'[data-answer="{answer}"]')
            rows = page.locator("#results tr").evaluate_all(
                "r=>r.map(t=>[...t.cells].map(c=>c.textContent))"
            )
            assert len({tuple(sorted(x[:2])) for x in rows}) == 6
            assert all(len({row[i] for row in rows}) == 4 for i in [0, 1])
            assert [r[2] for r in rows] == [
                rows[0][0],
                "Égalité",
                rows[2][1],
                rows[3][1],
                "Égalité",
                rows[5][0],
            ]
            page.click("#report button")
            assert page.is_visible("#a") and page.input_value("#b") == "2"
            for w, h in [(1280, 720), (820, 600), (390, 820)]:
                page.set_viewport_size({"width": w, "height": h})
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
            if proof:
                page.screenshot(path=str(proof / "lecture-mobile.png"))
            assert not errors, errors
    print("Lecture, images adjacentes, échange, ralenti et six paires simulées vérifiés.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("chrome", type=Path, help="Chromium disposant du décodeur H.264")
    p.add_argument("--proof", type=Path)
    p.add_argument("--page-only", action="store_true")
    args = p.parse_args()
    if not args.page_only:
        for export in EXPORTS:
            check_stream(args.folder, *export)
    check_page(args.folder, args.chrome, args.proof)
