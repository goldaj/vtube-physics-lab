"""Neutral geometry from the supplied model via its owner's local Cubism Core.

No editor or asset conversion is involved. Keep the samples and caches private.
"""

from pathlib import Path
import base64
import hashlib
import json

READ = """async ({encoded,prefix}) => {
  const core = globalThis.Live2DCubismCore;
  if (!core) throw Error("Cubism Core not loaded");
  const buffer = Uint8Array.from(atob(encoded), c=>c.charCodeAt(0)).buffer;
  const moc = core.Moc.fromArrayBuffer(buffer);
  if (!moc) throw Error("Core cannot load this model");
  const model = core.Model.fromMoc(moc);
  if (!model) throw Error("Core cannot create model");
  try {
    model.update();
    const d=model.drawables;
    const order=model.getRenderOrders?.() || d.renderOrders;
    const geo=d.ids.map((name,i)=>{
      if (!name.startsWith(prefix)) throw Error("Wrong drawable prefix: "+name);
      return {n:name.slice(prefix.length),i,tex:d.textureIndices[i],
        v:Array.from(d.vertexPositions[i]), uv:Array.from(d.vertexUvs[i]),
        tri:Array.from(d.indices[i]),masks:Array.from(d.masks[i]||[]),o:d.opacities[i],z:order[i]};
    });
    const c=model.canvasinfo;
    const info=Object.fromEntries(["CanvasWidth","CanvasHeight","CanvasOriginX","CanvasOriginY",
      "PixelsPerUnit"].map(key=>[key,c[key]]));
    return {prefix,geo,info,p:model.parameters.ids};
  } finally { model.release(); moc._release?.(); }
}"""


def read_moc(moc, core, *, prefix="", cache=None, browser=None):
    """Sample each MOC + Core + prefix combination just once."""
    binary = Path(moc).read_bytes()
    core = Path(core)
    digest = hashlib.sha256(binary).hexdigest()
    namespace = hashlib.sha256(core.read_bytes() + prefix.encode()).hexdigest()[:16]
    path = Path(cache) / f"bind-v2-{namespace}-{digest}.json" if cache else None
    if path and path.is_file():
        value = json.loads(path.read_text("utf-8"))
        if value["sha256"] != digest or value["prefix"] != prefix:
            raise ValueError("inconsistent cached bind pose")
        return value

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw, pw.chromium.launch(
        executable_path=str(browser) if browser else None,
        headless=True,
        args=["--disable-background-networking", "--no-first-run"],
    ) as engine:
        page = engine.new_page(service_workers="block")
        page.route("**/*", lambda route: route.abort())
        page.add_script_tag(path=str(core))
        page.wait_for_function(
            "()=>globalThis.Live2DCubismCore?.Moc?.fromArrayBuffer instanceof Function", timeout=10000
        )
        data = page.evaluate(READ, {"encoded": base64.b64encode(binary).decode(), "prefix": prefix})
    data["sha256"] = digest
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False), "utf-8")
    return data
