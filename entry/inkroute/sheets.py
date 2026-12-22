"""The sheets in one crop: a smooth function f whose level surfaces run along the papyrus. Found from the grey values of the crop alone.

Directions come from a structure tensor on voxels of two; f is the function whose slope follows them best, solved on a grid of GRID voxels."""
import numpy as np
import torch
import torch.nn.functional as F

GRID = 4
SET = dict(fine=1., wide=3., power=2., floor=1e-3, rounds=3, bend=.5)      # blurs in steps of 2 voxels; weight rules; repeats; stiffness


def edge(x, n, axis):
    """Mirror padding that repeats the last value."""
    a, b = x.narrow(axis, 0, n).flip(axis), x.narrow(axis, x.shape[axis]-n, n).flip(axis)
    return torch.cat([a, x, b], axis)


def blur(x, sigma, order=(0, 0, 0)):
    """Gaussian filter of a (d, h, w) tensor, or its first derivative on one axis."""
    r = int(4*sigma+.5)
    t = torch.arange(-r, r+1, device=x.device, dtype=x.dtype)
    g = torch.exp(-t**2/(2*sigma**2))
    g = g/g.sum()
    for i in range(3):
        k = g*t/sigma**2 if order[i] else g                                # conv1d does not turn the kernel over
        y = edge(x, r, i).movedim(i, 2)
        s = y.shape
        x = F.conv1d(y.reshape(-1, 1, s[2]), k[None, None]).reshape(s[0], s[1], -1).movedim(2, i)
    return x


def top_vector(T):
    """Largest eigenvector and all eigenvalues, small to large, of symmetric 3 x 3 matrices (..., 3, 3), in closed form."""
    T = T.double()
    size = T.diagonal(dim1=-2, dim2=-1).sum(-1).clamp_min(1e-30)
    A = T/size[..., None, None]
    q = A.diagonal(dim1=-2, dim2=-1).sum(-1)/3
    I = torch.eye(3, device=T.device, dtype=T.dtype)
    B = A-q[..., None, None]*I
    p = ((B**2).sum((-2, -1))/6).clamp_min(1e-30).sqrt()
    h = (torch.linalg.det(B/p[..., None, None])/2).clamp(-1, 1)
    a = torch.arccos(h)/3
    big, low = q+2*p*torch.cos(a), q+2*p*torch.cos(a+2*np.pi/3)
    M = A-big[..., None, None]*I
    c = torch.stack([torch.linalg.cross(M[..., i, :], M[..., j, :], dim=-1) for i, j in ((0, 1), (0, 2), (1, 2))], -2)
    k = c.norm(dim=-1).argmax(-1)
    v = torch.gather(c, -2, k[..., None, None].expand(*k.shape, 1, 3))[..., 0, :]
    return F.normalize(v, dim=-1).float(), (low*size).float(), ((3*q-big-low)*size).float(), (big*size).float()


def direction(cube, s=SET):
    """(direction across the sheets, trust in it) on the grid."""
    n = cube.shape[0]//2*2
    a = cube[:n, :n, :n].float().reshape(n//2, 2, n//2, 2, n//2, 2)
    k = (a > 0).float().mean((1, 3, 5))
    a = a.sum((1, 3, 5))/(k*8).clamp_min(1)
    soft = blur(k, 2.)
    level = blur(a*k, 2.)/soft.clamp_min(1e-3)
    a = torch.where(k > 0, a, level)
    g = [blur(a, s['fine'], [int(i == j) for j in range(3)]) for i in range(3)]
    solid = (-F.max_pool3d(-F.pad(k[None, None], (2,)*6, mode='replicate'), 5, 1)[0, 0] >= .99).float()
    T = torch.empty((*[(m+1)//2 for m in a.shape], 3, 3), device=a.device)
    for i in range(3):
        for j in range(i, 3):
            T[..., i, j] = T[..., j, i] = blur(g[i]*g[j]*solid, s['wide'])[::2, ::2, ::2]
    v, _, middle, big = top_vector(T)
    here = big[big > 0]
    if not len(here):
        return v, torch.zeros_like(big)
    w = ((big-middle)/big.clamp_min(1e-9)).clamp(0, 1)**s['power']*(big/here.quantile(.5)).clamp(0, 1)
    return v, torch.where(soft[::2, ::2, ::2] > .2, w, 0.)


def slope(f):
    out = torch.zeros((*f.shape, 3), device=f.device)
    for i in range(3):
        out[..., i].movedim(i, 0)[:-1] = f.diff(dim=i).movedim(i, 0)/GRID
    return out


def back(v):
    out = torch.zeros(v.shape[:3], device=v.device)
    for i in range(3):
        a, b = v[..., i].movedim(i, 0)[:-1]/GRID, out.movedim(i, 0)        # b is a view: out is changed
        b[:-1] -= a
        b[1:] += a
    return out


def laplace(f):
    p = F.pad(f[None, None], (1,)*6, mode='replicate')[0, 0]
    c = p[1:-1, 1:-1, 1:-1]
    return p[2:, 1:-1, 1:-1]+p[:-2, 1:-1, 1:-1]+p[1:-1, 2:, 1:-1]+p[1:-1, :-2, 1:-1]+p[1:-1, 1:-1, 2:]+p[1:-1, 1:-1, :-2]-6*c


def solve(n, w, bend, floor, start=None, rtol=1e-3, most=400):
    """Conjugate gradients. `start` is only ever an earlier round of the same crop."""
    W, V = torch.zeros_like(n), torch.zeros_like(n)
    for i in range(3):
        a, b = w.movedim(i, 0)[:-1], w.movedim(i, 0)[1:]
        na, nb = n[..., i].movedim(i, 0)[:-1], n[..., i].movedim(i, 0)[1:]
        W[..., i].movedim(i, 0)[:-1] = (a+b)/2
        V[..., i].movedim(i, 0)[:-1] = (a*na+b*nb)/(a+b).clamp_min(1e-9)

    def apply(f):
        return back((W+floor)*slope(f))+bend*laplace(laplace(f))/GRID**4+1e-7*f
    b = back(W*V)
    x = torch.zeros_like(w) if start is None else start
    r = b-apply(x)
    p, rr, stop = r.clone(), (r*r).sum(), rtol**2*(b*b).sum()
    for i in range(most):
        if i % 20 == 0 and rr <= stop:
            break
        q = apply(p)
        a = rr/(p*q).sum()
        x, r = x+a*p, r-a*q
        new = (r*r).sum()
        p, rr = r+new/rr*p, new
    return x


def layers(cube, towards=(0., 1., 0.), s=SET):
    """(f, direction, trust). cube: (n, n, n) uint8 tensor, 0 where nothing is known. The sign follows `towards`; the written side is found later."""
    n, w = direction(cube, s)
    t = torch.as_tensor(towards, dtype=torch.float32, device=n.device)
    m = torch.linalg.eigh(torch.einsum('zyxi,zyxj,zyx->ij', n, n, w).cpu().double())[1][:, 2].float().to(n.device)
    m = m*(1 if m @ t >= 0 else -1)
    n = n*torch.where(n @ m >= 0, 1., -1.)[..., None]
    f = None
    for _ in range(s['rounds']):
        f = solve(n, w, s['bend'], s['floor'], f)
        g = torch.stack(torch.gradient(f, spacing=float(GRID)), -1)
        n = n*torch.where((n*g).sum(-1) >= 0, 1., -1.)[..., None]
    return f, n, w
