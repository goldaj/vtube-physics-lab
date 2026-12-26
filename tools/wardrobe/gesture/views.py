"""Build offline inspection tools. Data and images remain local to the operator."""

import base64
import html
import json
from pathlib import Path
from .motion import CHANNELS, RANGES
from .production import HERE, load, write


def studio(profile, clips, data, sample, output):
    # Reuse the production reader. The private page only needs a compact set of
    # triangles, sample positions, and the original draw order. No textures.
    use = {k for a in data["arms"] for k in [a["skin"], *(p["src"] for p in a["panels"])]}
    use.update(data["wings"])
    use.update(c["mesh"] for clip in data["clips"].values() for c in clip.get("contacts", ()))
    geo = [
        {k: m[k] for k in (["n", "v", "tri", "z", "o"] if m["n"] in use else ["n", "z", "o"])}
        for m in sample["geo"]
    ]
    payload = dict(profile=profile, clips=clips, data=data, geo=geo, ranges=RANGES, channels=CHANNELS)
    page = (HERE / "studio.html").read_text("utf-8")
    page = page.replace("/* reader */", (HERE / "articulation.js").read_text("utf-8"))
    page = page.replace("/* editor */", (HERE / "studio.js").read_text("utf-8"))
    page = page.replace(
        "/* session */", json.dumps(payload, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    )
    write(output, page.encode())


def sheet(source, output):
    """Save an independent gallery. Each frame carries its capture parameters."""
    root = Path(source).resolve().parent
    records = load(source)
    if not isinstance(records, list) or not records:
        raise ValueError("expected a non-empty image list")
    cards = []
    for frame in records:
        path = (root / frame["image"]).resolve()
        if not path.is_relative_to(root) or path.suffix.lower() != ".png":
            raise ValueError("only captured PNGs in the session are accepted")
        image = path.read_bytes()
        if not image.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("capture must be PNG")
        url = "data:image/png;base64," + base64.b64encode(image).decode()
        replay = frame["replay"]
        if not (
            isinstance(replay.get("id"), str)
            and replay["id"]
            and isinstance(replay.get("ms"), int)
            and replay["ms"] >= 0
        ):
            raise ValueError("missing replay key")
        detail = html.escape(json.dumps(replay, ensure_ascii=False, indent=2))
        name = html.escape(frame.get("title") or replay["id"])
        issue = html.escape(", ".join(frame.get("issues", [])))
        note = html.escape(frame.get("note", ""))
        cards.append(
            f'<article data-issue="{int(bool(issue))}"><button class="photo" aria-label="Agrandir {name}"><img '
            f'src="{url}" alt="{name}"></button><h2>{name}</h2><p>{replay["ms"]} ms · {note}</p>'
            f"<strong>{issue}</strong><details><summary>Rejouer</summary><pre>{detail}</pre></details></article>"
        )
    page = (HERE / "sheet.html").read_text("utf8").replace("<!-- cases -->", "\n".join(cards))
    write(output, page.encode("utf-8"))
