import sys, numpy as np
from PIL import Image, ImageDraw
def zgrid(frames, out, x0=16, y0=12, x1=52, y1=50, S=12):
    cells=[]
    for f in frames:
        c = f[y0:y1, x0:x1]
        bg = np.zeros((*c.shape[:2], 4), np.uint8); bg[...] = (120, 150, 110, 255)
        a = c[..., 3:4] / 255.0
        bg[..., :3] = (c[..., :3] * a + bg[..., :3] * (1 - a)).astype(np.uint8)
        im = Image.fromarray(bg).resize((c.shape[1]*S, c.shape[0]*S), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        for i in range(c.shape[0]):
            dr.line([(0, i*S), (im.size[0], i*S)], fill=(90,110,80,255) if (y0+i)%5 else (200,60,60,255))
            if (y0+i)%5==0: dr.text((1, i*S+1), str(y0+i), fill=(255,255,255,255))
        for i in range(c.shape[1]):
            dr.line([(i*S, 0), (i*S, im.size[1])], fill=(90,110,80,255) if (x0+i)%5 else (200,60,60,255))
            if (x0+i)%5==0: dr.text((i*S+1, 1), str(x0+i), fill=(255,255,255,255))
        cells += [np.array(im), np.full((im.size[1], 6, 4), 255, np.uint8)]
    Image.fromarray(np.concatenate(cells, 1)).save(out)
if __name__ == '__main__':
    import archer as AR
    zgrid([AR.dress_archer(d) for d in sys.argv[1].split(',')], sys.argv[2])
