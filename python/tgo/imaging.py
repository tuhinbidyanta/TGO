"""Optional differentiable PyTorch backend. Uniform square or cubic cells."""

import torch
from torch.utils.checkpoint import checkpoint


def simulate(vp, geometry, wavelet, vs=None, block=0):
    """Acoustic pressure or vertical displacement with unit density."""
    g = geometry
    v = torch.as_tensor(vp)
    dim = v.ndim
    if (
        not v.is_floating_point()
        or dim not in (2, 3)
        or min(v.shape) < 3
        or not 0 <= g.pad < min(v.shape) // 2
        or not (
            g.dx > 0 and g.dt > 0 and torch.all(v > 0) and v.max() * g.dt / g.dx < 0.5
        )
    ):
        raise ValueError("check floating grid, sponge, positivity and CFL < 0.5")
    elastic = vs is not None
    if elastic:
        s = torch.as_tensor(vs, device=v.device, dtype=v.dtype)
        if s.shape != v.shape or not torch.all((s > 0) & (v**2 > 2 * s**2)):
            raise ValueError("require positive Vs and Vp² > 2 Vs²")
        mu = s.square()
        lam = v.square() - 2 * mu
    w = torch.as_tensor(wavelet, device=v.device, dtype=v.dtype)
    if w.ndim != 1 or not w.numel() or block < 0:
        raise ValueError("check wavelet and block")
    for group in (g.sources, g.receivers):
        if not group or any(
            len(p) != dim or any(not 0 < i < n - 1 for i, n in zip(p, v.shape))
            for p in group
        ):
            raise ValueError("invalid geometry")
    rec = tuple(list(a) for a in zip(*g.receivers))
    grids = torch.meshgrid(
        *(torch.arange(n, device=v.device) for n in v.shape), indexing="ij"
    )
    edge = torch.stack(
        [torch.minimum(q, n - 1 - q) for q, n in zip(grids, v.shape)]
    ).amin(0)
    mask = (edge > 0) * torch.exp(
        -0.15 * ((g.pad - edge.to(v.dtype)).relu() / max(g.pad, 1)) ** 2
    )
    axes = range(dim)

    def plus(u, i):
        return u.roll(-1, i) - u

    def minus(u, i):
        return u - u.roll(1, i)

    def force(u):
        if not elastic:
            return (v.square() * sum(minus(plus(u[0], i), i) for i in axes)).unsqueeze(
                0
            )
        # Symmetric strain and negative transpose divergence.
        du = [[plus(u[i], j) for j in axes] for i in axes]
        pressure = lam * sum(du[i][i] for i in axes)
        return torch.stack(
            [
                sum(
                    minus(mu * (du[i][j] + du[j][i]) + (pressure if i == j else 0), j)
                    for j in axes
                )
                for i in axes
            ]
        )

    def advance(prev, cur, pulse, source):
        records = []
        for sample in pulse:
            prev, cur = (
                cur,
                mask * (2 * cur - prev + (g.dt / g.dx) ** 2 * force(cur))
                + sample * source,
            )
            records.append(cur[0][rec])
        return prev, cur, torch.stack(records)

    shots = []
    for point in g.sources:
        source = v.new_zeros((dim if elastic else 1, *v.shape))
        source[(0, *point)] = 1
        prev = cur = torch.zeros_like(source)
        parts = []
        for pulse in w.split(block or len(w)):
            prev, cur, record = (
                checkpoint(advance, prev, cur, pulse, source, use_reentrant=False)
                if block
                else advance(prev, cur, pulse, source)
            )
            parts.append(record)
        shots.append(torch.cat(parts))
    return torch.stack(shots)


def invert(initial, observed, geometry, wavelet, vs=None, epochs=5, loss="l2", block=0):
    """Fit Vp and optionally Vs using constrained L-BFGS."""
    v = torch.as_tensor(initial).detach().clone().requires_grad_()
    s = (
        None
        if vs is None
        else torch.as_tensor(vs, device=v.device, dtype=v.dtype)
        .detach()
        .clone()
        .requires_grad_()
    )
    target = torch.as_tensor(observed, device=v.device, dtype=v.dtype)
    if epochs < 1 or loss not in ("l2", "l1", "ncc"):
        raise ValueError("check epochs or loss")
    simulate(v.detach(), geometry, wavelet, None if s is None else s.detach())
    opt = torch.optim.LBFGS(
        [v] if s is None else [v, s],
        max_iter=4,
        history_size=5,
        line_search_fn="strong_wolfe",
    )

    def models():
        p = v.clamp(1.0, 0.4999 * geometry.dx / geometry.dt)
        return p, None if s is None else torch.minimum(s.clamp_min(0.1), p * 0.707)

    def closure():
        opt.zero_grad()
        p, q = models()
        d = simulate(p, geometry, wavelet, q, block)
        if target.shape != d.shape:
            raise ValueError("expected shot, time, receiver")
        r = d - target
        cost = {
            "l2": lambda: r.square().sum() / 2,
            "l1": lambda: r.abs().sum(),
            "ncc": lambda: 1
            - torch.nn.functional.cosine_similarity(
                d.flatten(), target.flatten(), dim=0
            ),
        }[loss]()
        cost.backward()
        return cost

    history = [closure().item()]
    for _ in range(epochs):
        opt.step(closure)
        history.append(closure().item())
    p, q = models()
    return p.detach(), None if q is None else q.detach(), history


def rtm(background, data, geometry, wavelet, block=0):
    """Apply the transpose of the linearized acoustic velocity-to-data map."""
    v = torch.as_tensor(background).detach().requires_grad_()
    pred = simulate(v, geometry, wavelet, block=block)
    return torch.autograd.grad(
        pred, v, torch.as_tensor(data, device=v.device, dtype=v.dtype)
    )[0]


def born(background, perturbation, geometry, wavelet):
    v = torch.as_tensor(background)
    direction = torch.as_tensor(perturbation, device=v.device, dtype=v.dtype)
    return torch.autograd.functional.jvp(
        lambda p: simulate(p, geometry, wavelet), v, direction
    )[1]


def lsrtm(background, data, geometry, wavelet, epochs=4):
    """Conjugate gradients on the linearized normal equations."""
    x = torch.zeros_like(torch.as_tensor(background))
    r = rtm(background, data, geometry, wavelet)
    p = r
    for _ in range(epochs):
        y = born(background, p, geometry, wavelet)
        norm = r.square().sum()
        if y.square().sum() == 0 or norm == 0:
            break
        alpha = norm / y.square().sum()
        x = x + alpha * p
        r = r - alpha * rtm(background, y, geometry, wavelet)
        p = r + (r.square().sum() / norm) * p
    return x
