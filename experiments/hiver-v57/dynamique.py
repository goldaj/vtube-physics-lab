"""Nouvelles branches Cubism intégrées à une copie de la physique de référence."""

from copy import deepcopy

from lecteur import read, digest, HERE


def load_base(repo, profile):
    cfg = read(profile)
    manifest = repo / cfg["manifest"]
    refs = read(manifest)["FileReferences"]
    paths = dict(
        manifest=manifest,
        moc=manifest.parent / refs["Moc"],
        physics=manifest.parent / refs["Physics"],
        pattern=repo / cfg["pattern"],
    )
    for key, path in paths.items():
        if digest(path) != cfg["hashes"][key]:
            raise ValueError(f"Témoin divergent ({key})")
    base = read(paths["physics"])
    idle = read(manifest.parent / refs["Motions"]["Idle"][0]["File"])
    return cfg, base, idle


def checked(physics):
    groups = physics["PhysicsSettings"]
    meta = physics["Meta"]
    for k, j in [
        ("TotalInputCount", "Input"),
        ("TotalOutputCount", "Output"),
        ("VertexCount", "Vertices"),
    ]:
        meta[k] = sum(len(g[j]) for g in groups)
    meta["PhysicsSettingCount"] = len(groups)
    ids = [g["Id"] for g in groups]
    assert len(set(ids)) == len(groups) and ids == [i["Id"] for i in meta["PhysicsDictionary"]]
    dst = [o["Destination"]["Id"] for g in groups for o in g["Output"]]
    if len(set(dst)) != len(dst):
        raise ValueError("Écriture physique concurrente")
    return physics


def group(source, name, ids, setting):
    """Reuse the same input IDs, relative weights, polarity and units in every arm."""
    mobility, delay, acceleration, radius, gain = setting
    g = deepcopy(source)
    g["Id"] = "PhysicsHiver" + name
    particle = g["Vertices"][1]
    particle.update(Mobility=mobility, Delay=delay, Acceleration=acceleration, Radius=radius)
    particle["Position"]["Y"] = radius
    (out,) = g["Output"]
    g["Output"] = [
        dict(out, Destination=dict(out["Destination"], Id=dest), Scale=gain) for dest in ids
    ]
    return g


def assemble(base, groups, only=False):
    ph = deepcopy(base)
    if only:
        ph["PhysicsSettings"] = []
        ph["Meta"]["PhysicsDictionary"] = []
    for g in groups:
        ph["PhysicsSettings"].append(g)
        ph["Meta"]["PhysicsDictionary"].append(dict(Id=g["Id"], Name="Hiver - " + g["Id"][12:]))
    return checked(ph)


def source_group(base):
    (src,) = [g for g in base["PhysicsSettings"] if g["Id"] == "PhysicsR21SkirtHem"]
    return src


def cases(cfg, base, settings):
    ids = [cfg["hem"]] + [t["parameter"] for t in cfg["ties"]]

    def make(label, a, b):
        return group(source_group(base), label, ids[a:b], settings[label])

    variants = {
        "A0": base,
        "A1": assemble(base, [make("Maille", 0, 3)]),
        "A2": assemble(base, [make("Maille", 0, 1), make("Ruban", 1, 3)]),
        "B": assemble(base, [make("Maille", 0, 1), make("Gauche", 1, 2), make("Droite", 2, 3)]),
    }
    original = base["PhysicsSettings"]
    for ph in variants.values():
        assert ph["PhysicsSettings"][: len(original)] == original
    return variants


def prepare(page):
    page.add_script_tag(path=str(HERE / "rejeu.js"))


def probe(page, base, track, settings):
    src = source_group(base)
    sway = src["Output"][0]["Destination"]["Id"]
    models = [assemble(base, [group(src, "Essai", [sway], s)], only=True) for s in settings]
    return page.evaluate("opts=>sweep(opts)", dict(settings=models, test=track, outputs=[sway]))
