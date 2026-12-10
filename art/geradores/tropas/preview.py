import numpy as np
from PIL import Image
BG = (236, 232, 220, 255)


def gif(rows, path, cell=60, S=4, ms=100, label=None):
    """rows: list of frame lists (one row per direction), animated side by side."""
    n = max(len(r) for r in rows)
    out = []
    for k in range(n):
        c = Image.new('RGBA', (cell * len(rows), cell), BG)
        for j, r in enumerate(rows):
            f = Image.fromarray(r[k % len(r)]); w, h = f.size
            c.alpha_composite(f, (j * cell + (cell - w) // 2, cell - h - 2))
        out.append(c.convert('RGB').resize((c.width * S, c.height * S), Image.NEAREST))
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0)
