"""Local Cubism Core adapter and software renderer for static registration checks.

Based on the project's render_jade_art_review and inspect_jade_moc3_runtime tools.
A locally installed Core is required. This module does not include or launch VTS.
"""
from __future__ import annotations

import ctypes as C
from dataclasses import dataclass

import numpy as np
from PIL import Image


class Vec2(C.Structure):
    _fields_ = [("x", C.c_float), ("y", C.c_float)]


def _aligned(size: int, alignment: int = 64):
    owner = C.create_string_buffer(size + alignment)
    return owner, (C.addressof(owner) + alignment - 1) & ~(alignment - 1)


def _ids(pointer, count):
    return [pointer[i].decode("utf-8") for i in range(count)]


VP, IP, FP, BP = C.c_void_p, C.c_int, C.c_float, C.c_ubyte


def bind(dll, name, args, out):
    fn = getattr(dll, "csm" + name)
    fn.argtypes, fn.restype = args, out
    return fn

@dataclass
class Drawable:
    name: str
    positions: np.ndarray
    uvs: np.ndarray
    triangles: np.ndarray
    texture: int
    opacity: float
    flags: int
    masks: tuple[int, ...]
    order: int

class CoreModel:
    def __init__(self, model_path, core_path):
        self.dll = C.CDLL(str(core_path))
        data = model_path.read_bytes()
        if data[:4] != b"MOC3" or len(data) < 64 or data[4] > self.dll.csmGetLatestMocVersion():
            raise ValueError(f"Missing, LFS pointer or unsupported MOC version: {model_path.name}")
        self.moc_owner, address = _aligned(len(data))
        C.memmove(address, data, len(data))
        moc = bind(self.dll, "ReviveMocInPlace", [VP, C.c_uint], VP)(address, len(data))
        if not moc:
            raise ValueError(f"Core cannot open this MOC: {model_path}")
        nbytes = bind(self.dll, "GetSizeofModel", [VP], C.c_uint)(moc)
        self.model_owner, address = _aligned(nbytes)
        self.model = bind(self.dll, "InitializeModelInPlace", [VP, VP, C.c_uint], VP)(moc, address, nbytes)
        if not self.model:
            raise ValueError("Core could not initialize model")
        self.n_params = self.get("ParameterCount", IP)
        self.param_ids = _ids(self.get("ParameterIds", C.POINTER(C.c_char_p)), self.n_params)
        self.param_defaults = self.params("DefaultValues").copy()
        self.param_min = self.params("MinimumValues")
        self.param_max = self.params("MaximumValues")
        self.canvas, self.origin, self.ppu = Vec2(), Vec2(), FP()
        bind(self.dll, "ReadCanvasInfo", [VP, C.POINTER(Vec2), C.POINTER(Vec2), C.POINTER(FP)], None)(
            self.model, C.byref(self.canvas), C.byref(self.origin), C.byref(self.ppu)
        )
        self.n_drawables = self.get("DrawableCount", IP)
        self.names = _ids(self.get("DrawableIds", C.POINTER(C.c_char_p)), self.n_drawables)

    def get(self, name, out):
        return bind(self.dll, "Get" + name, [VP], out)(self.model)

    def params(self, suffix):
        return np.ctypeslib.as_array(self.get("Parameter" + suffix, C.POINTER(FP)), shape=(self.n_params,))

    def draw_orders(self):
        """Draw priorities before Cubism converts them to a contiguous render order."""
        orders = self.get("DrawableDrawOrders", C.POINTER(IP))
        return np.ctypeslib.as_array(orders, shape=(self.n_drawables,)).copy()

    def drawables(self, pose):
        vals = self.params("Values")
        vals[:] = self.param_defaults
        applied = {}
        for name, val in pose.items():
            if name not in self.param_ids:
                raise ValueError(f"Unknown parameter {name}")
            i = self.param_ids.index(name)
            vals[i] = np.clip(val, self.param_min[i], self.param_max[i])
            applied[name] = round(float(vals[i]), 5)
        bind(self.dll, "UpdateModel", [VP], None)(self.model)

        def series(name, ctype=IP):
            return np.ctypeslib.as_array(self.get("Drawable" + name, C.POINTER(ctype)), shape=(self.n_drawables,))

        positions = self.get("DrawableVertexPositions", C.POINTER(C.POINTER(Vec2)))
        uvs = self.get("DrawableVertexUvs", C.POINTER(C.POINTER(Vec2)))
        indices = self.get("DrawableIndices", C.POINTER(C.POINTER(C.c_ushort)))
        sources = self.get("DrawableMasks", C.POINTER(C.POINTER(IP)))
        order = series("RenderOrders")
        vertex_count, index_count = series("VertexCounts"), series("IndexCounts")
        mask_count, texture = series("MaskCounts"), series("TextureIndices")
        opacity, flags = series("Opacities", FP), series("ConstantFlags", BP)
        drawables = []
        for i, name in enumerate(self.names):
            pp = np.ctypeslib.as_array(C.cast(positions[i], C.POINTER(FP)), shape=(vertex_count[i], 2)).copy()
            pp[:, 0] = self.origin.x + pp[:, 0] * self.ppu.value
            pp[:, 1] = self.origin.y - pp[:, 1] * self.ppu.value
            vt = np.ctypeslib.as_array(C.cast(uvs[i], C.POINTER(FP)), shape=pp.shape).copy()
            ts = np.ctypeslib.as_array(indices[i], shape=(index_count[i],)).copy().reshape(-1, 3)
            masks = tuple(sources[i][j] for j in range(mask_count[i]))
            drawables.append(Drawable(name, pp, vt, ts, texture[i], opacity[i], int(flags[i]), masks, order[i]))
        return drawables, applied

def sample(tex, uv):
    h, w = tex.shape[:2]
    # Native Cubism UV is OpenGL-style vertically, PNG is top-down.
    x = np.clip(uv[:, 0] * w - .5, 0, w - 1)
    y = np.clip((1 - uv[:, 1]) * h - .5, 0, h - 1)
    xi, yi = x.astype(np.int32), y.astype(np.int32)
    xj, yj = np.minimum(xi + 1, w - 1), np.minimum(yi + 1, h - 1)
    fx, fy = (x - xi).astype(np.float32)[:, None], (y - yi).astype(np.float32)[:, None]
    # Interpolate associated colour. Black in fully transparent padding must
    # never darken a skin seam or a translucent embroidery edge.
    def rgba(y, x):
        sample = tex[y, x].astype(np.float32) / 255
        sample[:, :3] *= sample[:, 3:4]
        return sample

    top = rgba(yi, xi) * (1 - fx) + rgba(yi, xj) * fx
    bottom = rgba(yj, xi) * (1 - fx) + rgba(yj, xj) * fx
    result = top * (1 - fy) + bottom * fy
    result[:, :3] /= np.maximum(result[:, 3:4], 1e-8)
    return result

def raster_mesh(drawable, texture, crop, scale, shape):
    h, w = shape
    pos = (drawable.positions - crop[:2]) * scale
    lo = np.maximum(np.floor(pos.min(0)).astype(int), [0, 0])
    hi = np.minimum(np.ceil(pos.max(0)).astype(int), [w, h])
    if np.any(lo >= hi):
        return None
    x0, y0 = lo.tolist()
    layer = np.zeros((hi[1] - y0, hi[0] - x0, 4), np.float32)
    for tri in drawable.triangles:
        p0, p1, p2 = pos[tri]
        e1x, e1y = p1 - p0
        e2x, e2y = p2 - p0
        determinant = e1x * e2y - e1y * e2x
        if abs(determinant) < 1e-8:
            continue
        # For a single
        # sided mesh, positive determinant is clockwise in our y-down image.
        if not drawable.flags & 4 and determinant < 0:
            continue
        x, y = np.maximum(np.floor(pos[tri].min(0)).astype(int), lo)
        right, bottom = np.minimum(np.ceil(pos[tri].max(0)).astype(int), hi)
        if x >= right or y >= bottom:
            continue
        dx = np.arange(x, right, dtype=np.float32)[None, :] + .5 - p0[0]
        dy = np.arange(y, bottom, dtype=np.float32)[:, None] + .5 - p0[1]
        weight1 = (dx * e2y - dy * e2x) / determinant
        weight2 = (dy * e1x - dx * e1y) / determinant
        covered = (weight1 >= -1e-6) & (weight2 >= -1e-6) & (weight1 + weight2 <= 1 + 1e-6)
        if not covered.any():
            continue
        uv0, uv1, uv2 = drawable.uvs[tri]
        uv = uv0 + weight1[covered, None] * (uv1 - uv0) + weight2[covered, None] * (uv2 - uv0)
        layer[y-y0:bottom-y0, x-x0:right-x0][covered] = sample(texture, uv)
    return x0, y0, layer

def clip_drawable(layer, x, y, masks, invert):
    h, w = layer.shape[:2]
    missing = np.ones((h, w), np.float32)
    for item in masks:
        if item is None:
            continue
        mx, my, mask = item
        left, top = max(mx, x), max(my, y)
        right, bottom = min(mx + mask.shape[1], x + w), min(my + mask.shape[0], y + h)
        if left < right and top < bottom:
            missing[top-y:bottom-y, left-x:right-x] *= 1 - mask[top-my:bottom-my, left-mx:right-mx, 3]
    layer[..., 3] *= missing if invert else 1 - missing

def render(drawables, textures, crop, scale, isolate=None, clipping=True):
    w, h = np.ceil((crop[2:] - crop[:2]) * scale).astype(int)
    canvas = np.zeros((h, w, 4), np.float32)
    cache = {}
    visible = 0
    for drawable in sorted(drawables, key=lambda item: item.order):
        if drawable.opacity <= 0 or not drawable.triangles.size or (isolate and not any(i in drawable.name for i in isolate)):
            continue
        raster = raster_mesh(drawable, textures[drawable.texture], crop, scale, (h, w))
        if raster is None:
            continue
        visible += 1
        x, y, layer = raster
        if clipping and drawable.masks:
            for mask_index in drawable.masks:
                if mask_index not in cache:
                    mask = drawables[mask_index]
                    cache[mask_index] = raster_mesh(mask, textures[mask.texture], crop, scale, (h, w))
            clip_drawable(layer, x, y, [cache[i] for i in drawable.masks], drawable.flags & 8)
        dest = canvas[y:y+layer.shape[0], x:x+layer.shape[1]]
        alpha = layer[..., 3:4] * drawable.opacity
        rgb = layer[..., :3] * alpha
        if drawable.flags & 1:
            dest[..., :3] += rgb
        elif drawable.flags & 2:
            dest[..., :3] *= rgb + 1 - alpha
        else:
            dest[..., :3] = rgb + dest[..., :3] * (1 - alpha)
            dest[..., 3:4] = alpha + dest[..., 3:4] * (1 - alpha)

    alpha = canvas[..., 3:4]
    rgb = np.divide(canvas[..., :3], alpha, out=np.zeros_like(canvas[..., :3]), where=alpha > 0)
    rgba = np.rint(np.concatenate((rgb, alpha), axis=2) * 255).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba), visible


def with_bg(img, bg):
    if not bg:
        return img
    return Image.alpha_composite(Image.new("RGBA", img.size, bg), img).convert("RGB")
