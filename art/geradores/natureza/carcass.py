"""Butchering stages for the wolf and deer carcasses (the meat being taken off by villagers).
Built from the last frame of each animal's death strip (the body on the ground).
8 frames: 0 = whole carcass ... 7 = picked clean (ribs, spine, head and legs left).
  - an opening grows along the body's long axis from the flank: bright flesh at its edge,
    dark meat inside, white ribs and spine showing as the meat goes
  - a dark blood pool spreads under the body
Output: animais/<a>/unit_<a>_carcaca_<dir>.png (same frame size as the death strip)."""
import sys, os, math
import numpy as np
from PIL import Image

BASE = sys.argv[1]
BONE = [(192, 148, 115), (242, 220, 159), (255, 248, 196)]
FLESH = [(77, 43, 50), (117, 36, 56), (165, 48, 48), (207, 87, 60)]
POOL = [(52, 28, 39), (77, 43, 50), (117, 36, 56)]
N = 8


def stages(frame):
    fw = frame.shape[0]
    body = frame[..., 3] == 255
    ys, xs = np.where(body)
    cy, cx = ys.mean(), xs.mean()
    P = np.stack([xs - cx, ys - cy], 1).astype(float)
    w, V = np.linalg.eigh(np.cov(P.T))
    u = V[:, 1]; v = V[:, 0]                      # u = long axis of the body
    La, Lb = 2.0 * math.sqrt(w[1]), 2.0 * math.sqrt(w[0])
    if v[1] > 0: v = -v                           # v points up (toward the back / spine)
    bottom = ys.max()
    out = []
    for s in range(N):
        p = s / (N - 1)
        f = frame.copy()
        # blood pool on the ground under the belly (behind the body)
        pr = 2 + 9 * p ** 0.8
        if s > 0:
            for yy in range(fw):
                for xx in range(fw):
                    d = ((xx + 0.5 - cx) / pr) ** 2 + ((yy + 0.5 - (bottom - 0.5)) / (pr * 0.38)) ** 2
                    if d <= 1 and not body[yy, xx]:
                        c = POOL[0] if d > 0.65 else (POOL[2] if d < 0.2 and p < 0.7 else POOL[1])
                        f[yy, xx] = (*c, 235)
        if s == 0:
            out.append(f); continue
        # the opening along the flank
        a = La * (0.25 + 0.75 * p)
        b = Lb * (0.35 + 0.65 * p)
        oc = np.array([cx, cy]) + v * (-0.1 * Lb)      # slightly toward the belly side
        for yy, xx in zip(ys, xs):
            ta = (xx - oc[0]) * u[0] + (yy - oc[1]) * u[1]
            tb = (xx - oc[0]) * v[0] + (yy - oc[1]) * v[1]
            d = (ta / a) ** 2 + (tb / b) ** 2
            if d > 1:
                continue
            col = tuple(int(c) for c in frame[yy, xx, :3])
            if col[0] < 40 and col[1] < 40:              # keep the dark outline
                continue
            edge = d > 0.7
            if edge:
                c = FLESH[3] if tb > 0 else FLESH[2]     # raw edge of the cut, lit on top
            else:
                rib = int(round(ta)) % 4 == 0 and p > 0.3
                spine = abs(tb - b * 0.55) < 0.8 and p > 0.45
                if spine:
                    c = BONE[2] if ta % 2 < 1 else BONE[1]
                elif rib:
                    c = BONE[1] if tb > b * 0.2 else BONE[0]
                else:
                    c = FLESH[1] if p < 0.85 else FLESH[0]   # meat, then dark once stripped
                if p >= 0.85 and not rib and not spine:
                    c = FLESH[0] if (int(ta) + int(tb)) % 3 else None   # picked clean: dark, gaps between ribs
            if c is None:
                f[yy, xx] = 0
            else:
                f[yy, xx] = (*c, 255)
        out.append(f)
    return out


def run():
    for a in ('cervo', 'lobo'):
        for d in ('ne', 'nw', 'se', 'sw'):
            src = Image.open(f'{BASE}/{a}/unit_{a}_morrer_{d}.png').convert('RGBA')
            fw = src.height; n = src.width // fw
            last = np.array(src.crop(((n - 1) * fw, 0, n * fw, fw)))
            frames = stages(last)
            strip = Image.new('RGBA', (fw * N, fw))
            for k, f in enumerate(frames):
                strip.paste(Image.fromarray(f), (k * fw, 0))
            strip.save(f'{BASE}/{a}/unit_{a}_carcaca_{d}.png')
            print(a, d, strip.size)


if __name__ == '__main__':
    run()
