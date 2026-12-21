"""Lecteur d'étude local, limité aux fichiers de recette et au SDK installé."""

from contextlib import contextmanager
import hashlib
from http.server import ThreadingHTTPServer
import json
import mimetypes
import os
import re
from pathlib import Path
import sys
import threading
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@contextmanager
def viewer(repo, sdk, chromium, bundle=None, *, studio=False, sink=None):
    """Le serveur sur boucle locale s'éteint en quittant le contexte, même en cas d'erreur."""
    from playwright.sync_api import sync_playwright

    sys.path.insert(0, str(repo / "tools"))
    import jade_r21_visual_qa as qa

    def page_fixture():
        if studio:
            scripts = (
                "pixi.min.js",
                "pixi-unsafe-eval.min.js",
                "live2dcubismcore.min.js",
                "cubism4.min.js",
            )
            return (
                "<!doctype html><meta charset=utf-8>"
                "<meta http-equiv='Content-Security-Policy' "
                "content=\"default-src 'self' blob: data:; script-src 'self' 'unsafe-inline' 'unsafe-eval'\">"
                + "".join(f'<script src="/vendor/{name}"></script>' for name in scripts)
                + "<script>Live2DCubismCore.Memory.initializeAmountOfMemory(96*1024*1024)</script>"
                '<img id="portrait-bedroom" src="/assets/room-bedroom-portrait.avif">'
            ).encode()
        src = qa.html_page()
        start = b"<script src='/assets/avatar.js'>"
        init = b"<script>Live2DCubismCore.Memory.initializeAmountOfMemory(96*1024*1024)</script>"
        if src.count(start) != 1:
            raise ValueError("Page de recette incompatible")
        return src.replace(start, init + start)

    class Handler(qa.handler_for(sdk, page_fixture)):
        def do_POST(self):
            if not (
                studio
                and sink
                and self.path == "/rgba"
                and self.headers.get("Origin") == base[:-1]
                and self.headers.get("Content-Type") == "application/octet-stream"
            ):
                return self.send_error(403)
            if int(self.headers.get("Content-Length", 0)) != sink.frame_size:
                return self.send_error(400)
            data = self.rfile.read(sink.frame_size)
            sink.put(int(self.headers["X-Frame"]), data)
            self.send_response(204)
            self.end_headers()

        def do_GET(self):
            try:
                self.serve()
            except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
                # The renderer can cancel pending decorative media on teardown.
                self.close_connection = True

        def serve(self):
            path = urlparse(self.path).path
            if bundle is not None and path.startswith("/experiment/"):
                rel = path.removeprefix("/experiment/")
                target = (bundle / rel).resolve()
                if not target.is_relative_to(bundle.resolve()) or not target.is_file():
                    return self.send_error(404)
                data = target.read_bytes()
                self.send_response(200)
                self.send_header(
                    "Content-Type",
                    mimetypes.guess_type(target.name)[0] or "application/octet-stream",
                )
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            return super().do_GET()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    base = f"http://127.0.0.1:{server.server_port}/"
    try:
        video_flags = (
            ["--enable-gpu", "--use-angle=d3d11"]
            if studio and os.getenv("HIVER_D3D") == "1"
            else ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
        )
        with (
            sync_playwright() as pw,
            pw.chromium.launch(
                executable_path=str(chromium),
                headless=True,
                args=video_flags
                + [
                    "--disable-background-networking",
                    "--no-first-run",
                    "--disable-extensions",
                    "--disable-component-update",
                    "--renderer-process-limit=1",
                ],
            ) as browser,
        ):
            with browser.new_context(
                viewport={"width": 720, "height": 1280},
                device_scale_factor=1,
                service_workers="block",
            ) as ctx:
                page = ctx.new_page()
                errors = []
                page.on("pageerror", lambda exc: errors.append(str(exc)[:240]))
                page.set_default_timeout(120_000)
                # Expose only the existing test renderer. This is served in memory.
                src = (qa.WEB / "avatar.js").read_text("utf-8")
                marker = "target.appendChild(pixi.view);"
                if src.count(marker) != 1:
                    raise ValueError("Le point de montage du lecteur a changé")
                if not studio:
                    ctx.route(re.compile("^(?!" + re.escape(base) + ")"), lambda r: r.abort())
                    page.route(
                        base + "assets/avatar.js",
                        lambda r: r.fulfill(
                            body=src.replace(marker, "window.stageApp=pixi; " + marker),
                            content_type="application/javascript",
                        ),
                    )
                page.goto(base, wait_until="domcontentloaded", timeout=120_000)
                if studio:
                    page.evaluate("""async()=>{
                      await document.getElementById("portrait-bedroom").decode();
                      window.stageApp=new PIXI.Application({width:512,height:512,autoStart:false,
                        backgroundAlpha:0,antialias:true,resolution:1,autoDensity:false});
                      window.master=await PIXI.live2d.Live2DModel.from("/models/next/Jade.model3.json",
                        {autoUpdate:false,autoInteract:false,motionPreload:"NONE"});
                      master.autoUpdate=false;
                      master.anchor.set(.5,.5);
                      window.system=master.internalModel;
                      window.native=system.coreModel;
                      window.hub=native.getModel();
                      if(!native.getDrawableRenderOrders()) {
                        if(hub.getRenderOrders?.()?.length!==native.getDrawableCount())
                          throw Error("Incompatible render order");
                        native.getDrawableRenderOrders=()=>hub.getRenderOrders();
                      }
                      stageApp.stop();
                      PIXI.Ticker.shared.stop();
                    }""")
                    yield page
                    if errors:
                        raise RuntimeError(errors)
                    return
                page.wait_for_function(
                    "window.JadeAvatar?.state.status==='ready' && !!window.__qaModel"
                )
                if not page.evaluate("JadeAvatar.setOutfit('winter')"):
                    raise ValueError("Échec du choix de tenue")
                page.wait_for_function(
                    "__qaModel.internalModel.coreModel.getParameterValueById('ParamJadeOutfit')===3"
                )
                page.evaluate("""() => {
                    PIXI.Ticker.shared.stop();
                    stageApp.stop();
                    stageApp.resizeTo=null;
                    __qaModel.autoUpdate = false;
                    window.master = __qaModel;
                    window.system = master.internalModel;
                    window.native = system.coreModel;
                    window.hub = native.getModel();
                }""")
                yield page
                if errors:
                    raise RuntimeError(errors)
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=3)


if __name__ == "__main__":
    with viewer(*map(Path, sys.argv[1:4])) as page:
        print(
            page.evaluate("""() => ({
            pixi: PIXI.VERSION, motion: !!system.motionManager, physics: !!system.physics,
            params:hub.parameters.ids.length, drawables:hub.drawables.ids.length,
            physicsMethods: Object.getOwnPropertyNames(Object.getPrototypeOf(system.physics)),
            ctor: Object.getOwnPropertyNames(system.physics.constructor),
            core: typeof native.update, render: typeof master.draw,
            area:[master.width/master.scale.x,master.height/master.scale.y]
        })""")
        )
