"""One crop in, ink for every voxel of it out. Nothing but the crop's own voxels and its voxel size is used.

1. The sheets are found as level surfaces of a smooth function (sheets.py).
2. A layer every GAP voxels is laid flat, with 10 voxels to each side along its own normal.
3. The written side is found from the direction of the fibres: on the written face they run around the scroll, on the back along it.
4. The reader reads the flat layers from the written side (network.py).
5. The answer of the layer that answers most there is kept on it and its nearest neighbours, and the layers are put back into the crop."""
import time

import numpy as np
import torch
import torch.nn.functional as F

from . import network
from .sheets import GRID, blur, layers

EDGE, SIDE, GAP, BLOCK = 264, 288, 3., 4                                   # crop, flat square, distance of layers, blocks of the side map; voxels
MOST = 2500.                                                               # micrometres: the largest crop the rules allow
FINE, AROUND, SLOW, RIM = .7, 1.5, 2.5, 12                                 # blurs in voxels: fibres, their energy, the sheet; rim left out
PEAK, SMOOTH, WIDE = 3, 14., (1., 1., .8, .3)                               # step 5: layers searched to each side, pixels along the sheet, weights by layer


class TooLarge(ValueError):
    pass


def allowed(shape, um):
    """Passes silently if a crop of this many voxels is at most 2.5 mm on every side at the scan's voxel size; raises otherwise."""
    if isinstance(um, bool) or not isinstance(um, (int, float)) or not .2 < um < 100:
        raise TooLarge(f'No voxel size in micrometres: {um!r}')
    if len(shape) != 3 or max(shape)*um > MOST:
        raise TooLarge(f'A crop of {tuple(shape)} voxels at {um} um is {max(shape)*um/1000:.3f} mm, over 2.5 mm')


class Clock:
    """Seconds by stage. Waits for the card at every mark, so it is used for measuring only."""
    def __init__(self):
        self.sum, self.last = {}, None

    def __call__(self, name=None):
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        now = time.perf_counter()
        if name is not None:
            self.sum[name] = self.sum.get(name, 0.)+now-self.last
        self.last = now


def quiet(name=None):
    pass

# ---------------------------------------------------------- the written side
def soft0(x, sigma):
    """Gaussian blur with zeros beyond the edge."""
    r = int(4*sigma+.5)
    t = torch.arange(-r, r+1, device=x.device, dtype=x.dtype)
    g = torch.exp(-t**2/(2*sigma**2))
    g = g/g.sum()
    for i in range(3):
        y = x.movedim(i, 2)
        s = y.shape
        x = F.conv1d(y.reshape(-1, 1, s[2]), g[None, None], padding=r).reshape(s).movedim(2, i)
    return x


def side_map(cube, f, size):
    """(sign map on blocks of 4 voxels, the whole crop's sign). Positive: f grows towards the scroll's axis, which is the reading way."""
    n = F.normalize(torch.stack(torch.gradient(f, spacing=float(GRID))), dim=0)
    a = ((torch.arange(len(cube), device=f.device, dtype=torch.float32)-.5)/GRID)/(f.shape[-1]-1)*2-1
    at = torch.stack(torch.meshgrid(a, a, a, indexing='ij')[::-1], -1)
    N = F.normalize(F.grid_sample(n[None], at[None], mode='bilinear', align_corners=True, padding_mode='border')[0], dim=0)
    del at
    flat = torch.hypot(N[1], N[2]).clamp_min(1e-6)
    across = torch.stack([torch.zeros_like(flat), N[2]/flat, -N[1]/flat])
    up = torch.linalg.cross(across, N, dim=0)
    known = cube > 0
    v = torch.where(known, cube.float(), cube[known].float().mean())
    gu, ga, rise = (torch.zeros_like(v) for _ in range(3))
    for i in range(3):
        g = blur(v, FINE, [int(i == j) for j in range(3)])
        gu += g*up[i]
        ga += g*across[i]
        rise += blur(v, SLOW, [int(i == j) for j in range(3)])*N[i]
    del across, up
    level, upright = blur(gu**2, AROUND), blur(ga**2, AROUND)
    q = (upright-level)/(upright+level+1e-3)
    use = (-F.max_pool3d(-known[None, None].float(), 9, 1, 4)[0, 0] > .5) & (flat > .5)
    for i in range(3):
        use.movedim(i, 0)[:RIM] = False
        use.movedim(i, 0)[-RIM:] = False
    m = len(cube)//BLOCK*BLOCK
    parts = [F.avg_pool3d((p*use)[None, None, :m, :m, :m], BLOCK)[0, 0].double()*BLOCK**3 for p in (torch.ones_like(q), q, rise, q*rise, q*q, rise*rise)]

    def corr(c, sq, sr, sqr, sqq, srr):
        c = c.clamp_min(1e-9)
        return (sqr/c-sq*sr/c**2)/((sqq/c-(sq/c)**2)*(srr/c-(sr/c)**2)).clamp_min(1e-12).sqrt()
    whole = float(corr(*[p.sum() for p in parts])) if parts[0].sum() > 10**5 else 0.
    if not size:
        return torch.full(parts[0].shape, whole, device=f.device), whole
    s = [soft0(p, size/BLOCK) for p in parts]
    return torch.where(s[0] > .1*BLOCK**3, corr(*s), torch.nan).float(), whole

# ------------------------------------------------------------ the flat layers
def frame(f, w):
    """Flat coordinates of a crop: (origin, u, v, m). m is the mean direction across the sheets, growing as f does."""
    g = np.stack(np.gradient(f, GRID), -1)
    m = np.linalg.eigh(np.einsum('zyxi,zyxj,zyx->ij', g, g, w))[1][:, 2]
    m = m*(1 if m @ np.einsum('zyxi,zyx->i', g, w) >= 0 else -1)
    u = np.cross(m, (1., 0., 0.)) if abs(m[0]) < .9 else np.cross(m, (0., 1., 0.))
    u = u/np.linalg.norm(u)
    return np.full(3, (EDGE-1)/2.), u, np.cross(m, u), m


def heights(f, o, u, v, m, levels, side):
    """Height along m at which f reaches each level, over the flat square: (levels, side, side), nan where it does not."""
    device = f.device
    s = torch.arange(side, device=device, dtype=torch.float32)-(side-1)/2
    t = torch.arange(-210, 211, 2, device=device, dtype=torch.float32)
    o, u, v, m = (torch.as_tensor(a, dtype=torch.float32, device=device) for a in (o, u, v, m))
    out = torch.full((len(levels), side, side), torch.nan, device=device)
    for i in range(0, side, 48):
        p = o+s[i:i+48, None, None, None]*u+s[None, :, None, None]*v+t[None, None, :, None]*m
        inside = ((p >= 0) & (p <= EDGE-1)).all(-1)
        q = ((p-.5)/GRID).flip(-1)/(f.shape[-1]-1)*2-1
        z = F.grid_sample(f[None, None], q[None], mode='bilinear', align_corners=True, padding_mode='border')[0, 0]
        z = torch.where(inside, z, torch.nan)
        for j, c in enumerate(levels):
            up = (z[..., :-1] < c) & (z[..., 1:] >= c)
            k = up.float().argmax(-1)
            a, e = (torch.gather(z, 2, (k+d)[..., None])[..., 0] for d in (0, 1))
            h = t[k]+2*(c-a)/(e-a).clamp_min(1e-6)
            out[j, i:i+48] = torch.where(up.any(-1), h, torch.nan)
    return out


def smoothed(h, sigma=4.):
    """Heights with holes filled from around them and lightly smoothed; and where they were known."""
    ok = torch.isfinite(h)
    k = torch.exp(-torch.arange(-12, 13, device=h.device, dtype=torch.float32)**2/(2*sigma**2))
    k = k/k.sum()

    def soft(a):
        a = F.conv2d(F.pad(a[:, None], (12, 12, 0, 0), mode='replicate'), k[None, None, None])
        return F.conv2d(F.pad(a, (0, 0, 12, 12), mode='replicate'), k[None, None, :, None])[:, 0]
    w = soft(ok.float())
    return torch.where(w > .05, soft(torch.where(ok, h, 0.))/w.clamp_min(1e-6), torch.nan), ok


def scaled(x):
    """The reader's own scaling, for a batch of patches (n, 17, h, w) of greys. Percentiles on a quarter of the pixels."""
    n = len(x)
    q = x[:, :, ::2, ::2].reshape(n, -1)
    lo, hi = torch.quantile(q[:, ::3], .01, dim=1), torch.quantile(q[:, ::3], .99, dim=1)
    s = (n, 1, 1, 1)
    c = torch.minimum(torch.maximum(x, lo.view(s)), hi.view(s))
    q = torch.minimum(torch.maximum(q, lo[:, None]), hi[:, None])
    mid = q.median(1).values
    mad = (q-mid[:, None]).abs().median(1).values*1.4826
    return (c-mid.view(s))/torch.where(mad > 1e-6, mad, torch.ones_like(mad)).view(s)


class Laid:
    """One crop with its layers laid flat, and the way back."""
    def __init__(self, cube, size, limit, clock=quiet):
        self.cube, d = cube, cube.device
        f, _, w = layers(cube)
        clock('sheets')
        o, u, v, m = frame(f.cpu().numpy(), w.cpu().numpy())
        self.f = f
        c0 = float(f.median())
        self.levels = [c0+GAP*k for k in range(int(np.ceil((float(f.min())-c0)/GAP)), int((float(f.max())-c0)/GAP)+1)]
        self.H, self.ok = smoothed(heights(f, o, u, v, m, self.levels, SIDE))
        self.use = [j for j in range(len(self.levels)) if self.ok[j].sum() >= 4000]
        self.o, self.u, self.v, self.m = (torch.as_tensor(np.asarray(q), dtype=torch.float32, device=d) for q in (o, u, v, m))
        a = torch.arange(SIDE, device=d, dtype=torch.float32)-(SIDE-1)/2
        self.base = self.o+a[:, None, None]*self.u+a[None, :, None]*self.v
        clock('flat layers')
        p = self.base[None]+torch.nan_to_num(self.H)[..., None]*self.m
        S, whole = side_map(cube, f, size)
        s = F.grid_sample(torch.nan_to_num(S)[None, None], ((p-(BLOCK-1)/2)/BLOCK/(len(S)-1)*2-1).flip(-1)[None], mode='bilinear', align_corners=True, padding_mode='border')[0, 0]
        self.inward = torch.where(s.abs() >= max(limit, 1e-6), s, torch.full_like(s, whole)) > 0      # read as laid, or turned over
        clock('written side')

    def normals(self, h):
        dy, dx = torch.gradient(h, dim=(1, 2))
        return F.normalize(self.m-dy[..., None]*self.u-dx[..., None]*self.v, dim=-1)

    def stack(self, part):
        """(len(part), 21, side, side) greys along each layer's own normal, in the order in which f grows."""
        h = self.H[part]
        q = (self.base[None]+h[..., None]*self.m)[:, None]+torch.arange(-10, 11, device=h.device, dtype=torch.float32)[None, :, None, None, None]*self.normals(h)[:, None]
        inside = ((q >= 0) & (q <= EDGE-1)).all(-1)
        g = F.grid_sample(self.cube.float()[None, None].expand(len(part), -1, -1, -1, -1), q.flip(-1)/(EDGE-1)*2-1, mode='bilinear', align_corners=True)[:, 0]
        return torch.where(inside & torch.isfinite(g), g, 0.)

    def read(self, net, depths, turned, only):
        """Sum over the depths of the reader's answers on the layers in `only`."""
        out = torch.zeros(self.H.shape, device=self.H.device)
        use = [j for j in self.use if j in only]
        for i in range(0, len(use), 8):
            part = use[i:i+8]
            g = self.stack(part)
            g = g.flip(1) if turned else g
            for k in depths:
                out[part] += network.forward(scaled(g[:, k:k+17])[:, None], net).float()
        return torch.where(self.ok, out, 0.)

    def by_side(self, net, depths, every):
        """Mean answer over the depths, each place read from its written side. A layer is read twice only if it holds both."""
        share = [float(self.inward[j][self.ok[j]].float().mean()) if j in self.use else 0. for j in range(len(self.levels))]
        mine = set(self.use[::every])
        a = self.read(net, depths, False, {j for j in mine if share[j] > .02})/len(depths)
        c = self.read(net, depths, True, {j for j in mine if share[j] < .98})/len(depths)
        inward = torch.stack([self.inward[j] if .02 <= share[j] <= .98 else torch.full_like(self.inward[j], share[j] > .5) for j in range(len(share))])
        sheets = torch.where(inward, a, c)
        return sheets if every == 1 else self.between(sheets, mine)

    def between(self, sheets, read):
        """Layers that were not read take the mean of the two read ones beside them."""
        out = sheets.clone()
        for j in self.use:
            if j not in read:
                near = [k for k in (j-1, j+1) if k in read]
                out[j] = sheets[near].mean(0) if near else 0.
        return torch.where(self.ok, out, 0.)

    def back(self, sheets):
        """Answers on the layers -> every voxel of the crop."""
        axis, out = torch.arange(EDGE, device=sheets.device, dtype=torch.float32), torch.zeros((EDGE,)*3, device=sheets.device)
        for z in range(0, EDGE, 32):
            q = torch.stack(torch.meshgrid(axis[z:z+32], axis, axis, indexing='ij'), -1)
            c = F.grid_sample(self.f[None, None], (((q-.5)/GRID).flip(-1)/(self.f.shape[-1]-1)*2-1)[None], mode='bilinear', align_corners=True, padding_mode='border')[0, 0]
            r = q-self.o
            l = ((c-self.levels[0])/GAP)/max(len(self.levels)-1, 1)*2-1
            out[z:z+32] = F.grid_sample(sheets[None, None], torch.stack([(r @ self.v)/((SIDE-1)/2), (r @ self.u)/((SIDE-1)/2), l], -1)[None], mode='bilinear', align_corners=True)[0, 0]
        return out


def strongest(sheets, ok):
    """Where a layer answers most within 9 voxels, on answers smoothed along the sheet over places that were read."""
    r = int(3*SMOOTH)
    t = torch.arange(-r, r+1, device=sheets.device, dtype=torch.float32)
    g = torch.exp(-t**2/(2*SMOOTH**2))
    g = (g/g.sum())[None, None]

    def soft(x):
        return F.conv2d(F.conv2d(x[:, None], g[..., None], padding=(r, 0)), g[:, :, None], padding=(0, r))[:, 0]
    a = soft(sheets*ok)/soft(ok.float()).clamp_min(.05)
    top = F.max_pool1d(a.movedim(0, -1).reshape(-1, 1, len(a)), 2*PEAK+1, 1, PEAK).reshape(*a.shape[1:], len(a)).movedim(-1, 0)
    return (a >= top) & (a > 0)


def thin(sheets, ok):
    """Step 5, as route v1: the answer of the strongest layer within 9 voxels, in full up to 3 voxels from it, then .8 and .3. Which layer is strongest
    is found on answers smoothed along the sheet, over places that were read."""
    best, out = torch.where(strongest(sheets, ok), sheets, 0.), torch.zeros_like(sheets)
    for k, w in enumerate(WIDE):
        up, down = torch.zeros_like(best), torch.zeros_like(best)
        n = max(len(best)-k, 0)                                            # also when k is larger than there are layers
        up[k:], down[:n] = best[:n], best[k:]
        out = torch.maximum(out, w*torch.maximum(up, down))
    return torch.where(ok, out, 0.)


def check(s):
    """The settings file must be the one this program was written for."""
    want = dict(edge=EDGE, tile=SIDE, gap=GAP, thin='wide', mean=False)
    wrong = {k: s.get(k) for k, v in want.items() if s.get(k) != v}
    if 'fade_width' in s:
        wrong['fade_width'] = s['fade_width']
    if wrong:
        raise ValueError(f'The settings are not those of this program: {wrong}')

@torch.inference_mode()
def run(cube, um, net, s, clock=quiet):
    """THE METHOD. One crop (uint8 tensor, 0 where nothing is known) and the scan's voxel size in micrometres -> ink between 0 and 1 at every voxel of
    the crop, or None if the crop holds nothing to read. s: settings.json, the same for every scroll."""
    check(s)
    if tuple(cube.shape) != (EDGE,)*3 or cube.dtype != torch.uint8:
        raise ValueError(f'A crop must be {EDGE} voxels a side and 8 bits, not {tuple(cube.shape)} {cube.dtype}')
    allowed(cube.shape, um)
    clock()
    if float((cube > 0).float().mean()) < s['least_known']:
        return None
    laid = Laid(cube, s['window'], s['limit'], clock)
    if not laid.use:
        return None
    sheets = laid.by_side(net, tuple(s['depths']), s['every'])
    clock('reading')
    out = laid.back(thin(sheets, laid.ok))
    clock('thinning and putting back')
    return out
