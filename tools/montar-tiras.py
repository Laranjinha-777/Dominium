"""Junta quadros soltos de animação em tiras horizontais que o jogo entende.

Uso:  python tools/montar-tiras.py <pasta-com-os-quadros> <unidade> <animacao>
Ex.:  python tools/montar-tiras.py public/assets aldeao andar

Lê arquivos no formato exportado pelo editor: North_0001.png, South-East_0003.png...
Gera public/assets/unidades/<unidade>/unit_<unidade>_<animacao>_<dir>.png (quadros lado a lado) e move
os quadros originais para art/<unidade>/<animacao>/ (fora do jogo, para você editar).
"""
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

DIRS = {
    'north': 'n', 'north-east': 'ne', 'east': 'e', 'south-east': 'se',
    'south': 's', 'south-west': 'sw', 'west': 'w', 'north-west': 'nw',
}


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    src, unit, anim = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    root = Path(__file__).resolve().parent.parent
    out_dir = root / 'public' / 'assets' / 'unidades' / unit
    keep_dir = root / 'art' / unit / anim
    frames = {}
    for f in src.iterdir():
        m = re.fullmatch(r'([A-Za-z-]+)_(\d+)\.png', f.name)
        if m and m.group(1).lower() in DIRS:
            frames.setdefault(DIRS[m.group(1).lower()], []).append((int(m.group(2)), f))
    if not frames:
        print('Nenhum quadro encontrado (esperado: North_0001.png, East_0002.png...)')
        sys.exit(1)
    keep_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    for d, lst in sorted(frames.items()):
        lst.sort()
        imgs = [Image.open(f).convert('RGBA') for _, f in lst]
        w, h = imgs[0].size
        if any(i.size != (w, h) for i in imgs):
            print(f'{d}: os quadros têm tamanhos diferentes, pulei')
            continue
        strip = Image.new('RGBA', (w * len(imgs), h), (0, 0, 0, 0))
        for k, im in enumerate(imgs):
            strip.paste(im, (k * w, 0))
        name = out_dir / f'unit_{unit}_{anim}_{d}.png'
        strip.save(name)
        for _, f in lst:
            shutil.move(str(f), keep_dir / f.name)
        print(f'{name.name}: {len(imgs)} quadros de {w}x{h}')
    faltam = [d for d in DIRS.values() if d not in frames]
    if faltam:
        print('Direções que o jogo vai espelhar:', ', '.join(faltam))


if __name__ == '__main__':
    main()
