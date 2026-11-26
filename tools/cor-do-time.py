"""Troca os azuis do macacão pelos 4 tons de magenta da cor do time (o jogo pinta o magenta
com a cor de cada povo). Os originais vão para <pasta>/original-azul/.

Uso:  python tools/cor-do-time.py <pasta-com-os-pngs>
Ex.:  python tools/cor-do-time.py art/aldeao/atacar

O tom de magenta é escolhido pelo brilho do azul (claro -> luz ... escuro -> sombra funda);
o contorno quase preto (#272835) não muda.
"""
import colorsys
import shutil
import sys
from pathlib import Path

from PIL import Image

LIGHT, BASE, SHADOW, DEEP = (255, 128, 255), (255, 0, 255), (176, 0, 176), (96, 0, 96)


def tone(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if not (0.56 < h < 0.72 and s >= 0.2 and v >= 0.26):
        return None
    if v > 0.6:
        return LIGHT
    if v > 0.52:
        return BASE
    if v > 0.42:
        return SHADOW
    return DEEP


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    folder = Path(sys.argv[1])
    backup = folder / 'original-azul'
    files = sorted(f for f in folder.glob('*.png'))
    if not files:
        print('Nenhum PNG em', folder)
        sys.exit(1)
    backup.mkdir(exist_ok=True)
    for f in files:
        keep = backup / f.name
        if not keep.exists():
            shutil.copy2(f, keep)  # guarda o original uma vez só
        im = Image.open(keep).convert('RGBA')  # sempre parte do original (dá para rodar de novo)
        px = im.load()
        n = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a:
                    t = tone(r, g, b)
                    if t:
                        px[x, y] = t + (a,)
                        n += 1
        im.save(f)
        print(f'{f.name}: {n} pixels viraram cor do time')
    print('Originais em', backup)


if __name__ == '__main__':
    main()
