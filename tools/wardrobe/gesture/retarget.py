"""Split deforming triangles in bind space. Carry barycentric attachments, never copy textures."""

from collections import Counter
import math
from .inspect_rig import coordinates


def area(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])


def weights(point, a, b, c):
    twice = area(a, b, c)
    if abs(twice) < 1e-7:
        return None
    u, v = area(point, b, c) / twice, area(point, c, a) / twice
    return (u, v, 1 - u - v)


def faces(mesh):
    indices = mesh["tri"]
    if len(indices) % 3 or not indices:
        raise ValueError(f"{mesh['n']}: incomplete triangles")
    count = len(mesh["v"]) // 2
    for start in range(0, len(indices), 3):
        face = indices[start : start + 3]
        if min(face) < 0 or max(face) >= count:
            raise ValueError(f"{mesh['n']}: index outside mesh")
        yield face


def attach(mesh, points, point):
    """Return sparse coordinates of a landmark in the actual posed source mesh."""
    for face in faces(mesh):
        w = weights(point, *(points[j] for j in face))
        if w and min(w) >= -1e-5:
            return [*face, round(w[0], 7), round(w[1], 7)]
    raise ValueError(f"{mesh['n']}: landmark outside source mesh {point}")


def interpolate(row, xy):
    i, j, k, a, b = row
    return [xy[i][n] * a + xy[j][n] * b + xy[k][n] * (1 - a - b) for n in (0, 1)]


def clip(poly, plane):
    nx, ny, offset = plane
    result = []
    a = poly[-1]
    h = nx * a[0] + ny * a[1] - offset
    for b in poly:
        d = nx * b[0] + ny * b[1] - offset
        if (d > 0) != (h > 0):
            t = h / (h - d)
            result.append(tuple(x + (y - x) * t for x, y in zip(a, b)))
        if d <= 0:
            result.append(b)
        a, h = b, d
    return result


def joint_cap(point, radius, sign, axis=(0, 1)):
    # A small overlap rotates around the articulation instead of pinching it to zero.
    x, y = point
    # Clip around the local bone axis. A vertical cone would also cut the
    # inside of a slanted forearm on the way back to its elbow.
    offset = math.atan2(axis[0], axis[1])
    for deg in range(-60, 61, 10):
        theta = offset + math.radians(deg)
        u, v = sign * math.sin(theta), sign * math.cos(theta)
        yield u, v, u * x + v * y + radius


def patch(mesh, points, planes, *, regions=((),)):
    """Compact shared edges. A row is either one uncut index or an affine triangle sample."""
    vertices, triangles, table = [], [], {}

    def add(p, face):
        # UV discontinuities across otherwise coincident points must stay separate.
        w = weights(p, *(points[j] for j in face))
        key = tuple(sorted((i, round(weight, 7)) for i, weight in zip(face, w) if abs(weight) > 0.00000005))
        if key not in table:
            table[key] = len(vertices)
            vertices.append([key[0][0]] if len(key) == 1 else [*face, round(w[0], 7), round(w[1], 7)])
        return table[key]

    for face in faces(mesh):
        poly = [points[i] for i in face]
        if abs(area(*poly)) < 0.0001:
            continue
        for plane in planes:
            poly = clip(poly, plane)
            if len(poly) < 3:
                break
        for region in regions:
            piece = poly
            for plane in region:
                if len(piece) < 3:
                    break
                piece = clip(piece, plane)
            for i in range(1, len(piece) - 1):
                tri = piece[0], piece[i], piece[i + 1]
                if abs(area(*tri)) > 0.0001:
                    indices = [add(p, face) for p in tri]
                    if len(set(indices)) == 3:
                        triangles.extend(indices)
    if not triangles or len(vertices) > 65535:
        raise ValueError(f"{mesh['n']}: empty or oversized section")
    return {"points": vertices, "triangles": triangles}


def cuff_regions(rim):
    """Split at the painted inside curve. Share UVs at each x boundary, including the sides."""
    if len(rim) < 2:
        raise ValueError("cuff rim needs two or more samples")
    front, back = [], []
    for (x0, y0), (x1, y1) in zip(rim, rim[1:]):
        if not (x0 < x1 and all(map(math.isfinite, (x0, x1, y0, y1)))):
            raise ValueError("cuff rim must progress across the sleeve")
        slope = (y1 - y0) / (x1 - x0)
        boundary = (-slope, 1, y0 - slope * x0)
        span = [(-1, 0, -x0), (1, 0, x1)]
        front.append([*span, boundary])
        back.append([*span, tuple(-a for a in boundary)])
    # Keep the flanks continuous beyond the opening.
    front.extend([[(1, 0, rim[0][0])], [(-1, 0, -rim[-1][0])]])
    return front, back


def inner_edge_regions(edge, out):
    """Keep the outer side of a traced seam along a descending forearm.

    The donor can contain a sliver of the garment that normally hides it. Keep
    the material on the torso when lifting the sleeve, even after mirroring.
    """
    if len(edge) < 2 or out not in (-1, 1):
        raise ValueError("invalid inner edge")
    regions = [[(0, 1, edge[0][1])], [(0, -1, -edge[-1][1])]]
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
        if not (y0 < y1 and all(map(math.isfinite, (x0, x1, y0, y1)))):
            raise ValueError("inner edge must progress down the sleeve")
        slope = (x1 - x0) / (y1 - y0)
        boundary = (-out, out * slope, out * (slope * y0 - x0))
        regions.append([(0, -1, -y0), (0, 1, y1), boundary])
    return regions


def split_panels(profile, sample):
    """Detach painted sleeve wings from a common top, retaining one draw call and atlas."""
    panels = {}
    for spec in profile.get("wings", []):
        name = spec["id"]
        mesh = next(m for m in sample["geo"] if m["n"] == name)
        xy = coordinates(mesh, sample["info"])
        rows, indices, ends, armholes = [], [], [], []
        # Registered cross-sections stop the chest crop at the armpit. Extending
        # an oblique seam to the waist would also cut away part of the bodice.
        levels = [y for _, y in spec["R"]["seam"]]
        if len(levels) < 2 or spec["lap"] < 0:
            raise ValueError(f"{name}: ambiguous sleeve seam")
        for idx, side in enumerate("RL"):
            out = profile["arms"][side]["out"]
            curve = spec[side]["seam"]
            if levels != [y for _, y in curve]:
                raise ValueError(f"{name}: both seams must use the same heights")
            taper = spec["lap"] / max(1, (levels[-1] - levels[0]) * 0.32)
            outside = []
            for j, ((x0, y0), (x1, y1)) in enumerate(zip(curve, curve[1:])):
                if y1 <= y0 or min(out * (v - profile["root"][0]) for v in (x0, x1)) <= 0:
                    raise ValueError(f"{name}: ambiguous sleeve seam")
                m = (x1 - x0) / (y1 - y0)
                d = out * (x0 - m * y0)
                band = [(0, 1, y1)] if j == 0 else [(0, -1, -y0), (0, 1, y1)]
                if idx == 0:
                    armholes.append(band[:])
                armholes[j].append((out, -out * m, d))
                outside.append([
                    *band,
                    (-out, out * m, -d + spec["lap"]),
                    (-out, out * m + taper, -d + taper * levels[-1]),
                ])
            wing = patch(mesh, xy, [], regions=outside)
            indices.extend(i + len(rows) for i in wing["triangles"])
            rows.extend(wing["points"])
            ends.append(len(rows))
        center = patch(mesh, xy, [], regions=[*armholes, [(0, -1, -levels[-1])]])
        indices.extend(i + len(rows) for i in center["triangles"])
        rows.extend(center["points"])
        if len(rows) > 65535:
            raise ValueError(f"{name}: combined wings exceed unsigned short indices")
        panels[name] = dict(points=rows, triangles=indices, ends=ends, count=len(xy))
        if spec.get("tuck"):
            # A continuous short sleeve occupies the same drawable as the torso.
            # Keep its chest section alone when both arms have outer sleeves.
            panels[name]["covered"] = [i for i in indices if i >= ends[1]]
        if "roll" in spec:
            a, b = spec["roll"]
            if not (a < b):
                raise ValueError("invalid sleeve rotation interval")
            roll, crown = [], []
            if strip := spec.get("crown"):
                lo, mid, hi, reach, height = strip
                if not (lo < mid < hi and reach > 0 and 0 <= height < min(mid - lo, hi - mid)):
                    raise ValueError("invalid sleeve cap")
            for i, row in enumerate(rows[:ends[1]]):
                arm = profile["arms"]["R" if i < ends[0] else "L"]
                x, y = xy[row[0]] if len(row) == 1 else interpolate(row, xy)
                outside = arm["out"] * (x - arm["joints"][0][0])
                t = max(0, min(1, (y + spec.get("bias", 0) * outside - a) / (b - a)))
                roll.append(round(t * t * (3 - 2 * t), 6))
                if strip:
                    h = (y - lo) / (mid - lo) if y < mid else (hi - y) / (hi - mid)
                    t = min(1, max(0, h))
                    crown.append(round(height * t * t * (3 - 2 * t) * min(1, max(0, outside / reach)), 6))
            panels[name]["roll"] = roll
            if strip:
                panels[name]["crown"] = crown
    return panels


def retarget(profile, sample, inventory=None):
    """Bind all active garments by donor and joint. Never infer anatomy from file suffixes."""
    if sample.get("prefix", "") != profile["prefix"]:
        raise ValueError("profile namespace mismatch")
    by_name = {m["n"]: m for m in sample["geo"]}
    if len(by_name) != len(sample["geo"]):
        raise ValueError("duplicate drawable")
    canvas = sample["info"]
    for m in sample["geo"]:
        n = len(m["v"])
        if (
            n == 0
            or n % 2
            or n != len(m["uv"])
            or not all(math.isfinite(x) for x in (*m["v"], *m["uv"]))
            or not 0 <= m["o"] <= 1
        ):
            raise ValueError("invalid input mesh " + m["n"])
        if any(not 0 <= mask < len(by_name) for mask in m.get("masks", ())):
            raise ValueError("invalid clipping mask")
    if [
        canvas[k] for k in ("CanvasWidth", "CanvasHeight", "CanvasOriginX", "CanvasOriginY", "PixelsPerUnit")
    ] != profile["canvas"]:
        raise ValueError("source coordinates changed")
    if inventory and any(inventory.get("differences", {}).values()):
        raise ValueError(f"source and export differ: {inventory['differences']}")
    if set(profile["arms"]) != {"R", "L"}:
        raise ValueError("expected two anatomical sides")
    if sorted(m["z"] for m in sample["geo"]) != list(range(len(by_name))):
        raise ValueError("renderer must expose a complete drawable order")
    used_as_mask = {sample["geo"][i]["n"] for m in sample["geo"] for i in m.get("masks", ())}
    reserved, mapped, data = set(), set(), []
    for side, arm in profile["arms"].items():
        mesh = by_name[arm["skin"]]
        joints = arm["joints"]
        if len(joints) != 3 or not all(a[1] < b[1] for a, b in zip(joints, joints[1:])):
            raise ValueError("bind arms in descending order")
        if (joints[1][0] - canvas["CanvasOriginX"]) * arm["out"] <= 0:
            raise ValueError("elbow on unexpected side")
        xy = coordinates(mesh, canvas)
        item = {
            "side": side,
            "out": arm["out"],
            "skin": arm["skin"],
            "joints": joints,
            "anchors": [attach(mesh, xy, p) for p in joints],
            "palm": arm["palm"],
            "panels": [],
        }
        if "articulate" in arm:
            if type(arm["articulate"]) is not bool:
                raise ValueError("articulate must be a boolean")
            item["articulate"] = arm["articulate"]
        slots = [arm["palm"]]
        skin_rank = next((p["rank"] for p in arm["layers"] if p["role"] == "skin"), 10)
        for layer in arm["layers"]:
            name, role = layer["id"], layer["role"]
            if name in mapped:
                raise ValueError("duplicate donor " + name)
            mapped.add(name)
            drape = layer.get("drape", 0)
            if type(drape) not in (int, float) or not 0 <= drape <= 1:
                raise ValueError("drape must be in [0,1]")
            if drape and (not item.get("articulate") or role not in ("cap", "sleeve")):
                raise ValueError("drape requires an articulated sleeve")
            donor = by_name[name]
            xy = coordinates(donor, canvas)
            if (sum(x for x, _ in xy) / len(xy) - canvas["CanvasOriginX"]) * arm["out"] <= 0:
                raise ValueError("opposite arm " + name)
            sections = {}
            if role in ("cap", "cuff"):
                pieces = [(role, name, [])]
            elif role in ("skin", "sleeve"):
                radius = layer["elbowRadius"]
                if not 0 < radius < math.dist(joints[0], joints[1]) * 0.6:
                    raise ValueError("invalid elbow overlap")
                offset = layer.get("elbowOffset", 0)
                center = [joints[1][0] + offset, joints[1][1]]
                axis = [w - e for w, e in zip(joints[2], center)]
                upper = list(joint_cap(center, radius, 1, [e - s for e, s in zip(center, joints[0])]))
                fore = list(joint_cap(center, radius, -1, axis))
                pieces = [("upper", name, upper), ("fore", layer["lower"], fore)]
                slots.append(layer["lower"])
                if role == "sleeve" and "opening" in layer:
                    opening = layer["opening"]
                    if not opening["rank"] < skin_rank < 20 < layer["rank"]:
                        raise ValueError("cuff must enclose the wrist")
                    sections["fore"], sections["cuff"] = cuff_regions(opening["rim"])
                    pieces.append(("cuff", opening["slot"], fore))
                    slots.append(opening["slot"])
                if role == "sleeve" and "innerEdge" in layer:
                    regions = inner_edge_regions(layer["innerEdge"], arm["out"])
                    for part in ("fore", "cuff") if "cuff" in sections else ("fore",):
                        sections[part] = [
                            [*region, *cut] for region in sections.get(part, [()]) for cut in regions
                        ]
                if sections:
                    item.setdefault("seatAtRest", []).append(name)
                if role == "skin":
                    if name != arm["skin"]:
                        raise ValueError("inconsistent skin")
                    if not 0 < layer["wristRadius"] < radius:
                        raise ValueError("invalid wrist overlap")
                    item["wristWidth"] = 2 * layer["wristRadius"]
                    fore.extend(joint_cap(joints[2], layer["wristRadius"], 1, axis))
                    pieces.append(("relaxed", layer["relaxed"], [(0, -1, -joints[2][1] + 3)]))
                    slots.append(layer["relaxed"])
            else:
                raise ValueError("unknown arm attachment " + role)
            for part, slot, planes in pieces:
                if part in sections:
                    geometry = patch(donor, xy, planes, regions=sections[part])
                else:
                    geometry = patch(donor, xy, planes) if planes else {}
                cutoff = layer.get({"fore": "underCuff", "upper": "underCap"}.get(part))
                if cutoff is not None:
                    # Keep only skin extending out of an active sleeve, reusing
                    # the original UV and vertex streams on wardrobe changes.
                    yy = [xy[r[0]][1] if len(r) == 1 else interpolate(r, xy)[1] for r in geometry["points"]]
                    tri = geometry["triangles"]
                    geometry["covered"] = [
                        i
                        for j in range(0, len(tri), 3)
                        if max(yy[i] for i in tri[j : j + 3]) >= cutoff
                        for i in tri[j : j + 3]
                    ]
                    if not geometry["covered"]:
                        raise ValueError(f"{name}: sleeve leaves no exposed skin")
                if part in ("upper", "fore"):
                    geometry["seat"] = layer["elbowRadius"]
                if drape and part != "cuff":
                    geometry["drape"] = drape
                if role == "sleeve":
                    geometry["elbowOffset"] = layer.get("elbowOffset", 0)
                rank = layer["opening"]["rank"] if part == "cuff" and part in sections else layer["rank"]
                item["panels"].append(
                    dict(src=name, slot=slot, part=part, rank=rank, count=len(xy), **geometry)
                )
        if Counter(layer["role"] for layer in arm["layers"])["skin"] != 1:
            raise ValueError("expected one skin per arm")
        for slot in slots:
            if (
                slot in used_as_mask
                or slot in reserved
                or by_name[slot]["o"] > 0.001
                or by_name[slot].get("masks")
            ):
                raise ValueError("slot in use " + slot)
            if inventory and not inventory["drawables"][profile["prefix"] + slot]["hidden"]:
                raise ValueError("slot has visible keyforms " + slot)
            reserved.add(slot)
        data.append(item)
    for group, names in profile["groups"].items():
        if group not in {"legR", "legL", "footR", "footL", "short", "skirt", "yoke"}:
            raise ValueError("unrecognized surface " + group)
        for name in names:
            if name not in by_name or name in mapped:
                raise ValueError(f"{group}: unknown or repeated attachment {name}")
            mapped.add(name)
    if mapped & reserved:
        raise ValueError("a donor cannot be a spare slot")
    return data
