"""Deux formes de tricot et un ruban inextensible sur sa ligne centrale.

Unités du canevas, sommet visible ou non. Pas de poids neuronal ni de constante
de matériau mesurée. La grille de quadrilatères vient de rig.lattice.
"""

import numpy as np


def mesh_edges(tri, diagonals=False):
    edges = np.vstack((tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]))
    if diagonals:
        # lattice splits each quadrilateral (a,b,d), (a,d,c).
        assert (tri[::2, [0, 2]] == tri[1::2, [0, 1]]).all()
        edges = np.vstack((edges, np.column_stack((tri[::2, 1], tri[1::2, 2]))))
    return np.unique(np.sort(edges, axis=1), axis=0).T


def signed_area2(p, tri):
    a, b, c = p[tri].transpose((1, 0, 2))
    u, v = b - a, c - a
    return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]


def metrics(p, tri, plus, minus):
    a, b = mesh_edges(tri)
    rest = np.linalg.norm(p[b] - p[a], axis=1)
    strain = np.concatenate(
        [np.abs(np.linalg.norm(t[b] - t[a], axis=1) / rest - 1) for t in (plus, minus)]
    )
    ratios = np.concatenate([signed_area2(t, tri) / signed_area2(p, tri) for t in (plus, minus)])
    return dict(
        p95=float(np.quantile(strain, 0.95)),
        peak=float(strain.max()),
        minArea=float(ratios.min()),
        dx=float(np.abs(plus[:, 0] - p[:, 0]).max()),
        dy=float(np.abs(plus[:, 1] - p[:, 1]).max()),
    )


def elastic(p, tri, d, root, k):
    """Minimise ||q-d||² + k Σ[(qj-qi)·eij]² with pinned attachment rows."""
    a, b = mesh_edges(tri, diagonals=True)
    u = p[b] - p[a]
    u /= np.linalg.norm(u, axis=1)[:, None]
    free = p[:, 1] > root
    d = d.copy()
    d[~free] = 0

    def apply(x):
        strains = np.sum(u * (x[b] - x[a]), axis=1)
        tension = u * (k * strains[:, None])
        v = x.copy()
        for i in [0, 1]:
            v[:, i] += np.bincount(b, tension[:, i], len(p)) - np.bincount(a, tension[:, i], len(p))
        v[~free] = 0
        return v

    # Conjugate gradients on the free subspace. The data term is positive definite.
    x = np.zeros_like(d)
    r = d.copy()
    v = r.copy()
    norm0 = float((r * r).sum())
    if norm0 == 0:
        return x, 0, 0.0
    axis = 0 if np.any(d[:, 0]) else 1
    rr = norm0
    for step in range(600):
        y = apply(v)
        alpha = rr / (v * y).sum()
        x += alpha * v
        r -= alpha * y
        nxt = float((r * r).sum())
        if nxt <= 1e-18 * norm0:
            return (
                x * (np.abs(d[:, axis]).max() / np.abs(x[:, axis]).max()),
                step + 1,
                (nxt / norm0) ** 0.5,
            )
        v = r + (nxt / rr) * v
        rr = nxt
    raise RuntimeError("Échec du calcul de forme")


def knit(p, tri, d, root):
    start = metrics(p, tri, p + d, p - d)
    probes = []
    best, choice, target = start["p95"], 0, d
    for k in (0.25, 1, 4, 12, 32, 80):
        q, n, error = elastic(p, tri, d, root, k)
        obs = metrics(p, tri, p + q, p - q)
        probes.append(dict(k=k, iterations=n, residual=error, **obs))
        if obs["p95"] < best and obs["minArea"] > 0 and obs["dy"] <= 18:
            best, choice, target = obs["p95"], k, q
    return target, dict(initial=start, probes=probes, selected=choice)


def tie(p, pivot, direction):
    """Integrate a tangent that gradually inclines from a clamped root."""
    x, y = (p - np.asarray(pivot)).T
    h = np.maximum(0, y)
    nodes, weights = np.polynomial.legendre.leggauss(12)
    z = (nodes[None, :] + 1) * h[:, None] / 2

    # Zero slope and curvature at the attachment. The thin tail is allowed
    # to lag with respect to the knot, without an angular crease at the root.
    def theta(t):
        return direction * 0.275 * (1 - (1 + t / 21) * np.exp(-t / 21))

    a = theta(h)
    dx = np.sin(theta(z)) @ weights * h / 2
    dy = np.cos(theta(z)) @ weights * h / 2
    return np.column_stack((dx + np.cos(a) * x, np.minimum(0, y) + dy - np.sin(a) * x)) + pivot
