"""Compile skinned panels and free locks from an existing, licensed hair mesh.

The artist works in texture pixels, seen from the outer to the inner edge
of each panel. The runtime samples the current, already posed vertices.
"""

from bisect import bisect_right
from math import hypot, isfinite


def require(ok, why):
    if not ok:
        raise ValueError(why)


def num(value, low, high, field):
    require(type(value) in (float, int) and isfinite(value) and low <= value <= high, field)
    return value


def scalar(x):
    return round(x, 7)


def smooth(t):
    x = max(0, min(1, t))
    return x * x * (3 - 2 * x)


def curve(keys, y):
    """Piecewise linear guide; the profile owns the stations."""
    i = max(0, min(len(keys) - 2, bisect_right([k[0] for k in keys], y) - 1))
    first, last = keys[i : i + 2]
    t = max(0, min(1, (y - first[0]) / (last[0] - first[0])))
    return [a + (b - a) * t for a, b in zip(first[1:], last[1:])]


def catmull(keys, index, t):
    a, b = keys[max(0, index - 1)], keys[index]
    c, d = keys[index + 1], keys[min(index + 2, len(keys) - 1)]
    return [
        q + 0.5 * t * ((r - p) + t * ((2 * p - 5 * q + 4 * r - s) + t * (-p + 3 * q - 3 * r + s)))
        for p, q, r, s in zip(a, b, c, d)
    ]


def motion(driver, index, y):
    root, end = driver["range"]
    u = min(1.0, max(0.0, (y - root) / (end - root)))
    # Zero gradient over the join, increasing tip speed and a second stage.
    return index, u * u * (1 - u) * 2, u * u * u


def influences(guides, y, x, drivers):
    rails = [curve(keys, y)[0] for keys, _ in guides]
    require(all(b > a for a, b in zip(rails, rails[1:])), "crossed guides")
    j = min(len(rails) - 1, bisect_right(rails, x))
    i = max(0, j - 1)
    w = smooth((x - rails[i]) / (rails[j] - rails[i])) if i != j else 0
    a, b = guides[i][1], guides[j][1]
    _, m, t = motion(drivers[a], a, y)
    _, n, u = motion(drivers[b], b, y)
    return a, m * (1 - w), t * (1 - w), b, n * w, u * w


def underlaps(panel, tex, width, height):
    """Grow existing two-column seam allowances in their own posed space."""
    offsets, shifts = {}, {}
    for strip in panel.get("underlaps", []):
        require(len(strip) in (5, 6), "invalid underlap")
        first, last, edge, top, bottom = strip[:5]
        shift = num(strip[5], -width, width, "underlap motion offset") if len(strip) == 6 else 0
        require(
            type(first) is int
            and type(last) is int
            and 0 <= first < last < len(tex) // 2
            and (last - first) % 2 == 1
            and last - first >= 3,
            "invalid underlap",
        )
        for value in (edge, top, bottom):
            num(value, 0, 64, "underlap margin")
        for i in range(first, last + 1):
            require(i not in offsets, "overlapping allowances")
            opposite = i + 1 if (i - first) % 2 == 0 else i - 1
            near = i <= first + 1
            anchor = (last - 1 if near else first) + (i - first) % 2
            span = abs(tex[2 * opposite] - tex[2 * i]) * width
            length = abs(tex[2 * anchor + 1] - tex[2 * i + 1]) * height
            require(
                span > 1 and length > 1 and edge <= span and max(top, bottom) <= length,
                "invalid underlap size",
            )
            margin = top if near else bottom if i >= last - 1 else 0
            offsets[i] = (i, opposite, anchor, -edge / span, -margin / length)
            shifts[i] = shift
    return offsets, shifts


def subdivide_surface(indices, segments, seams, tex, insert):
    """Split in each source triangle, sharing every knot on a common edge.

    Anchors interpolate the already posed source, not a reconstruction of its
    bounding box. Keep detached seam allowances intact, including their order.
    """
    shared = {}
    triangles = []
    for k in range(0, len(indices), 3):
        a, b, c = indices[k : k + 3]
        seam = [i in seams for i in (a, b, c)]
        if any(seam):
            require(all(seam), "subdivision needs detached underlaps")
            triangles.extend((a, b, c))
            continue

        def vertex(i, j):
            weights = ((a, segments - i - j), (b, i), (c, j))
            key = tuple(sorted((idx, w) for idx, w in weights if w))
            if len(key) == 1:
                return key[0][0]
            if key not in shared:
                u, v = (sum(tex[2 * idx + d] * w for idx, w in key) / segments for d in (0, 1))
                shared[key] = insert((a, b, c, i / segments, j / segments), u, v)
            return shared[key]

        for i in range(segments):
            for j in range(segments - i):
                right, below = vertex(i + 1, j), vertex(i, j + 1)
                triangles.extend((vertex(i, j), right, below))
                if i + j < segments - 1:
                    triangles.extend((right, vertex(i + 1, j + 1), below))
    return triangles


def surface_binding(indices, points, seams):
    """Project free sections into the host UV chart, skipping detached seams."""
    faces = []
    for k in range(0, len(indices), 3):
        a, b, c = indices[k : k + 3]
        if a in seams or b in seams or c in seams:
            continue
        x, y = points[a]
        bx, by = points[b][0] - x, points[b][1] - y
        cx, cy = points[c][0] - x, points[c][1] - y
        det = bx * cy - by * cx
        require(abs(det) > 1e-8, "degenerate host UVs")
        faces.append((a, b, c, x, y, cy / det, -cx / det, -by / det, bx / det))

    def locate(x, y):
        # Slight extrapolation allows a loose curl to leave the silhouette.
        # Minimise extrapolation so very thin triangles cannot amplify motion.
        best, bar = 0.8, None
        for a, b, c, x0, y0, px, py, qx, qy in faces:
            p = px * (x - x0) + py * (y - y0)
            q = qx * (x - x0) + qy * (y - y0)
            error = max(0, -p) + max(0, -q) + max(0, p + q - 1)
            if error < best:
                bar = (a, b, c, p, q)
                if error < 1e-10:
                    break
                best = error
        require(bar is not None, "lock outside surface")
        return bar

    return locate


def fit_curves(panel):
    """Correct side-to-side head poses before applying any inertia."""
    fits = panel.get("fit", [])
    require(
        len(fits) <= 2 and len({f["direction"] for f in fits}) == len(fits), "duplicate fit direction"
    )
    for f in fits:
        require(f["direction"] in (-1, 1), "fit direction must be a sign")
        for field in ("x", "y"):
            keys = f[field]
            require(2 <= len(keys) <= 64 and all(len(k) == 2 for k in keys), "invalid fit path")
            for pos, value in keys:
                num(pos, -65536, 65536, "fit position")
                num(value, -600 if field == "x" else 0, 600 if field == "x" else 1, "fit weight")
            require(all(a[0] < b[0] for a, b in zip(keys, keys[1:])), "unordered fit path")
    return fits


def fit_weights(fits, x, y):
    if not fits:
        return ()
    result = [0.0, 0.0]
    for f in fits:
        result[int(f["direction"] > 0)] = round(curve(f["x"], x)[0] * curve(f["y"], y)[0], 4)
    return result


def validate_orientation(vertices, bars, triangles, original):
    def area(xy, a, b, c):
        return (xy[2 * b] - xy[2 * a]) * (xy[2 * c + 1] - xy[2 * a + 1]) - (xy[2 * c] - xy[2 * a]) * (
            xy[2 * b + 1] - xy[2 * a + 1]
        )

    projected = []
    for j in range(0, len(bars), 5):
        a, b, c, p, q = bars[j : j + 5]
        for k in (0, 1):
            start = vertices[2 * a + k]
            projected.append(
                start + (vertices[2 * b + k] - start) * p + (vertices[2 * c + k] - start) * q
            )
    sign = area(vertices, *original[:3])
    require(
        all(area(projected, *triangles[i : i + 3]) * sign > 0 for i in range(0, len(triangles), 3)),
        "folded, degenerate or inconsistent triangle",
    )


def compile_mesh(panel, src, drivers, lookup):
    """Each point stores a barycentric anchor and weights for two springs."""
    v, tex = src["v"], src["uv"]
    count = len(v) // 2
    require(count >= 3 and len(v) == len(tex) == count * 2 and not src["masks"], "incompatible source")
    require(all(isfinite(z) for z in v + tex), "non-finite sample")
    require(
        len(src["tri"]) >= 3
        and len(src["tri"]) % 3 == 0
        and all(type(k) is int and 0 <= k < count for k in src["tri"]),
        "source index",
    )
    bars, uv, tri, weights, strokes = [], [], [], [], []
    grid = None
    fits = fit_curves(panel)
    turn = []
    guides = []
    for name in panel["guides"]:
        require(name in lookup, "unknown guide")
        idx = lookup[name]
        keys = drivers[idx]["path"]
        require(2 <= len(keys) <= 64 and all(len(k) == 2 for k in keys), "guide path")
        for y, x in keys:
            num(y, -65536, 65536, "guide y")
            num(x, -65536, 65536, "guide x")
        require(all(a[0] < b[0] for a, b in zip(keys, keys[1:])), "unordered guide")
        guides.append((keys, idx))
    require(len(guides) <= 20 and (guides or (fits and "grid" not in panel)), "guide count")
    width, height = panel["sheet"]
    num(width, 1, 32768, "texture width")
    num(height, 1, 32768, "texture height")
    u0, u1 = min(tex[::2]), max(tex[::2])
    v0, v1 = min(tex[1::2]), max(tex[1::2])
    w, h = (u1 - u0) * width, (v1 - v0) * height
    require(w > 0 and h > 0, "empty texture window")
    flip = panel.get("flip", False)
    require(isinstance(flip, bool), "flip")

    def add(bar, u, v_, weight):
        require(0 <= u <= 1 and 0 <= v_ <= 1, "invalid uv coordinate")
        bars.extend(bar[:3])
        bars.extend(map(scalar, bar[3:]))
        uv.extend((scalar(u), scalar(v_)))
        weights.extend(map(scalar, weight))
        return len(uv) // 2 - 1

    def trace(name, root, tip, group):
        require(root != tip, "missing lock")
        strokes.append({"id": name, "root": root, "tip": tip, "kind": group})

    def at(x, y, tx, ty, weight, *, centre=None):
        # Fit the lock in posed space. Edge samples can be in a completely
        # different part of the texture, especially on outlines.
        turn.extend(fit_weights(fits, *(centre or (x, y))))
        require(-0.8 * w <= x <= 1.8 * w and -0.4 * h <= y <= 1.4 * h, "lock outside binding")
        require(-0.0001 <= tx <= w + 0.0001 and -0.0001 <= ty <= h + 0.0001, "texture bleed")
        return add(bar(x, y), u1 - tx / width if flip else u0 + tx / width, v1 - ty / height, weight)

    def stitch(i, stride, reflected):
        a, b, c, d = i - stride - 1, i - stride, i - 1, i
        tri.extend((a, b, c, c, b, d) if reflected else (a, c, b, c, d, b))

    def free(spec):
        key = spec["driver"]
        require(key in lookup, "unknown lock")
        index = lookup[key]
        require(drivers[index]["range"] == [0, 1], "free lock range must be [0,1]")
        knots = spec["curve"]
        require(3 <= len(knots) <= 26, "lock requires at least three controls")
        for row in knots:
            require(
                len(row) == 6
                and all(type(n) in (float, int) and isfinite(n) for n in row)
                and row[2] > 0
                and row[5] > 0,
                "invalid lock control",
            )
        rim = spec.get("rim")
        if rim is not None:
            require(len(rim) == 3, "rim expects [texture x, texture y, width]")
            num(rim[2], 0.1, 10, "rim width")
        stride = 5 if rim is not None else 3
        start = len(uv) // 2
        steps = 6
        distances = [0.0]
        prev = None
        size = steps * (len(knots) - 1)
        for k in range(size + 1):
            i = min(len(knots) - 2, k // steps)
            t = k / steps - i
            x, y, r, tx, ty, tr_ = catmull(knots, i, t)
            lo, hi = catmull(knots, i, t - 0.001), catmull(knots, i, t + 0.001)
            require(r > 0 and tr_ > 0, "invalid interpolated width")
            if prev:
                distances.append(distances[-1] + hypot(x - prev[0], y - prev[1]))
            prev = (x, y)
            dx, dy = hi[0] - lo[0], hi[1] - lo[1]
            mag = hypot(dx, dy)
            require(mag > 1e-7, "stationary tangent")
            # The UVs follow a strip of the artist's paint. A narrower tip
            # changes the silhouette, never sampling an adjacent atlas tile.
            edge = 1 - min(0.40, rim[2] / r) if rim else 1
            cross = [(-edge, tx - tr_, ty), (0, tx, ty), (edge, tx + tr_, ty)]
            if rim:
                cross = [(-1, *rim[:2]), *cross, (1, *rim[:2])]
            for column, (f, sx, sy) in enumerate(cross):
                vert = at(
                    x + f * r * dy / mag,
                    y - f * r * dx / mag,
                    sx,
                    sy,
                    (index, 0, 0, index, 0, 0),
                    centre=(x, y),
                )
                if k and column:
                    stitch(vert, stride, flip)
        trace(key, start + stride // 2, len(uv) // 2 - 1 - stride // 2, "free")
        strokes[-1]["stride"] = stride
        length = distances[-1]
        require(length >= 10, "degenerate lock")
        # Each centre drives the rotation of its entire cross-section.
        for station, dist in enumerate(distances):
            t = dist / length
            a = (start + station * stride + stride // 2) * 6
            weights[a + 1 : a + 3] = [scalar(1.63 * (1 - t) / length), scalar(1.44 * t / length)]

    wisps = panel.get("wisps", [])
    require(
        len(wisps) <= 16 and all(type(e.get("over", False)) is bool for e in wisps), "invalid wisps"
    )

    if "grid" not in panel:
        segments = panel.get("subdivide", 1)
        require(type(segments) is int and 1 <= segments <= 8, "invalid subdivision")
        offsets, shifts = underlaps(panel, tex, width, height)
        points = []

        def surface(bar, u, vv, shift=0):
            require(len(points) < 16000, "buffer limits")
            x = ((u1 - u) if flip else (u - u0)) * width
            y = (v1 - vv) * height
            # A seam can borrow its paint from further inside the texture.
            # Sample motion at the seam's location, keeping the UVs intact.
            weights_ = influences(guides, y, x + shift, drivers) if guides else (0, 0, 0, 0, 0, 0)
            turn.extend(fit_weights(fits, x, y))
            points.append((x, y))
            return add(bar, u, vv, weights_)

        for i in range(count):
            surface(offsets.get(i, (i, i, i, 0, 0)), *tex[2 * i : 2 * i + 2], shifts.get(i, 0))
        if segments > 1:
            tri = subdivide_surface(src["tri"], segments, offsets, tex, surface)
        else:
            tri.extend(src["tri"])
        if guides:
            visible = [i for i in range(len(points)) if segments == 1 or i not in offsets]
            anchors = [i for i in visible if not any(weights[6 * i + j] for j in (1, 2, 4, 5))]
            require(anchors, "no fixed row at the root")
            for keys, index in guides:

                def closest(candidates, y):
                    x = curve(keys, y)[0]
                    return min(
                        candidates, key=lambda i: (x - points[i][0]) ** 2 + (y - points[i][1]) ** 2
                    )

                root = closest(anchors, min(drivers[index]["range"][0], h * 0.29))
                tip = closest(visible, min(h, drivers[index]["range"][1]))
                trace(drivers[index]["id"], root, tip, "guide")
                strokes[-1]["path"] = list(
                    dict.fromkeys(
                        [root]
                        + [
                            closest(
                                visible,
                                points[root][1] + k * (points[tip][1] - points[root][1]) / 10,
                            )
                            for k in range(1, 10)
                        ]
                        + [tip]
                    )
                )

        if wisps:
            bar = surface_binding(src["tri"], points, offsets)
            # Original vertex numbers remain stable. Only change draw order.
            body = tri
            tri = []
            for spec in wisps:
                if not spec.get("over"):
                    free(spec)
            tri.extend(body)
            for spec in wisps:
                if spec.get("over"):
                    free(spec)
    else:
        require(not panel.get("underlaps"), "underlaps need an original mesh")
        require("subdivide" not in panel, "subdivision needs an original mesh")
        cols, rows = panel["grid"]
        require(all(type(n) is int and 2 <= n <= 80 for n in (cols, rows)), "invalid grid")
        require(count == 4 and len(src["tri"]) == 6, "not a quad")
        require(len(set(src["tri"])) == 4 and all(0 <= i < 4 for i in src["tri"]), "quad indices")
        corners = {
            (round((u - u0) / (u1 - u0)), round((v1 - z) / (v1 - v0))): i
            for i, (u, z) in enumerate(zip(tex[::2], tex[1::2]))
        }
        require(len(corners) == 4, "ambiguous UV corners")
        for (x, y), i in corners.items():
            require(
                abs(tex[i * 2] - (u1 if x else u0)) < 1e-6
                and abs(tex[i * 2 + 1] - (v0 if y else v1)) < 1e-6,
                "non-rectangular UVs",
            )
        tl, tr, bl, br = (corners[c] for c in ((0, 0), (1, 0), (0, 1), (1, 1)))
        shared = set(src["tri"][:3]).intersection(src["tri"][3:])
        require(shared in ({tl, br}, {tr, bl}), "invalid diagonal")

        def bar(x, y):
            a, b = (1 - x / w if flip else x / w), y / h
            if shared == {tl, br}:
                return (tl, tr, br, a - b, b) if b <= a else (tl, bl, br, b - a, a)
            return (tl, tr, bl, a, b) if a + b <= 1 else (br, tr, bl, 1 - b, 1 - a)

        for spec in wisps:
            if not spec.get("over"):
                free(spec)
        first = len(uv) // 2
        grid = [first, cols + 1, rows + 1]
        for row in range(rows + 1):
            y = row / rows * h
            for col in range(cols + 1):
                x = col / cols * w
                i = at(x, y, x, y, influences(guides, y, x, drivers))
                if row and col:
                    stitch(i, cols + 1, flip)
        for keys, index in guides:
            path = []
            for row in range(rows + 1):
                col = max(0, min(cols, round(curve(keys, row / rows * h)[0] / w * cols)))
                path.append(first + col + row * (cols + 1))
            trace(drivers[index]["id"], path[0], path[-1], "guide")
            strokes[-1]["path"] = path
        for spec in wisps:
            if spec.get("over"):
                free(spec)

    require(0 < len(uv) // 2 <= 16000 and len(tri) % 3 == 0 and len(tri) > 0, "buffer limits")
    require(all(type(n) is int and 0 <= n < len(uv) // 2 for n in tri), "mesh index")
    validate_orientation(v, bars, tri, src["tri"])
    return {
        "name": panel["mesh"],
        "count": count,
        "uv": uv,
        "indices": tri,
        "bind": bars,
        "weights": weights,
        "probes": strokes,
        "grid": grid,
        "turn": turn,
    }


def build(profile, sample):
    require(profile["format"] == "hair-v1", "hair-v1 required")
    require(profile["prefix"] == sample["prefix"], "wrong prefix")
    meshes = {m["n"]: m for m in sample["geo"]}
    ppu = num(sample["info"]["PixelsPerUnit"], 1, 1000000, "pixel unit")
    drivers = profile["drivers"]
    require(1 <= len(drivers) <= 96, "driver count")
    lookup = {}
    params = []
    for i, d in enumerate(drivers):
        key = d["id"]
        require(isinstance(key, str) and 0 < len(key) <= 64 and key not in lookup, "duplicate driver")
        lookup[key] = i
        start, end = d["range"]
        require(num(start, -65536, 65536, "root") < num(end, -65536, 65536, "tip"), "empty lock")
        freq, damping, travel, lift, spread = d["response"]
        params.append(
            [
                num(freq, 0.5, 7, "frequency"),
                num(damping, 0.28, 1.3, "damping"),
                num(travel, 0, 600, "travel"),
                num(lift, 0, 240, "lift"),
                num(spread, -1, 1, "spread"),
            ]
        )
    panels = profile["panels"]
    require(1 <= len(panels) <= 32, "panel count")
    names = [p["mesh"] for p in panels]
    require(
        len(set(names)) == len(names) and all(n in meshes for n in names), "incompatible hair panels"
    )
    built = [compile_mesh(p, meshes[p["mesh"]], drivers, lookup) for p in panels]
    return {
        "format": "hair-v1",
        "export": sample.get("sha256", "demo"),
        "prefix": profile["prefix"],
        "ppu": ppu,
        "response": params,
        "panels": built,
    }
