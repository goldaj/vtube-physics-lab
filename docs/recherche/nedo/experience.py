"""L0. Trois bandes élastiques scalaires, compression et optimiseur linéaire appris."""
import json
import numpy as np

N, H, FRAMES = 10, 1 / 60, 480
SIZE = 3 * N
MASS = np.repeat([1.0, 1.0, 0.3], N)
DAMP = MASS * np.repeat([6.0, 6.0, 3.0], N)
TIPS = [N - 1, 2 * N - 1, 3 * N - 1]
SETS = {"apprentissage": (0.8, 1.3, 1.7), "test": (1.1, 1.9, 2.4), "raide": (1.1, 1.9, 2.4)}


def system(scale):
    # Racine absente des inconnues. Son déplacement relatif est nul.
    d = np.eye(N) - np.eye(N, k=-1)
    bend = np.diff(d, axis=0)
    stiffness = (np.kron(np.diag([4200, 4200, 3400]), d.T @ d)
                 + np.kron(np.diag([2200, 2200, 180]), bend.T @ bend))
    a = np.diag(MASS + H * DAMP) + H**2 * scale * stiffness
    np.linalg.cholesky(a)
    return a


def force(freq):
    t = np.arange(FRAMES)[:, None] * H
    w = 2 * np.pi * freq
    common = np.sin(w*t) + 0.35*np.sin(1.7*w*t)
    tilt = 0.45*np.sin(0.7*w*t)
    # Accélération prescrite des attaches gauche, droite et centrale.
    accel = np.repeat(np.hstack((common + tilt, common - tilt, common)), N, axis=1)
    return -H**2 * MASS * accel


def rhs(curr, prev, load):
    return MASS * (2*curr - prev) + H * DAMP * curr + load


def rollout(a, freqs, basis=None):
    """Résolution implicite exacte en espace complet ou restreint, par trajectoire."""
    b = np.eye(SIZE) if basis is None else basis
    solve = b @ np.linalg.solve(b.T @ a @ b, b.T)
    states, residuals = [], []
    for freq in freqs:
        prev = curr = np.zeros(SIZE)
        for load in force(freq):
            target = rhs(curr, prev, load)
            residuals.append(target - a @ curr)
            prev, curr = curr, solve @ target
            states.append(curr)
    return np.array(states), np.array(residuals)


def motion_error(x, truth):
    delta = x - truth
    relative = np.sqrt(np.sum(MASS * delta**2) / np.sum(MASS * truth**2))
    tips = np.percentile(np.abs(delta[:, TIPS]), 95) / np.max(np.abs(truth[:, TIPS]))
    return [round(100 * float(v), 4) for v in (relative, tips)]


def modes(basis, a, freqs, truth):
    out = {}
    for k in (1, 2, 3, 6, SIZE):
        b = basis[:, :k]
        projected = ((truth * MASS) @ b) @ b.T
        reduced, _ = rollout(a, freqs, b)
        out[k] = dict(projection=motion_error(projected, truth), evolution=motion_error(reduced, truth))
    assert max(out[SIZE]["evolution"] + out[SIZE]["projection"]) == 0
    return out


# Moyenne des voisins libres sur chaque bande, aucune arête entre les trois.
adj = np.eye(N, k=-1) + np.eye(N, k=1)
GRAPH = np.kron(np.eye(3), adj / adj.sum(axis=1, keepdims=True))


def dot(x, y):
    return np.sum(x * y, axis=1, keepdims=True)


def divide(x, y):
    return np.divide(x, y, out=np.zeros_like(x), where=y > 1e-30)


def iterations(a, r0, method, weights=None, *, deploy=False):
    """Systèmes de correction A e = r0 gelés sur les trajectoires complètes.

    Une ligne par pas. Le mode 'appris' ajuste les poids uniquement si weights=None.
    """
    r, x = r0.copy(), np.zeros_like(r0)
    if not deploy:
        exact = np.linalg.solve(a, r0.T).T
    last_z, last_dx, p = x, x, x
    learned, stats, cuts = [], {}, 0
    for step in range(1, 7):
        z = r / np.diag(a)
        if method == "jacobi":
            dx = 0.5 * z
        elif method == "pcg":
            p = z + divide(dot(r, z), dot(last_r, last_z)) * p if step > 1 else z
            dx = divide(dot(r, z), dot(p, p @ a)) * p
        elif method in ("appris", "sans_voisins", "sans_memoire"):
            features = np.stack((z, z @ GRAPH.T, last_z, last_dx), axis=2)
            if method == "sans_voisins":
                features[:, :, 1] = 0
            if method == "sans_memoire":
                features[:, :, 2:] = 0
            if weights is None:
                # Minimiser la somme des potentiels après cette itération, sans cible x*.
                gram = features.transpose(0, 2, 1) @ (a @ features)
                g = gram.sum(axis=0)
                c = np.einsum("bni,bn->i", features, r)
                w = np.linalg.solve(g + np.eye(4) * np.trace(g) * 1e-8, c)
                learned.append(w)
            else:
                w = weights[step - 1]
            dx = features @ w
            # Si l'énergie augmente, repli sur la direction Jacobi avec pas optimal.
            reject = dot(dx, dx @ a) > 2 * dot(dx, r)
            cuts += int(reject.sum())
            dx = np.where(reject, divide(dot(z, r), dot(z, z @ a)) * z, dx)
        else:
            raise ValueError(method)
        last_z, last_dx, last_r = z, dx, r
        x = x + dx
        r = r0 - x @ a
        if not deploy and step in (1, 3, 6):
            e = x - exact
            rel_a = np.sqrt(np.sum(e * (e @ a)) / np.sum(exact * r0))
            rel_r = np.linalg.norm(r) / np.linalg.norm(r0)
            assert np.isfinite(rel_r)
            stats[step] = dict(error_A_pct=round(float(rel_a * 100), 5),
                               residual_pct=round(float(rel_r * 100), 5), fallbacks=cuts)
    return (x, cuts) if deploy else (learned, stats)


def closed_loop(a, freqs, method, weights, truth):
    """Les erreurs des six itérations se répercutent sur le pas suivant."""
    loads = np.stack([force(f) for f in freqs], axis=1)
    prev = curr = np.zeros((len(freqs), SIZE))
    states, total = [], 0
    for load in loads:
        r = rhs(curr, prev, load) - curr @ a
        x, cuts = iterations(a, r, method, weights, deploy=True)
        total += cuts
        prev, curr = curr, curr + x
        states.append(curr)
    simulated = np.stack(states, axis=1).reshape(-1, SIZE)
    assert np.all(np.isfinite(simulated))
    return dict(error=motion_error(simulated, truth), fallbacks=total)


def experiment():
    a = system(1)
    train, r = rollout(a, SETS["apprentissage"])
    _, _, vt = np.linalg.svd(train * np.sqrt(MASS), full_matrices=False)
    basis = vt.T / np.sqrt(MASS[:, None])
    assert np.allclose((basis.T * MASS) @ basis, np.eye(SIZE))
    learned = {m: iterations(a, r, m)[0] for m in ("appris", "sans_voisins", "sans_memoire")}
    out = dict(weights={m: np.round(w, 7).tolist() for m, w in learned.items()})
    for name in ("test", "raide"):
        a = system(4 if name == "raide" else 1)
        truth, r = rollout(a, SETS[name])
        out[name] = dict(cond=round(float(np.linalg.cond(a)), 3),
                         modes=modes(basis, a, SETS[name], truth),
                         corrections={m: iterations(a, r, m, learned.get(m))[1]
                                      for m in ("jacobi", "pcg", *learned)},
                         trajectories={m: closed_loop(a, SETS[name], m, learned.get(m), truth)
                                       for m in ("jacobi", "pcg", "appris")})
    # Contrôle exploratoire postérieur au premier essai. Même raideur que 'raide',
    # fréquences d'apprentissage seulement. La base de modes reste celle d'origine.
    a = system(4)
    truth, r = rollout(a, SETS["raide"])
    _, calibration = rollout(a, SETS["apprentissage"])
    tuned, _ = iterations(a, calibration, "appris")
    out["weights"]["recalibre"] = np.round(tuned, 7).tolist()
    out["raide"]["corrections"]["recalibre"] = iterations(a, r, "appris", tuned)[1]
    out["raide"]["trajectories"]["recalibre"] = closed_loop(a, SETS["raide"], "appris", tuned, truth)
    return out


if __name__ == "__main__":
    print(json.dumps(experiment(), indent=2))
