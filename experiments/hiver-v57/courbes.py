"""Figure locale du retour au changement d'appui, sans image de l'avatar."""

from pathlib import Path
import sys
import html
import numpy as np


def write(data, out):
    with np.load(data / "geometry" / "test60-points.npz") as a:
        t = a["t"]
        q = a["world"] - a["parent"][[0, 0, 1, 1, 1]]
    assert q.shape == (5, len(t), 7, 2)
    lo, hi, cursor = 2.7, 5.1, 4.1
    idx = np.where((t >= lo) & (t <= hi))[0]
    i = np.argmin(abs(t - cursor))
    assert abs(t[i] - cursor) < 1e-8
    ink, muted, green, red, blue, grey = (
        "#153f37",
        "#506660",
        "#146551",
        "#9d3247",
        "#346389",
        "#65716d",
    )

    def x(s):
        return 100 + 830 * (s - lo) / (hi - lo)

    doc = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="900" viewBox="0 0 1360 900" role="img" aria-labelledby="titre desc">',
        '<title id="titre">Jade · Le retour des brins après un changement d’appui</title>',
        '<desc id="desc">Deux séries temporelles à 60 Hz. En haut la pointe gauche pour A0, A1 et A2. En bas les deux brins de B. L’axe vertical donne le déplacement horizontal en pixels après soustraction du parent.</desc>',
        '<rect width="1360" height="900" fill="#f6f2e9"/>',
        '<style>text{font-family:"Segoe UI",sans-serif} .title{font-family:Georgia,serif}</style>',
    ]

    def label(left, top, s, size=18, color=ink, weight=400, anchor="start", cls=""):
        doc.append(
            f'<text x="{left:.1f}" y="{top:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>'
        )

    def line(x1, y1, x2, y2, c, width=1, dash=""):
        doc.append(
            f'<path d="M{x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f}" fill="none" stroke="{c}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>'
        )

    def decimal(z, n=1):
        return f"{z:.{n}f}".replace(".", ",").replace("-", "−")

    label(45, 48, "JADE    /    ÉTUDE DU GILET D’HIVER     •     TEST À 60 Hz", 17, red, 650)
    label(45, 98, "Le retour des brins au changement d’appui", 43, ink, 400, cls="title")
    label(
        45,
        134,
        "Déplacement horizontal en pixels du canevas, mouvement du parent soustrait. Les valeurs positives vont vers la droite.",
        20,
        muted,
    )
    panels = [
        (
            "1    Pointe gauche  ·  trois réglages",
            [
                ("A0   Actuel", q[0, :, 2, 0], grey, "5 5"),
                ("A1   Mouvement lié", q[2, :, 2, 0], blue, ""),
                ("A2   Ruban libre", q[3, :, 2, 0], red, ""),
            ],
        ),
        (
            "2    Brins séparés  ·  même instant, même rig B",
            [
                ("B     Brin gauche", q[4, :, 2, 0], green, ""),
                ("B     Brin droit", q[4, :, 3, 0], red, "10 5"),
            ],
        ),
    ]
    for k, (title, curves) in enumerate(panels):
        top = 216 + 335 * k

        def y(v):
            return top + 111 - 3.68 * v

        label(45, top - 28, title, 25, ink, 600)
        doc.append(f'<rect x="100" y="{top}" width="830" height="222" rx="8" fill="#fffdf7"/>')
        for v in [-30, -15, 0, 15, 30]:
            line(100, y(v), 930, y(v), "#a1aaa2" if v == 0 else "#deded4")
            label(83, y(v) + 6, str(v).replace("-", "−"), 17, muted, anchor="end")
        for tick in np.arange(27, 52, 3) / 10:
            xx = x(tick)
            line(xx, top, xx, top + 222, "#e4e6dc")
            label(xx, top + 251, decimal(tick) + " s", 16, muted, anchor="middle")
        line(x(cursor), top, x(cursor), top + 222, "#ac8359", 2, "4 4")
        label(990, top + 11, "POSITION À 4,10 s", 16, muted, 650)
        for j, (name, values, c, dash) in enumerate(curves):
            points = " ".join(f"{x(t[a]):.2f},{y(values[a]):.2f}" for a in idx)
            doc.append(
                f'<polyline points="{points}" stroke="{c}" fill="none" stroke-width="3.5" stroke-dasharray="{dash or "none"}" stroke-linejoin="round"/>'
            )
            doc.append(
                f'<circle cx="{x(cursor):.2f}" cy="{y(values[i]):.2f}" r="6" fill="{c}" stroke="#fffdf7" stroke-width="2"/>'
            )
            yy = top + 59 + j * 51
            line(990, yy - 6, 1024, yy - 6, c, 3.5, dash)
            label(1034, yy, name, 18, c, 600)
            label(1314, yy, decimal(values[i]) + " px", 19, c, 600, "end")
        difference = abs(curves[-2][1][i] - curves[-1][1][i])
        label(
            990,
            top + 222,
            ("Écart A1 / A2" if k == 0 else "Écart G / D") + "     " + decimal(difference) + " px",
            21,
            ink,
            600,
        )
    line(45, 836, 1314, 836, "#c6cabd")
    label(
        45,
        870,
        "Lecture dans le film    ·    20,70 s pour A1 et A2    ·    29,20 s pour A2 et B",
        20,
        ink,
        600,
    )
    label(1314, 870, "VTube Physics Lab    /    r21 v57", 17, muted, 400, "end")
    out.write_text("\n".join(doc + ["</svg>", ""]), encoding="utf-8")


if __name__ == "__main__":
    write(*map(Path, sys.argv[1:]))
