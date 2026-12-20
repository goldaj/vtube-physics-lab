"""Read local art in pixel coordinates. Return compact proposed rows, not a cut."""
from __future__ import annotations

import numpy as np
from PIL import Image

from quality import require, sha


def simplify(rows, tolerance):
    """Retain extrema where linear interpolation misses either edge."""
    if len(rows) < 3:
        return rows
    a = np.asarray(rows, dtype=float)
    keep = {0, len(a)-1}
    ranges = [(0, len(a)-1)]
    while ranges:
        start, stop = ranges.pop()
        if start+1 == stop:
            continue
        fraction = ((a[start+1:stop, 0]-a[start, 0]) / (a[stop, 0]-a[start, 0]))[:, None]
        err = abs(a[start+1:stop, 1:] - (a[start, 1:] + fraction*(a[stop, 1:]-a[start, 1:])))
        i, _ = np.unravel_index(err.argmax(), err.shape)
        if err.max() > tolerance:
            middle = start+1+int(i)
            keep.add(middle)
            ranges.extend(((start, middle), (middle, stop)))
    return [rows[k] for k in sorted(keep)]


def components(mask, x, y, minimum, tolerance):
    """Run-length connected components with 8-neighbour adjacency, in source coordinates."""
    labels = []
    runs = []

    def root(k):
        while labels[k] != k:
            labels[k] = labels[labels[k]]
            k = labels[k]
        return k

    previous = []
    for row_id, line in enumerate(mask):
        points = np.flatnonzero(np.diff(np.r_[False, line, False])).tolist()
        current = []
        first = 0
        for left, end in zip(points[::2], points[1::2]):
            while first < len(previous) and previous[first][1] < left:
                first += 1
            label = len(labels)
            labels.append(label)
            j = first
            while j < len(previous) and previous[j][0] <= end:
                old = root(previous[j][2])
                if old != label:
                    labels[old] = label
                j += 1
            current.append((left, end, label))
            runs.append((row_id+y, x+left, x+end, label))
        previous = current
    groups = {}
    for iy, left, end, label in runs:
        group = groups.setdefault(root(label), {"pixels": 0, "rows": [], "splitRows": 0})
        group["pixels"] += end-left
        rows = group["rows"]
        if rows and rows[-1][0] == iy:
            group["splitRows"] += 1
            rows[-1][2] = end
        else:
            rows.append([iy, left-1, end])
    result = []
    for g in groups.values():
        if g["pixels"] < minimum:
            continue
        rows = g["rows"]
        g["box"] = [min(r[1]+1 for r in rows), rows[0][0], max(r[2] for r in rows), rows[-1][0]+1]
        g["rows"] = simplify(rows, tolerance)
        g["review"] = bool(g["splitRows"] or len(rows) == 1)
        result.append(g)
    return sorted(result, key=lambda group: (-group["pixels"], group["box"]))


def scan(path, box=None, alpha=64, rgb=None, minimum=36, tolerance=2.0):
    """Box uses exclusive right and bottom edges. RGB is a pair of inclusive RGB triples."""
    require(1 <= alpha <= 255 and tolerance >= 0 and minimum > 0, "Invalid contour thresholds")
    with Image.open(path) as image:
        require(image.format == "PNG", "Supply RGBA PNG art")
        w, h = image.size
        x, y, right, bottom = box or (0, 0, w, h)
        require(0 <= x < right <= w and 0 <= y < bottom <= h, "Box outside image")
        values = np.asarray(image.convert("RGBA"))[y:bottom, x:right]
        mask = values[..., 3] >= alpha
        if rgb is not None:
            lo, hi = np.array(rgb).reshape(2, 3)
            require(np.all((0 <= lo) & (lo <= hi) & (hi <= 255)), "Invalid RGB range")
            mask &= np.all((values[..., :3] >= lo) & (values[..., :3] <= hi), axis=2)
    return {"version": 1, "file": path.name, "size": [w, h], "sha256": sha(path),
            "components": components(mask, x, y, minimum, tolerance)}
