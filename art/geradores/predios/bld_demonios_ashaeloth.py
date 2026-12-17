"""Prédios de Ashaeloth, o Deus do Desejo: as RUÍNAS PROFANADAS (escolhido pelo usuário em 17/12/2026).
Templos e palácios brancos de uma civilização melhor, tomados e profanados: colunas e frontões rachados,
telhados de telha roxa desabados, sedas do time e roxas penduradas, ouro derretido escorrendo das cornijas,
carne viva costurada tapando os buracos do mármore (com olhos e bocas), estátuas feitas de corpos, fontes
de sangue, banquetes de gente e máscaras de ouro.
Nada de cúpula em cebola nem de chifres em forma de lua: em mármore branco lembram mesquita de verdade.
Uso: python bld_demonios_ashaeloth.py SAIDA [centro casa ...]  -> SAIDA/bld_ashaeloth_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios_horda import *
import bld_demonios as BD
import bld_demonios_horda as HH
import bld_v2 as V2
from bld_demonios_vastrak import ell, ell_far, cyl_wall, cyl_point, rim_point, circ, SQ2, CUT, log_stack, arm_out, limb_heap
from bld_all import sack

MB = [(88, 74, 102), (130, 114, 142), (172, 157, 182), (204, 193, 210), (229, 222, 230), (250, 246, 246)]   # mármore
TILE = [(40, 16, 50), (66, 28, 80), (96, 44, 112), (128, 62, 142), (164, 92, 172)]                          # telha roxa
MEAT = [(84, 26, 40), (138, 54, 66), (184, 92, 94), (218, 136, 126), (242, 180, 164)]                        # carne viva
INSIDE = (30, 12, 34)
ROSE = [(130, 36, 70), (206, 84, 112), (248, 170, 150), (255, 236, 214)]                                    # fogo rosado
MELT = [GOLD[1], GOLD[2], GOLD[3]]


# ----------------------------------------------------------------------------- texturas
def marble_fn(lit, seed=0, blocks=7, cracks=0.9):
    """Mármore em blocos largos, com veios e rachaduras."""
    b = 4 if lit else 2
    def fn(u, v, x=0, y=0):
        row = int(v) // blocks
        if int(v) % blocks == 0: return MB[b - 1]
        if int(u + (row % 2) * 6 + seed) % 12 == 0: return MB[b - 1]
        crack = math.sin(u * 0.55 + v * 0.5 + seed) + 0.7 * math.sin(u * 0.2 - v * 0.8 + seed * 2)
        if abs(crack) < 0.07: return MB[b - 2]
        return MB[b + 1] if hsh(int(u / 12), row, seed) > cracks else MB[b]
    return fn


def floor_fn(seed=0, blood=0.95):
    """Piso de mosaico: losangos brancos, roxos e de ouro, com manchas de sangue."""
    def fn(x, y):
        if hsh(x // 3 + seed, y // 2) > blood: return GORE[2] if hsh(x, y) > 0.4 else GORE[1]
        a, b = (x + 2 * y) // 8, (x - 2 * y) // 8
        if (x + 2 * y) % 8 == 0 or (x - 2 * y) % 8 == 0: return MB[2]
        return TILE[3] if (a + b) % 4 == 0 else MB[4] if (a + b) % 2 else MB[3]
    return fn


def tile_fn(lit, holes=(), seed=0):
    """Telha roxa com cumeeira e beira de ouro; holes = [(u, v, ru, rv)] buracos tapados com carne costurada."""
    def fn(x, y, uv):
        u, v = uv
        for (hu, hv, ru, rv) in holes:
            d = math.hypot((u - hu) / ru, (v - hv) / rv) + 0.05 * math.sin(math.atan2((v - hv) / rv, (u - hu) / ru) * 3 + hu)
            if d < 1:
                if d > 0.82: return MEAT[0] if int(u + v * 30) % 3 else BONE[3]             # costura
                return MEAT[3] if hsh(int(u / 2), int(v * 12)) > 0.55 else MEAT[2] if lit else MEAT[1]
        if v < 0.08: return GOLD[2] if lit else GOLD[1]
        if v > 0.93: return GOLD[1] if lit else GOLD[0]
        b = 3 if lit else 2
        if int(u) % 4 == 0: return TILE[b - 2]
        if int(v * 18) % 4 == 0: return TILE[b - 1]
        return TILE[b + 1] if int(u) % 4 == 1 and lit else TILE[b]
    return fn


# ----------------------------------------------------------------------------- colunas e templo
def mcolumn(I, x, y, h, broken=False, seed=0, band=None):
    """Coluna canelada de mármore (pé no ponto de tela). broken = quebrada no alto; band = cor do pano enrolado."""
    x, y = int(round(x)), int(round(y))
    cols = [MB[4], MB[5], MB[3], MB[4], MB[2]]
    for j in range(h):
        for i in range(5):
            if broken and j > h - 1 - int(4 * hsh(i, seed)): continue
            c = cols[i]
            if hsh(i + seed, j // 3, 3) > 0.94: c = MB[1]
            if band and (j + i) % 9 in (3, 4): c = band[0] if i < 3 else band[1]
            I.px(x - 2 + i, y - j, c)
    for i in range(-3, 4):
        I.px(x + i, y, MB[3] if i < 2 else MB[1]); I.px(x + i, y - 1, MB[4] if i < 2 else MB[2])
    if not broken:
        for i in range(-3, 4):
            I.px(x + i, y - h + 1, GOLD[2] if i < 2 else GOLD[1])
            if abs(i) < 3: I.px(x + i, y - h + 2, GOLD[1])
        I.px(x - 3, y - h + 2, GOLD[2]); I.px(x + 3, y - h + 2, GOLD[0])


def curtain(I, A, B, h, f, k=0, pal=None, part=False):
    """Cortina de seda entre dois pontos de tela no alto, com dobras que balançam; part = aberta no meio."""
    pal = pal or (TEAM[1], TEAM[2], TEAM[2], TEAM[3])
    (x0, y0), (x1, y1) = A, B
    n = int(abs(x1 - x0))
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        ln = h
        if part:
            q = abs(t - 0.5) * 2
            ln = int(h * min(1, 0.22 + q ** 1.3 * 1.2))
        ln += int(round(math.sin(i * 1.1 + f * math.pi / 4 + k)))
        for j in range(ln):
            sway = int(round(math.sin(f * math.pi / 4 + k + j * 0.25) * j / h))
            fold = (i + (j // 5)) % 4
            c = GOLD[1] if j == ln - 1 else pal[0] if fold == 0 else pal[1] if fold < 3 else pal[2]
            I.px(x + sway, y + j, c)
        I.px(x, y, GOLD[2])


SILKS = (TILE[1], TILE[2], TILE[3], TILE[4])


def swag(I, A, B, sag, pal=SILKS, w=3):
    """Faixa de seda caindo em barriga entre dois pontos."""
    n = int(abs(B[0] - A[0])) + 1
    for k in range(n + 1):
        t = k / n
        x = A[0] + (B[0] - A[0]) * t; y = A[1] + (B[1] - A[1]) * t + sag * 4 * t * (1 - t)
        for j in range(w): I.px(x, y + j, pal[3] if j == 0 else pal[2] if j < w - 1 else pal[0])


def gold_drips(I, pts, f, seed=0):
    """Ouro derretido escorrendo de uma beira (pontos de tela)."""
    for k, (x, y) in enumerate(pts):
        L = 2 + int(hsh(k, seed) * 6)
        for j in range(L): I.px(x, y + j, MELT[0] if j < L - 1 else MELT[1])
        if hsh(k, seed, 2) > 0.6: I.px(x - 1, y, MELT[1]); I.px(x + 1, y, MELT[0])
        if hsh(k, seed, 5) > 0.7:
            ph = ((f + k * 3) % FR) / FR
            if ph > 0.3: I.px(x, y + L + (ph - 0.3) * 8, MELT[2])


def flesh_patch(I, x, y, rx, ry, f, kind='eye', k=0, seed=0):
    """Remendo de carne costurado no mármore; kind: eye (olho), mouth (boca) ou None. Respira devagar."""
    x, y = int(x), int(y)
    pulse = 0.25 if (f + k) % 8 in (2, 3, 4) else 0
    for j in range(-ry - 1, ry + 2):
        for i in range(-rx - 1, rx + 2):
            a = math.atan2(j, i)
            d = math.hypot(i / (rx + pulse), j / (ry + pulse)) + 0.13 * math.sin(a * 4 + seed)
            if d > 1: continue
            c = MEAT[0] if d > 0.84 else MEAT[3] if i + j < -rx * 0.4 else MEAT[2] if i + j < rx * 0.5 else MEAT[1]
            I.px(x + i, y + j, c)
    for q in range(7):                                                               # pontos de costura
        a = 2 * math.pi * q / 7 + seed
        I.px(x + math.cos(a) * rx, y + math.sin(a) * ry, BONE[3])
    if kind == 'eye': eye(I, x, y, f, k=k, big=rx > 4, iris=[(150, 60, 140), (214, 120, 190)])
    if kind == 'mouth':
        op = (f + k) % 8 in (1, 2, 3, 4)
        for i in range(-2, 3):
            I.px(x + i, y - 1, BONE[3] if i % 2 == 0 else GORE[1])
            I.px(x + i, y, GORE[0])
            if op: I.px(x + i, y + 1, GORE[0]); I.px(x + i, y + 2, GUTS[2] if abs(i) < 2 else MEAT[0])
            else: I.px(x + i, y + 1, BONE[3] if i % 2 else GORE[1])


def slim_column(I, x, y, h, broken=False, seed=0):
    """Coluna fina (3 px) para os mirantes."""
    x, y = int(round(x)), int(round(y))
    for j in range(h):
        for i in (-1, 0, 1):
            if broken and j > h - 1 - int(4 * hsh(i, seed)): continue
            I.px(x + i, y - j, (MB[5], MB[4], MB[2])[i + 1])
    for i in range(-2, 3):
        I.px(x + i, y, MB[4] if i < 1 else MB[2])
        if not broken: I.px(x + i, y - h + 1, GOLD[2] if i < 1 else GOLD[1])


def rotunda(I, cx, cy, R, zl, hc, f, center=None):
    """Mirante redondo em ruína: pódio alto de mármore, roda de colunas finas e anel de viga partido (a direita
    desabou), com algo no meio desenhado por center(x, y). Devolve pontos úteis (tela)."""
    base, dark = marble_fn(True, 5), marble_fn(False, 5)
    C = circ(R)
    def face(u, v, s):
        if v > zl - 2: return GOLD[2] if s > -0.1 else GOLD[1]
        if v > zl - 6: return (TEAM[2] if s > -0.1 else TEAM[1]) if int(u) % 5 < 3 else MB[4 if s > -0.1 else 2]
        return base(u, v) if s > 0.15 else (MB[3] if int(v) % 7 and int(u) % 12 else MB[2]) if s > -0.45 else dark(u, v)
    cyl_wall(I, cx, cy, R, 0, zl, face)
    ell(I, cx, cy, R, zl, lambda ex, ey, d, x, y: GOLD[1] if d > 0.92 else GORE[2] if hsh(x // 2, y) > 0.82 else TILE[2] if (x + 2 * y) % 8 < 3 else MB[2])
    Cx, Cy = I.P(cx, cy, zl)
    Cx, Cy = int(round(Cx)), int(round(Cy))
    rx, ry = (R - 0.07) * 16 * SQ2, (R - 0.07) * 8 * SQ2
    at = lambda nx, fr: (Cx + rx * nx, Cy + fr * ry * math.sqrt(1 - nx * nx))
    lim = 0.42                                                                       # até onde o anel sobreviveu
    bx0, bx1 = int(at(-0.62, -1)[0]), int(at(0.3, -1)[0])                            # pano de fundo de seda escura
    for x in range(bx0, bx1 + 1):
        nx = (x - Cx) / rx
        y0 = int(Cy - ry * math.sqrt(max(0, 1 - nx * nx)))
        for j in range(hc): I.px(x, y0 - j, GOLD[1] if j < 1 else TILE[0] if (x + int(1.2 * math.sin(f * math.pi / 4 + j * 0.3))) % 4 == 0 else TILE[1])
    for nx, h, br in ((-0.62, hc, False), (0.3, hc, False), (0.85, hc // 2, True)): slim_column(I, *at(nx, -1), h + 1, broken=br, seed=int(nx * 10))
    X0, X1 = int(Cx - rx) - 2, int(Cx + rx) + 2
    def ring(fr):
        for x in range(X0, X1 + 1):
            nx = (x + 0.5 - Cx) / (rx + 2)
            if abs(nx) > 1 or nx > lim + (0.1 * hsh(x, fr)): continue
            y = int(round(Cy + fr * (ry + 1) * math.sqrt(1 - nx * nx))) - hc
            for j in range(5):
                if fr > 0: c = GOLD[2] if j == 4 else GOLD[1] if j == 0 else MB[4] if nx < 0.1 else MB[3]
                else: c = GOLD[1] if j == 4 else MB[2] if j else MB[1]
                if fr > 0 and 0 < j < 4 and x % 5 == 0: c = TILE[3]
                I.px(x, y - j, c)
    ring(-1)
    if center: center(Cx, Cy)
    for nx, h, br in ((-0.97, hc, False), (0.3, hc, False), (0.72, hc // 3, True)): slim_column(I, *at(nx, 1), h + 1, broken=br, seed=int(nx * 20))
    ring(1)
    return {'mid': (Cx, Cy), 'ring': (Cx - rx * 0.62, Cy + ry * 0.75 - hc), 'top': (Cx - rx * 0.15, Cy - ry - hc - 4),
            'rim': [cyl_point(I, cx, cy, R, C * t, zl - 1) for t in (0.55, 0.72, 0.9)]}


def stylobate(I, x0, y0, x1, y1, n=3, hz=2, grow=0.09, floor=None):
    """Plataforma de degraus de mármore. Devolve a altura do piso."""
    for k in range(n):
        g = grow * (n - 1 - k)
        I.box(x0 - g, y0 - g, x1 + g, y1 + g, k * hz, (k + 1) * hz,
              lambda u, v, x, y: GORE[2] if hsh(int(u / 2), 77) > 0.9 else MB[5] if v > hz - 1 else MB[3] if hsh(int(u / 5), k) > 0.15 else MB[1],
              lambda u, v, x, y: MB[3] if v > hz - 1 else MB[2] if hsh(int(u / 5), k) > 0.15 else MB[0],
              top=floor if (k == n - 1 and floor) else (lambda x, y: MB[4]))
    return n * hz


def frieze(lit, f=0, team=True):
    """Entablamento: filetes de ouro, gregas e sangue escorrendo."""
    def fn(u, v, x, y):
        if v > 4: return GOLD[2] if lit else GOLD[1]
        if v < 1: return MB[2] if lit else MB[1]
        if hsh(int(u), 91) > 0.9: return GORE[2]
        if int(u) % 5 in (0, 1) and 1 <= v < 4: return (TEAM[2] if lit else TEAM[1]) if team else TILE[3 if lit else 2]
        return MB[4] if lit else MB[3]
    return fn


def temple(I, x0, y0, x1, y1, zb, hc, zr, f, nx=5, ny=3, roof_to=None, broken=(), door=None, curtains=(), holes=(),
           inner=0.26, stump=1.0, bands=()):
    """Templo com colunata: parede interna escura, colunas, entablamento e telhado de telha roxa.
    roof_to = até onde (x) vai o telhado (o resto desabou); broken = índices das colunas da frente quebradas;
    curtains = vãos da frente com cortina do time. Devolve pontos úteis."""
    rt = roof_to or x1
    zc = zb + hc
    xi, yi = x1 - inner, y1 - inner
    L = (min(rt, xi) - x0 - 0.05) * 17.9
    def wall(lit):
        def fn(u, v, x, y):
            if door and lit:
                o = abs(u - L * door)
                if o < 4.5 and v < 16 - (o / 4.5) ** 2 * 4:
                    if o > 3.5 or v > 15 - (o / 4.5) ** 2 * 4 - 1: return GOLD[1]
                    return ROSE[0] if v < 3 else INSIDE if (f + int(u)) % 7 else (60, 22, 52)
            if int(v) % 7 == 0 or int(u + (int(v) // 7 % 2) * 6) % 12 == 0: return (66, 48, 78) if lit else (48, 34, 60)
            if v > hc - 7: return (62, 44, 74) if lit else (46, 32, 58)                      # sombra do telhado
            if door and lit and abs(u - L * door) < 9 and v < 12: return (138, 78, 110)       # luz que sai da porta
            return (104, 82, 118) if lit else (70, 52, 84)
        return fn
    I.box(x0 + 0.05, y0 + 0.05, min(rt, xi), yi, zb, zc, wall(True), wall(False), top=lambda x, y: INSIDE)
    fx = [x0 + 0.08 + (x1 - x0 - 0.16) * k / (nx - 1) for k in range(nx)]
    ry = [y1 - 0.08 - (y1 - y0 - 0.16) * k / (ny - 1) for k in range(ny)]
    ptsf = [I.P(tx, y1 - 0.06, zb) for tx in fx]
    ptsr = [I.P(x1 - 0.06, ty, zb) for ty in ry]
    for k in curtains:
        A, B = ptsf[k], ptsf[k + 1]
        curtain(I, (A[0] + 2, A[1] - hc + 4), (B[0] - 2, B[1] - hc + 4), hc - 5, f, k=k, part=(k % 2 == 1))
    for k, p in enumerate(reversed(ptsr[1:])):
        tall = rt >= x1 - 0.05
        mcolumn(I, p[0], p[1], hc + 1 if tall else int(hc * stump * (0.45 + 0.3 * hsh(k, 8))), broken=not tall, seed=k + 20)
    for k, p in enumerate(ptsf):
        br = k in broken or fx[k] > rt + 0.05
        mcolumn(I, p[0], p[1], int(hc * stump * (0.4 + 0.4 * hsh(k, 5))) if br else hc + 1, broken=br, seed=k,
                band=(TEAM[2], TEAM[1]) if k in bands else None)
    # entablamento e telhado até rt
    I.box(x0, y0, rt, y1, zc, zc + 5, frieze(True, f), frieze(False, f), top=lambda x, y: INSIDE)
    def gab(x, y):
        return MB[3] if (x + y) % 9 else MB[2]
    R = I.gable_roof_x(x0, y0, rt, y1, zc + 5, zr, over=0.08, front_fn=tile_fn(True, holes), back_fn=tile_fn(False), gable_fn=gab)
    return {'front': ptsf, 'right': ptsr, 'zc': zc, 'ridge': R[3], 'rt': rt}


# ----------------------------------------------------------------------------- arte macabra
def flesh_statue(I, x, y, k=0, ped=4):
    """Corpos retorcidos posando como estátua num pedestal de mármore, com grinalda de ouro."""
    rows = ["...hhh...", "..ahFFa..", "..aFdFa..", "..aarAa..", "...ar.a..", "...TrTA..", "..TTBTT..", "...TBT...", "...TTG...", "...LLG...",
            "...L.L...", "..LL.LL.."] if k % 2 == 0 else [
            ".....aa..", "..hh..a..", ".hFFh.a..", ".hdFTTa..", "..FTTT...", ".aTGTT...", "a..TGG...", "a..TTT...", ".a.LLL...", "...L.LL..",
            "...L..LL.", "..LL....."]
    for j in range(ped):
        for i in range(-5, 6):
            I.px(x + i, y - j, (GOLD[2] if i < 1 else GOLD[1]) if j == ped - 1 else MB[4] if i < -1 else MB[3] if i < 2 else MB[2])
    for j in range(ped - 1): I.px(x + 1, y - j, GORE[2]); I.px(x - 3, y - j, GORE[3] if j else GORE[2])
    stamp(I, x, y - ped, rows, {'a': CORPSE[3], 'A': GOLD[2], 'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'r': GORE[3], 'T': CORPSE[4], 'B': GORE[3],
                                'G': GOLD[2], 'L': CORPSE[3]})


def fountain(I, x, y, f):
    """Fonte de sangue: bacia de mármore e ouro, um corpo em pose no centro, jatos de sangue caindo."""
    for j in range(-5, 6):
        for i in range(-13, 14):
            d = (i / 13.2) ** 2 + (j / 5.4) ** 2
            if d > 1: continue
            I.px(x + i, y - 5 + j, (GOLD[2] if i < 3 else GOLD[1]) if d > 0.8 else GORE[3] if (i * 2 + j * 3 + f * 2) % 11 == 0 else GORE[2] if hsh(i // 3, j, f // 4) > 0.3 else GORE[1])
    for i in range(-13, 14):
        yb = 5.4 * math.sqrt(max(0, 1 - (i / 13.4) ** 2))
        for j in range(1, 7):
            c = MB[4] if i < -5 else MB[3] if i < 5 else MB[2]
            if hsh(i, 12) > 0.82 and j < 5: c = GORE[2]
            if j == 6: c = GOLD[1]
            I.px(x + i, y - 5 + yb + j - 1, c)
    for j in range(9):
        for i in range(-2, 3): I.px(x + i, y - 4 - j, MB[4] if i < 0 else MB[2])
    for i in range(-5, 6): I.px(x + i, y - 13, GOLD[2] if i < 1 else GOLD[1]); I.px(x + i, y - 12, MB[3])
    stamp(I, x, y - 14, ["a...a", ".aha.", ".hFh.", "..T..", ".TTT.", ".TBT.", "..T..", ".LLL.", "L...L"],
          {'a': CORPSE[3], 'h': HAIR, 'F': CORPSE[4], 'T': CORPSE[4], 'B': GORE[3], 'L': CORPSE[3]})
    for d in (-1, 1):                                                                # jatos
        for t in range(12):
            q = t / 11
            px, py = x + d * (2 + q * 8), y - 17 - 14 * q * (1 - q) + q * 12
            if (t + f) % 4: I.px(px, py, GORE[3] if (t + f) % 4 == 1 else GORE[2])
    for i in (-4, 4):
        for j in range(5): I.px(x + i, y - 11 + j, GORE[3] if (j + f) % 4 == 0 else GORE[2])


def banquet(I, x, y, f):
    """Mesa de banquete com toalha roxa: um corpo aberto é o prato, com frutas, taças e velas."""
    for i in range(-13, 14):
        for j in range(8):
            fold = (i + 13) % 5
            I.px(x + i, y - j + (1 if i % 5 == 0 and j == 0 else 0), GOLD[1] if j == 0 else TILE[1] if fold == 0 else TILE[3] if fold < 3 else TILE[2])
        I.px(x + i, y - 8, MB[5] if i % 6 else GOLD[2]); I.px(x + i, y - 9, MB[4])
    stamp(I, x - 1, y - 10, ["......ggg........", "hFF.TGgGgT..LLLLf", "hFdFTGgGgTTLLLLLf", "hhFFTTGGGTTLLLL.."],
          {'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'T': CORPSE[4], 'G': GORE[3], 'g': GUTS[3], 'L': CORPSE[3], 'f': CORPSE[2]})
    I.px(x - 9, y - 10, GORE[3])                                                      # maçã na boca
    for dx, c in ((10, GOLD[2]), (-12, GOLD[2])):
        I.px(x + dx, y - 10, c); I.px(x + dx, y - 11, c); I.px(x + dx - 1, y - 12, c); I.px(x + dx + 1, y - 12, c); I.px(x + dx, y - 12, GORE[2])
    for k, (dx, L) in enumerate(((-4, 5), (2, 7), (6, 4))):
        for j in range(L): I.px(x + dx, y - 8 + j, GORE[2] if j < L - 1 else GORE[3])


def big_mask(I, x, y, f=0, sad=False):
    """Uma das Mil Faces: máscara de porcelana com coroa de pontas de ouro, chorando sangue."""
    rows = ["G...G...G", "gG.GgG.Gg", ".GGGgGGg.", "GWWWWWWwG", "GddWWWddG", "GWddWddwG", "GWrWWWrwG", ".GrWWWrG."]
    rows += [".GWsWsWG.", "..GsssG..", "...GGG..."] if not sad else [".GWsssWG.", "..sWWWs..", "...GGG..."]
    stamp(I, x, y, rows, {'G': GOLD[2], 'g': GOLD[1], 'W': (250, 240, 234), 'w': (204, 182, 192), 'd': INSIDE, 's': GORE[1], 'r': GORE[3]})
    falling_drop(I, x - 2, y - 2, y + 4, f, 1)


CANVAS = {'S': MB[4], 'W': MB[5], 'G': GOLD[2], 'R': GORE[3], 'T': GOLD[1], 'B': GOLD[1], 'K': GOLD[0]}


def framed_sign(I, tx, ty, icon, f, z=15):
    """Placa: quadro com moldura de ouro trabalhada e tela de pele, num cavalete de mármore."""
    x, y = I.P(tx, ty, 0)
    x, y = int(x), int(y)
    for j in range(z + 1): I.px(x, y - j, MB[4]); I.px(x + 1, y - j, MB[2])
    for i in range(14): I.px(x + i, y - z - 1, GOLD[2] if i < 8 else GOLD[1])
    bx, by = x + 2, y - z
    for j in range(13):
        for i in range(13):
            e = min(i, j, 12 - i, 12 - j)
            if e == 0 and (i + j) % 2 and i not in (0, 12): continue
            c = GOLD[2 if i + j < 12 else 1] if e < 2 and not (e == 1) else GOLD[0] if e == 1 else INSIDE if (i * 3 + j) % 7 else TILE[0]
            I.px(bx + i - 1, by + j, c)
    for j, row in enumerate(V2.ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.': I.px(bx + 2 + i, by + 3 + j, CANVAS[ch])


def rose_brazier(I, tx, ty, f, z=0, seed=0):
    return iron_bowl_fire(I, tx, ty, f, z=z, pal=ROSE, seed=seed, legs=[GOLD[0], GOLD[0], GOLD[1]])


def incense(I, x, y, f, n=3, rise=16):
    old = V2.SMOKE; V2.SMOKE = [(226, 168, 196), (180, 120, 160)]
    smoke(I, x, y, f, n=n, rise=rise, drift=4, size=1.8)
    V2.SMOKE = old


def silk_pennant(I, x, y, f, h=14, k=0):
    """Haste de ouro com flâmula comprida de seda do time."""
    for j in range(h): I.px(x, y - j, GOLD[1] if j % 4 else GOLD[2])
    top = y - h
    I.px(x, top, GOLD[3]); I.px(x, top - 1, GOLD[2])
    for i in range(12):
        wy = int(round(math.sin(i * 0.7 - f * math.pi / 4 + k) * 1.8 * (i / 12)))
        for j in range(max(1, 4 - i // 4)): I.px(x + 1 + i, top + 1 + j + wy, TEAM[1] if i % 4 == 3 else TEAM[2])


def petals(I, pts, seed=0):
    """Pétalas e gotas de sangue no chão."""
    for k, (x, y) in enumerate(pts): I.px(x, y, (ROSE[1], GORE[2], ROSE[2])[(k + seed) % 3])


def rubble(I, x, y, seed=0, n=5):
    """Entulho: tambores de coluna e blocos de mármore caídos."""
    for k in range(n):
        dx, dy = int((hsh(k, seed) - 0.5) * 14), int(hsh(k, seed, 2) * 4)
        w = 2 + int(hsh(k, seed, 3) * 2)
        for j in range(w + 1):
            for i in range(-w, w + 1): I.px(x + dx + i, y - dy - j, MB[5] if j == w else MB[4] if i < 0 else MB[2])


def fallen_column(I, x, y, L=16, sl=0.5):
    """Coluna tombada no chão, com a ponta quebrada."""
    for t in range(L):
        for j in range(5):
            c = (MB[2], MB[3], MB[4], MB[5], MB[4])[j]
            if t > L - 4 and hsh(t, j) > 0.5: continue
            I.px(x + t, y - j + math.floor(t * sl), MB[1] if t % 6 == 0 and j < 4 else c)
    for j in range(6): I.px(x - 1, y - j, MB[3]); I.px(x - 2, y - j + (1 if sl > 0 else 0), MB[4])


# ----------------------------------------------------------------------------- centro
def centro(f):
    """O Palácio do Desejo: templo de mármore com colunata, metade desabada, sobre degraus; cortinas do time entre as
    colunas, telhado roxo com remendos de carne viva; atrás, um mirante redondo de colunas em ruína onde um corpo
    queima em fogo rosado, com tripas na cornija; na frente, fonte de sangue, banquete com um corpo servido, estátuas e coluna tombada."""
    I = Iso(3, 96)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    tip = {}
    def martyr(J):
        def fn(x, y):
            x, y = x - 4, y + 2                                                      # corpo em êxtase sobre o fogo rosado
            for i in range(-5, 6):
                for j in range(3): J.px(x + i, y - j, GOLD[2] if j == 2 else GOLD[1])
            def flames(hh, seed):
                for i in range(-5, 6):
                    tp = hh * (1 - (abs(i) / 6) ** 2) * (0.6 + 0.7 * hsh(i + seed, f))
                    for j in range(int(tp)): J.px(x + i, y - 3 - j, ROSE[2] if j < tp * 0.35 and abs(i) < 4 else ROSE[1] if j < tp * 0.75 else ROSE[0])
            flames(12, 3)
            stamp(J, x, y - 4, ["a.....a", "a.hhh.a", ".ahFha.", "..FdF..", "..TTT..", ".TTBTT.", "..TGT..", "..TBT..", "..LLL..", "...L..."],
                  {'a': CORPSE[4], 'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'T': CORPSE[4], 'B': GORE[3], 'G': GORE[2], 'L': CORPSE[3]})
            flames(5, 9)
        return fn
    def tower(J): tip.update(rotunda(J, 0.66, 0.6, 0.64, 53, 23, f, center=martyr(J)))
    OV(tower)
    X, Y = tip['top']
    OV(lambda J: silk_pennant(J, int(X), int(Y) + 1, f, h=10, k=1))
    def body(J):
        stylobate(J, 0.38, 0.72, 2.66, 1.66, n=3, hz=2, floor=floor_fn(2))
        temple(J, 0.46, 0.78, 2.56, 1.56, 6, 25, 47, f, nx=5, ny=3, roof_to=2.02, door=0.5, curtains=(0, 2))
    OV(body)
    e = lambda t, z=31: I.P(0.46 + 1.56 * t, 1.56, z)
    gold_drips(I, [(e(t)[0], e(t)[1] + 1) for t in (0.04, 0.17, 0.31, 0.44, 0.58, 0.7, 0.83, 0.95)], f, seed=2)
    X, Y = I.P(0.86, 1.4, 41)
    OV(lambda J: flesh_patch(J, X, Y, 5, 4, f, 'eye', k=2, seed=1))
    X, Y = I.P(1.66, 1.4, 41)
    OV(lambda J: flesh_patch(J, X, Y, 5, 4, f, 'mouth', k=0, seed=2))
    X, Y = e(0.5, 33)
    OV(lambda J: big_mask(J, int(X), int(Y) + 5, f))
    a, b, c = tip['rim']                                          # tripas e sangue no mirante
    for k, t in enumerate((0.2, 0.34, 0.5, 0.64, 0.78)):
        X, Y = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
        for j in range(5 + int(hsh(k, 41) * 11)): I.px(X, Y + j, GORE[3] if k % 2 and j % 5 else GORE[2])
    entrails(I, [a, b, c], f, sag=4)
    A = I.P(2.06, 1.2, 33)
    OV(lambda J: hanging_body(J, int(A[0]) + 2, int(A[1]) + 4, f, k=2, chain_len=2))
    def stairs(J):
        for k in range(4):
            J.box(1.06, 1.66 + k * 0.1, 1.56, 1.76 + k * 0.1, 0, max(6 - k * 1.6, 1), lambda u, v, x, y: GORE[2] if 2.5 < u < 6.5 else MB[4], lambda u, v, x, y: MB[2],
                  top=lambda x, y, z=max(6 - k * 1.6, 1): GORE[2] if abs(((x - J.ox) / 16 + (y - J.oy + z) / 8) / 2 - 1.31) < 0.13 else MB[5])
    OV(stairs)
    OV(lambda J: flesh_statue(J, 6, oy + 26, k=0))
    OV(lambda J: fallen_column(J, 71, oy + 40, L=17, sl=-0.5))
    OV(lambda J: flesh_statue(J, 89, oy + 28, k=1))
    OV(lambda J: fountain(J, 24, oy + 39, f))
    OV(lambda J: banquet(J, 53, oy + 46, f))
    petals(I, [(16 + (k * 17) % 62, oy + 33 + (k * 7) % 12) for k in range(12)])
    sx_, sy_ = I.P(1.5, 1.4)
    I.shadow(sx_, sy_, 47, 20, 0.4)
    return I


# ----------------------------------------------------------------------------- casa
def casa(f):
    """Casa: capelinha de mármore em ruína sobre degraus, com duas colunas na porta; meio telhado de telha roxa, a
    outra metade desabou e foi coberta com seda listrada presa por cordões de ouro; olho de carne costurado na
    parede, tripas na cornija, pele exposta, estátua segurando a própria cabeça e lira de ossos."""
    I = Iso(2, 70)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    x0, y0, x1, y1, zb, zc = 0.4, 0.42, 1.62, 1.34, 4, 22
    P = lambda t, z, d=0.0: (I.P(x0 + (x1 - x0) * t, y1 + d, z))
    xm = 1.0
    def body(J):
        stylobate(J, x0 - 0.1, y0 - 0.1, x1 + 0.1, y1 + 0.2, n=2, hz=2)
        L = (x1 - x0) * 17.9
        base = marble_fn(True, 1)
        def left(u, v, x, y):
            o = abs(u - L * 0.3)
            if o < 4 and v < 13 - (o / 4) ** 2 * 3:
                if o > 3 or v > 12 - (o / 4) ** 2 * 3: return GOLD[2]
                if o > 1.3 + 0.1 * v + (0.5 if f % 8 in (2, 3, 4) else 0): return TILE[3] if int(u) % 2 else TILE[2]
                return ROSE[0] if v < 4 else INSIDE
            return base(u, v, x, y)
        J.box(x0, y0, x1, y1, zb, zc, left, marble_fn(False, 2), top=lambda x, y: INSIDE)
        J.box(x0 - 0.04, y0 - 0.04, x1 + 0.04, y1 + 0.04, zc, zc + 4, lambda u, v, x, y: GOLD[2] if v > 3 else (TEAM[2] if int(u) % 5 < 2 else MB[4]),
              lambda u, v, x, y: GOLD[1] if v > 3 else (TEAM[1] if int(u) % 5 < 2 else MB[3]), top=lambda x, y: INSIDE)
        J.gable_roof_x(x0, y0, xm, y1, zc + 4, zc + 16, over=0.07, front_fn=tile_fn(True), back_fn=tile_fn(False), gable_fn=lambda x, y: INSIDE)
        ym = (y0 + y1) / 2
        R0, R1 = J.P(xm + 0.04, ym, zc + 15), J.P(x1 + 0.06, ym, zc + 10)             # seda sobre a metade desabada
        E0, E1 = J.P(xm + 0.04, y1 + 0.1, zc + 4), J.P(x1 + 0.1, y1 + 0.1, zc + 1)
        B1 = J.P(x1 + 0.1, y0 - 0.05, zc + 2)
        def silk(x, y):
            u, v = J._roof_uv(x, y, E0, E1, R0)
            st = int(u + 1.4 * math.sin(v * 3 + f * math.pi / 4)) % 10
            if v < 0.1: return GOLD[2]
            if st < 5: return TEAM[1] if st == 0 else TEAM[3] if st == 2 and v > 0.4 else TEAM[2]
            return MB[2] if st == 5 else MB[4] if st < 9 else MB[3]
        J.fill(J.poly([R0, R1, E1, E0]), silk)
        for i in range(int(E1[0] - E0[0])):                                          # barra de borlas
            t = i / (E1[0] - E0[0])
            for j in range(1 + (i % 3 == 1)): J.px(E0[0] + i, E0[1] + (E1[1] - E0[1]) * t + 1 + j, GOLD[2] if i % 3 == 1 else GOLD[1])
        J.fill(J.poly([R1, B1, E1]), lambda x, y: TILE[1] if (x + y) % 4 == 0 else TILE[2])
    OV(body)
    for t in (0.06, 0.56):
        X, Y = P(t, zb, 0.1)
        OV(lambda J: mcolumn(J, X, Y, 20, seed=int(t * 10), band=(TEAM[2], TEAM[1]) if t > 0.5 else None))
    X, Y = P(0.84, 14)
    OV(lambda J: flesh_patch(J, X, Y, 4, 5, f, 'eye', k=1))
    X, Y = I.P(0.7, 1.2, 33)
    OV(lambda J: flesh_patch(J, X, Y, 4, 3, f, None, k=1, seed=3))
    A, B, C_ = I.P(x1 + 0.05, y1 + 0.05, zc), I.P(x1 + 0.05, (y0 + y1) / 2, zc), I.P(x1 + 0.05, y0, zc)
    entrails(I, [A, B, C_], f, sag=2.6)
    X, Y = I.P(x1 + 0.02, (y0 + y1) / 2, 5)
    for j in range(-13, 3):                                                          # mancha de sangue atrás da pele
        for i in range(-6, 7):
            if (i / 6.2) ** 2 + ((j + 6) / 7.5) ** 2 < 1 + 0.5 * (hsh(i, j) - 0.5): I.px(X + i, Y + j + i * -0.5, GORE[1] if hsh(i, j, 3) > 0.35 else GORE[0])
    for i in (-4, -1, 3):
        for j in range(3 + i % 3): I.px(X + i, Y + 2 + j - i * 0.5, GORE[2])
    stamp(I, X, Y + 1, FLAYED, flayed_col(True))
    gold_drips(I, [P(t, zc, 0.04) for t in (0.18, 0.3, 0.42, 0.68, 0.78)], f, seed=4)
    OV(lambda J: flesh_statue(J, 7, oy + 20, k=0))
    OV(lambda J: bone_lyre(J, 54, oy + 27))
    OV(lambda J: fallen_column(J, 17, oy + 25, L=13))
    petals(I, [(16 + (k * 13) % 34, oy + 26 + (k * 5) % 6) for k in range(9)], 1)
    blood_pool(I, 8, oy + 21, w=4, seed=2)
    sx_, sy_ = I.P(1.1, 1.05)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- quartel
def hook_frame(I, x, y, f, k=0):
    """Moldura de ouro com um corpo suspenso pelos braços em sedas, usado de alvo de treino."""
    for j in range(20): I.px(x - 8, y - j, GOLD[2] if j % 5 else GOLD[1]); I.px(x + 8, y - j, GOLD[1] if j % 5 else GOLD[0])
    for i in range(-9, 10):
        I.px(x + i, y - 19, GOLD[2] if i < 2 else GOLD[1])
    for d in (-8, 8):
        for i in range(-2, 3): I.px(x + d + i, y, MB[4] if i < 1 else MB[2]); I.px(x + d + i, y + 1, MB[2])
    I.px(x - 9, y - 20, GOLD[2]); I.px(x + 9, y - 20, GOLD[1]); I.px(x, y - 20, GOLD[2]); I.px(x, y - 21, GOLD[3])
    sw = [0, 0, 1, 1, 0, 0, -1, -1][(f + k * 2) % FR]
    for j in range(3): I.px(x - 4 + sw, y - 18 + j, TILE[4]); I.px(x + 4 + sw, y - 18 + j, TILE[4])
    stamp(I, x + sw, y - 3, ["a.......a", "a..hhh..a", ".a.hFF.a.", ".aaFdFaa.", "...TTT...", "..TTBTT..", "..TGTBT..", "...TGT...", "...TTT...",
                             "...LGL...", "...L.L...", "...L.L...", "...f.f..."],
          {'a': CORPSE[3], 'h': HAIR, 'F': CORPSE[4], 'd': GORE[1], 'T': CORPSE[4], 'B': GORE[3], 'G': GORE[2], 'L': CORPSE[3], 'f': CORPSE[2]}, k % 2 == 1)
    for t in range(6):                                                               # lâmina cravada no alvo
        I.px(x + 2 + t, y - 9 - t, (228, 226, 240) if t < 4 else GOLD[2])
    I.px(x + 5, y - 14, GOLD[1]); I.px(x + 7, y - 12, GOLD[1])
    falling_drop(I, x + sw, y - 3, y + 2, f, k)


def blade_rack(I, x, y):
    """Suporte de mármore e ouro com foice curva, espadas finas e foice: lâminas bem separadas."""
    for dx in (-10, 10):
        for j in range(9): I.px(x + dx, y - j, MB[4] if dx < 0 else MB[2]); I.px(x + dx + 1, y - j, MB[2] if dx < 0 else MB[1])
    for i in range(-10, 12): I.px(x + i, y - 9, GOLD[2] if i < 2 else GOLD[1]); I.px(x + i, y - 3, GOLD[1])
    for k in range(4):
        bx, by = x - 7 + k * 5, y - 1
        if k % 2 == 0:                                                               # foice curva
            for j in range(17): I.px(bx, by - j, TILE[3] if j % 4 else GOLD[2])
            for i, dy in ((-1, 17), (0, 18), (1, 18), (2, 17), (3, 16), (3, 15)): I.px(bx + i, by - dy, (228, 226, 240)); I.px(bx + i, by - dy + 1, (150, 144, 170))
        else:                                                                        # espada fina
            for j in range(17): I.px(bx, by - j, GOLD[1] if j < 3 else (228, 226, 240) if j % 5 else (176, 170, 194))
            for i in (-1, 1): I.px(bx + i, by - 3, GOLD[2])
            I.px(bx, by - 14, GORE[3]); I.px(bx, by - 13, GORE[3]); I.px(bx, by - 12, GORE[2])


def quartel(f):
    """Escola dos Duelistas: pórtico de colunas em L em volta de um pátio de mosaico manchado de sangue, telhado roxo
    remendado com carne, uma ponta desabada; no pátio, corpos suspensos em molduras de ouro servem de alvo, com
    lâminas cravadas; suporte de foices e espadas finas e a placa das espadas cruzadas."""
    I = Iso(3, 78)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    OV(lambda J: J.box(0.15, 0.15, 2.85, 2.7, 0, 2, lambda u, v, x, y: MB[4] if v > 1 else MB[2], lambda u, v, x, y: MB[3] if v > 1 else MB[1], top=floor_fn(5, blood=0.95)))
    def wing(J):                                                                     # ala da esquerda (ao longo de y)
        x0, y0, x1, y1, zb, zc = 0.2, 0.5, 0.72, 2.3, 2, 21
        dark = lambda u, v, x, y: (48, 34, 60) if int(v) % 7 == 0 or v > 14 else (84, 64, 98)
        J.box(x0, y0, x0 + 0.16, y1, zb, zc, marble_fn(True, 7), dark)
        pts = [J.P(x1 - 0.06, y1 - 0.1 - (y1 - y0 - 0.36) * k / 3, zb) for k in range(4)]
        for k, p in reversed(list(enumerate(pts))): mcolumn(J, p[0], p[1], zc - zb + 1, seed=k + 30, band=(TEAM[2], TEAM[1]) if k == 1 else None)
        J.box(x0, y0, x1, y1, zc, zc + 4, frieze(True, f), frieze(False, f), top=lambda x, y: TILE[2])
        A, B = J.P(x0 - 0.05, y1 + 0.06, zc + 12), J.P(x0 - 0.05, y0, zc + 12)
        C, D = J.P(x1 + 0.08, y0, zc + 3), J.P(x1 + 0.08, y1 + 0.06, zc + 3)
        fn = tile_fn(False)
        J.fill(J.poly([A, B, C, D]), lambda x, y: fn(x, y, J._roof_uv(x, y, A, B, D)))
        J.fill(J.poly([A, D, J.P(x0 - 0.05, y1 + 0.06, zc + 3)]), lambda x, y: MB[4] if (x + y) % 8 else MB[3])
    OV(lambda J: temple(J, 0.2, 0.2, 2.78, 0.78, 2, 23, 37, f, nx=6, ny=2, roof_to=2.3, door=0.62, curtains=(2,), bands=(4,), inner=0.3, stump=0.45))
    OV(wing)
    gold_drips(I, [(I.P(t, 0.78, 25)) for t in (0.9, 1.15, 1.34, 1.6, 1.82, 2.05, 2.2)], f, seed=3)
    X, Y = I.P(0.5, 1.45, 30)
    OV(lambda J: flesh_patch(J, X, Y, 5, 4, f, 'eye', k=1, seed=2))
    X, Y = I.P(1.75, 0.66, 32)
    OV(lambda J: flesh_patch(J, X, Y, 5, 3, f, 'mouth', k=3, seed=4))
    X, Y = I.P(2.3, 0.49, 37)
    OV(lambda J: silk_pennant(J, int(X) - 1, int(Y) + 1, f, h=12, k=2))
    X, Y = I.P(0.45, 2.36, 26)
    OV(lambda J: big_mask(J, int(X), int(Y) + 4, f, sad=True))
    OV(lambda J: blade_rack(J, 79, oy + 33))
    OV(lambda J: hook_frame(J, 36, oy + 37, f, k=0))
    OV(lambda J: hook_frame(J, 57, oy + 42, f, k=1))
    OV(lambda J: framed_sign(J, 0.32, 2.9, 'war', f))
    for k, (x, y) in enumerate(((36, 39), (57, 44))): blood_pool(I, x, oy + y, w=4, seed=k)
    sx_, sy_ = I.P(1.5, 1.4)
    I.shadow(sx_, sy_, 47, 21, 0.4)
    return I


# ----------------------------------------------------------------------------- peças dos outros dez
def pediment_roof(I, x0, y0, x1, y1, z, zr, over=0.07, back_to=None):
    """Telhado de duas águas com o frontão virado para a frente-esquerda (cumeeira ao longo de y)."""
    xa, xb, ya, yb = x0 - over, x1 + over, (back_to if back_to is not None else y0 - over), y1 + over
    xm = (x0 + x1) / 2
    R0, R1 = I.P(xm, ya, zr), I.P(xm, yb, zr)
    fl, fr = tile_fn(True), tile_fn(False)
    EL, ER = I.P(xa, ya, z), I.P(xb, ya, z)
    I.fill(I.poly([R0, R1, I.P(xa, yb, z), EL]), lambda x, y: fl(x, y, I._roof_uv(x, y, R0, R1, EL)))
    I.fill(I.poly([R0, R1, I.P(xb, yb, z), ER]), lambda x, y: fr(x, y, I._roof_uv(x, y, R0, R1, ER)))
    A, T, B = I.P(xa, yb, z), R1, I.P(xb, yb, z)
    def tymp(x, y):
        if x < T[0]: top = A[1] + (T[1] - A[1]) * (x - A[0]) / max(T[0] - A[0], 1)
        else: top = T[1] + (B[1] - T[1]) * (x - T[0]) / max(B[0] - T[0], 1)
        bot = A[1] + (B[1] - A[1]) * (x - A[0]) / max(B[0] - A[0], 1)
        if y - top < 2.2: return GOLD[2] if x < T[0] else GOLD[1]
        if bot - y < 1.6: return GOLD[1]
        return (92, 58, 100)
    I.fill(I.poly([A, T, B]), tymp)
    return {'tip': T, 'mid': ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2 - 2), 'A': A, 'B': B}


def cone_roof(I, cx, cy, R0, R1, z0, z1, curve=0.0):
    """Telhado cônico baixo de telha roxa com beira de ouro."""
    steps = int((z1 - z0 + (R0 - R1) * 12) * 3)
    for st in range(steps + 1):
        h = st / steps
        rr = R0 + (R1 - R0) * (h ** (1 - curve))
        Cx, Cy = I.P(cx, cy, z0 + (z1 - z0) * h)
        rx, ry = rr * 16 * SQ2, rr * 8 * SQ2
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / max(rx, 0.1)
            if abs(nx) > 1: continue
            u = math.asin(nx) * R0 * 16 * SQ2
            b = 4 if nx < -0.45 else 3 if nx < 0.2 else 2 if nx < 0.7 else 1
            if h < 0.07: c = GOLD[2] if nx < 0.3 else GOLD[1]
            else: c = TILE[max(b - 1, 0)] if int(u + (int(h * 9) % 2) * 2) % 4 == 0 or int(h * (z1 - z0)) % 4 == 0 else TILE[min(b, 3)]
            I.px(x, int(Cy + ry * math.sqrt(1 - nx * nx)), c)
    return I.P(cx, cy, z1)


def rose_flames(I, x, y, f, w=5, h=12, seed=0):
    """Chama rosada viva: (x, y) = centro da base."""
    for i in range(-w, w + 1):
        tp = h * (1 - (abs(i) / (w + 1)) ** 2) * (0.6 + 0.55 * hsh(i + seed, f % FR))
        for j in range(int(tp)):
            r = max(abs(i) / (w + 0.6), j / max(tp, 1))
            I.px(x + i + (int(round(math.sin(f * math.pi / 4 + j * 0.6))) if j > 5 else 0), y - j,
                 ROSE[0] if r > 0.84 else ROSE[1] if r > 0.5 else ROSE[2] if r > 0.25 else ROSE[3])


def sawhorse_body(I, x, y, f):
    """Cavalete de mármore com um tronco atravessado, um condenado amarrado em cima e a serra comprida de arco de
    ouro indo e voltando no meio dos dois."""
    for dx in (-9, 8):
        I.line((x + dx - 3, y), (x + dx, y - 6), MB[4]); I.line((x + dx + 3, y), (x + dx, y - 6), MB[2])
        I.line((x + dx - 2, y), (x + dx + 1, y - 6), MB[4])
    for i in range(-13, 14):
        for j, c in enumerate((WOOD[1], WOOD[2], WOOD[3], WOOD[2])): I.px(x + i, y - 6 - j, c if (i * 3 + j) % 7 else WOOD[1])
    for j in range(4): I.px(x - 14, y - 6 - j, CUT[1]); I.px(x - 13, y - 6 - j, CUT[2])
    stamp(I, x - 1, y - 10, ["hFF..TTTGGLLLLf..", "hFdFaTTTgGLLLLLLf", "hhFFaTTTGGLLL...."],
          {'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'a': CORPSE[2], 'T': CORPSE[4], 'G': GORE[3], 'g': GUTS[3], 'L': CORPSE[3], 'f': CORPSE[2]})
    off = [-3, -1, 1, 3, 3, 1, -1, -3][f % FR]
    cx = x + 1
    for j in range(5): I.px(cx - 1, y - 6 + j, GORE[2] if j < 4 else GORE[3]); I.px(cx + 1, y - 7 + j, GORE[3] if j % 2 else GORE[2])
    for i in range(-11, 12):                                                         # lâmina dentada e arco de ouro
        s = int(round(i * 0.18))
        I.px(cx + i + off, y - 11 - s, GORE[2] if abs(i + off) < 3 else (228, 226, 240))
        if i % 2: I.px(cx + i + off, y - 10 - s, GORE[3] if abs(i + off) < 4 else (150, 144, 170))
        I.px(cx + i + off, y - 12 - s - int(round(6 * math.sqrt(1 - (i / 11.2) ** 2))), GOLD[2] if i < 3 else GOLD[1])
    for k in range(4):
        a = (f * 2 + k * 3) % 8
        I.px(cx - 3 + k * 2, y - 12 - a, GORE[3] if a < 5 else GORE[2])


def skin_sail(I, hx, hy, f):
    """Quatro velas de pele humana esticada em varas de ouro, com costuras e uma faixa do time."""
    rot = f * (90 / FR)
    for k in range(4):
        a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        for t2 in range(10, 45):
            t = t2 / 2
            wd = 3.5 + (t - 5) * 0.28
            s = 0.0
            while s < wd:
                c = SKIN[3] if hsh(int(t / 2), int(s / 2), 3) > 0.35 else SKIN[2]
                if int(t) % 5 == 0: c = BONE[2]
                if s > wd - 1: c = GORE[2] if int(t) % 2 else SKIN[1]
                if 15.5 < t < 18.5: c = TEAM[2] if s < wd - 1 else TEAM[1]
                if t > 21: c = GORE[2] if int(s * 2) % 2 else SKIN[1]
                I.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
                s += 0.5
        for t in range(2, 23): I.px(hx + ux * t, hy + uy * t, GOLD[2] if t % 4 else GOLD[1])


def mill_grind(I, x, y, f):
    """Mó de mármore moendo um corpo, com calha de ouro por onde o sangue escorre."""
    rows = ["..LL.LL......" if f % 4 >= 2 else ".LL..LL......", "..L..L.......", "..LLLL.......", ".GTTTTG......", "sSSSSSSSSSSs.", "SSsSSSsSSSsSS",
            "aaaaaaaaaaaab", "GaaGaaaaGaabb", "GbbGbbbbGbbb.", "AAAAAAAAAAAAA", ".AAAAAAAAAAB."]
    stamp(I, x, y, rows, {'L': CORPSE[3], 'T': CORPSE[2], 'G': GORE[3], 's': MB[3], 'S': MB[5], 'a': MB[4], 'b': MB[2], 'A': GOLD[1], 'B': GOLD[0]})
    falling_drop(I, x - 5, y - 3, y + 1, f, 1)


def gold_bow(I, x, y, h=10):
    """Arco de ouro em pé com corda de tendão e uma flecha armada; (x, y) = meio."""
    for t in range(-h, h + 1):
        b = int(round(5 * (1 - (t / h) ** 2)))
        I.px(x + b, y + t, GOLD[2]); I.px(x + b + 1, y + t, GOLD[1] if abs(t) < h - 1 else GOLD[2])
        if abs(t) < h: I.px(x, y + t, (236, 206, 206))
    I.px(x - 1, y - h, GOLD[2]); I.px(x - 1, y + h, GOLD[1])
    for i in range(-2, 9): I.px(x + i, y, (228, 226, 240) if i > 6 else TILE[3] if i < 0 else WOOD[4])


def stuck_arrow(I, x, y, d=1, L=5):
    for t in range(L): I.px(x + d * t, y - t // 2, GOLD[1] if t % 2 else GOLD[2])
    I.px(x + d * L, y - L // 2, TILE[4]); I.px(x + d * L, y - L // 2 - 1, TILE[3]); I.px(x + d * (L - 1), y - L // 2 - 1, TILE[4])


def flesh_target(I, x, y, f, k=0):
    """Alvo redondo em cavalete de ouro: anéis brancos e roxos com um rosto arrancado no centro, cravado de flechas."""
    I.line((x - 4, y), (x, y - 8), GOLD[2]); I.line((x + 5, y), (x + 1, y - 8), GOLD[1])
    r = 7
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = math.hypot(i, j)
            if d > r + 0.2: continue
            c = GOLD[2 if i + j < 1 else 1] if d > r - 0.9 else MB[4 if i < 3 else 3] if d > 4.7 else TILE[3 if i + j < 1 else 2]
            I.px(x + i, y - 10 + j, c)
    stamp(I, x, y - 8, [".SSS.", "SdSdS", "SSSSS", ".mmm.", ".SmS."], {'S': SKIN[3], 'd': HOLE, 'm': GORE[0]})
    for j in range(4 + k): I.px(x - 1, y - 7 + j, GORE[3] if j % 3 else GORE[2])
    stuck_arrow(I, x + 1, y - 11, 1 if k % 2 == 0 else -1); stuck_arrow(I, x - 3, y - 13, -1, L=4)


PALEB = [(128, 96, 122), (176, 144, 164), (216, 190, 200), (242, 226, 228)]
BEAST = ["G.G.G.....................",
         "GGGGG.HH..................",
         "WWWWGHHHH.................",
         "dWdWgPHHH.............B...",
         "WWWWgPPHHH............bB..",
         "rWrWgPPPHHH............Bb.",
         "rWWg.PPPPHH............bB.",
         "r....PPPPpHGgMMMMMM...Bb..",
         "....PPPPPPPGgMmMMmMMM.bB..",
         "....PPPPPPPGTTTMMMmMMMB...",
         "....PPrPrPPGTTTTMMMMmMMM..",
         ".....PrPrPpGTTTTMmMMMMMm..",
         ".....PPPPPpGTTTTMMMMMMMm..",
         "......aa.aa..T.TmMMMmMMm..",
         "......aa..aa.......MMm.Mm.",
         "......a....a.......Mm...m.",
         "......a....a......Mm....m.",
         "......a....a......m.....Mm",
         ".....aa...aa......m......m",
         "....aaa..aaa.....kk.....kk",
         "...a.a..a.a..............."]


def pale_beast(I, x, y, f, flip=False):
    """Montaria de Ashaeloth: fera de carne exposta com braços humanos no lugar das patas da frente, rabo de
    vértebras e uma das Mil Faces pregada no lugar do rosto."""
    rows = list(BEAST)
    if f % 8 in (3, 4):                                                              # o rabo chicoteia
        rows[3] = "dWdWgPHHH............B...."; rows[4] = "WWWWgPPHHH...........bB..."; rows[5] = "rWrWgPPPHHH...........Bb.."
    if f % 8 in (5, 6): rows[4] = "WdddgPPHHH............bB.."
    stamp(I, x, y, rows, {'G': GOLD[2], 'g': GOLD[1], 'W': (250, 240, 234), 'H': HAIR, 'd': HOLE, 'r': GORE[3], 'P': PALEB[2], 'p': PALEB[1],
                          'M': MEAT[2], 'm': MEAT[0], 'B': BONE[3], 'b': BONE[2], 'T': TEAM[2], 'a': PALEB[1], 'k': MEAT[0]}, flip)


def stall_head(I, x, y, f, k=0):
    """Fera mascarada espiando da baia escura."""
    dy = 1 if (f + k * 3) % 8 in (2, 3, 4) else 0
    stamp(I, x, y + dy, ["G.G.G", "GGGGG", "WdWdW", "WWWWW", "rWsWr", "rWWWr", "PP.PP"], {'G': GOLD[2], 'W': (250, 240, 234), 'd': HOLE, 'r': GORE[3], 's': GORE[1], 'P': PALEB[1]})


def gilding(I, x, y, f):
    """Banho de ouro: um caldeirão pendurado derrama ouro derretido sobre um condenado ajoelhado, que vira estátua."""
    for dx in (-8, 8):
        for q in (0, 1): I.line((x + dx + q, y), (x + int(dx * 0.4) + q, y - 24), MB[4 - q] if dx < 0 else MB[2 - q])
    for i in range(-3, 5): I.px(x + i, y - 24, GOLD[2]); I.px(x + i, y - 25, GOLD[1])
    for j in range(4): I.px(x, y - 23 + j, IRONG[4])
    for j in range(5):
        for i in range(-4, 5):
            if abs(i) <= 4 - (j > 3) - (j > 2): I.px(x + i, y - 19 + j, GOLD[2 + (i + f) % 2] if j == 0 else (78, 66, 92) if i < 0 else (52, 42, 64))
    for j in range(4): I.px(x - 1 + (j + f) % 2, y - 14 + j, GOLD[3]); I.px(x, y - 14 + j, GOLD[2])
    stamp(I, x, y, ["..GGG..", ".GGHGG.", ".GdGdG.", "..GGG..", ".GGGGG.", "GGHGGGG", "GTGTGTG", "a.TTT.a", "aTTTTTa", ".LLLLL.", "LLL.LLL"],
          {'G': GOLD[2], 'H': GOLD[3], 'd': HOLE, 'T': CORPSE[4], 'a': CORPSE[2], 'L': CORPSE[3]})
    for i in range(-5, 6): I.px(x + i, y + 1, GOLD[1] if (i + f) % 3 else GOLD[2])


def gold_statue(I, x, y):
    """Vítima já transformada em estátua de ouro."""
    for j in range(3):
        for i in range(-4, 5): I.px(x + i, y - j, MB[4] if i < 0 else MB[2])
    stamp(I, x, y - 3, ["a.....a", "aa.GG.a", ".aGGg.a", "..dGdaa", "..GGgg.", "..GGg..", "..GHg..", "..GGg..", "..GGg..", "..G.g..", ".GG.gg."],
          {'a': GOLD[1], 'G': GOLD[2], 'H': GOLD[3], 'g': GOLD[0], 'd': HOLE})


def gold_anvil(I, x, y, f):
    """Bigorna num tambor de coluna, com uma lâmina em brasa rosada e o martelo batendo."""
    for j in range(7):
        for i in range(-5, 6): I.px(x + i, y - j, MB[1] if i in (-3, 0, 3) and j < 6 else MB[4] if i < 0 else MB[2])
    stamp(I, x, y - 7, ["..LLLLLLLL..", "HMMMMMMMMMM.", ".HMMMMMMMM..", "....DDDD...."],
          {'L': (176, 170, 194), 'M': (108, 98, 126), 'H': (140, 130, 158), 'D': (70, 60, 86)})
    for i in range(-7, 7): I.px(x + i, y - 11, ROSE[3] if (i + f) % 5 == 0 else ROSE[2] if i > -4 else GOLD[2])
    up = [6, 8, 9, 7, 0, 1, 3, 5][f % FR]
    for i in range(-2, 3):
        for j in range(3): I.px(x + 1 + i, y - 12 - up - j, GOLD[2] if j == 2 else GOLD[1])
    for j in range(5): I.px(x + 4 + j, y - 13 - up - j // 2, TILE[3])
    if up == 0:
        for k in range(5): I.px(x - 6 + k * 3, y - 13 - (k * 5) % 4, ROSE[3])


TOMES2 = [(158, 42, 58), (96, 120, 96), (206, 160, 70), (112, 62, 134), (226, 206, 176), (74, 88, 140), (168, 98, 62)]


def book_shelf(u, v, per=8):
    """Estante com prateleiras de ouro e livros coloridos, para fachadas abertas."""
    row, dv = int(v) // per, int(v) % per
    if dv == 0: return GOLD[1] if int(u) % 6 else GOLD[2]
    if dv == per - 1: return INSIDE
    b = int(u) // 2
    hgt = per - 4 + int(hsh(b, row, 2) * 3)
    if dv > hgt: return INSIDE
    if hsh(b, row, 9) > 0.94: return BONE[3] if dv in (1, 2, 3) else INSIDE
    c = TOMES2[int(hsh(b, row, 3) * len(TOMES2)) % len(TOMES2)]
    if dv == hgt - 1 and hsh(b, row, 4) > 0.5: return GOLD[2]
    return c if int(u) % 2 == 0 else tuple(int(q * 0.7) for q in c)


def big_open_book(I, x, y):
    """Livro aberto esculpido, de páginas de pele, com letras de sangue e bordas de ouro."""
    for i in range(-11, 12):
        a = abs(i)
        top = y - 10 - (2 if 2 < a < 8 else 1 if a in (2, 8, 9) else 0)
        for yy in range(top, y - 1):
            c = SKIN[3] if i < 0 else SKIN[2]
            if a == 0: c = GORE[1]
            elif a == 11 or yy == top: c = (250, 226, 200) if i < 0 else SKIN[3]
            elif (yy - y) % 2 == 0 and 2 < a < 10 and hsh(i // 3, yy) > 0.25: c = GORE[2]
            I.px(x + i, yy, c)
        I.px(x + i, y - 1, GOLD[2] if i < 2 else GOLD[1]); I.px(x + i, y, GOLD[1] if i < 2 else GOLD[0])


def living_desk(I, x, y, f):
    """Escriba esfolado escrevendo com sangue nas costas de um condenado de quatro, que serve de mesa."""
    stamp(I, x - 5, y, [".hhh..", "hMMMh.", ".MdMd.", ".mMMr.", "PPPMMm", "PPPp.M", "PPPp..", "PPPPp.", "PPPPp.", "PPPPPp"],
          {'h': GOLD[1], 'M': MEAT[2], 'm': MEAT[0], 'd': HOLE, 'r': GORE[3], 'P': TILE[3], 'p': TILE[1]})
    qx = x + 1 + [0, 1, 2, 3, 2, 1, 0, 0][f % FR]
    for j in range(4): I.px(qx + j // 2, y - 7 - j, (250, 246, 246) if j else GORE[3])
    stamp(I, x + 7, y, ["TTTTTTTTT...", "TGTGTTGTTFh.", "TTTTTTTTTFFh", ".L....a..dFh", ".L....a..FF.", "LL....a....."],
          {'T': CORPSE[4], 'G': GORE[3], 'L': CORPSE[3], 'a': CORPSE[3], 'F': CORPSE[4], 'h': HAIR, 'd': HOLE})


def bloody_skin(I, x, y):
    """Pele esfolada pregada na parede da direita, sobre uma mancha de sangue que escorre."""
    for j in range(-13, 3):
        for i in range(-6, 7):
            if (i / 6.2) ** 2 + ((j + 6) / 7.5) ** 2 < 1 + 0.5 * (hsh(i, j) - 0.5): I.px(x + i, y + j + i * -0.5, GORE[1] if hsh(i, j, 3) > 0.35 else GORE[0])
    for i in (-4, -1, 3):
        for j in range(3 + i % 3): I.px(x + i, y + 2 + j - i * 0.5, GORE[2])
    stamp(I, x, y, FLAYED, flayed_col(True))


def book_pile(I, x, y, n=4, seed=0):
    for k in range(n):
        c = TOMES2[int(hsh(k, seed) * 7) % 7]
        o = int(hsh(k, seed, 2) * 3) - 1
        for i in range(-4, 5):
            I.px(x + i + o, y - k * 2, (236, 224, 200) if i in (4, 3) else tuple(int(q * 0.75) for q in c))
            I.px(x + i + o, y - k * 2 - 1, GOLD[2] if i == -2 else c)


def organ_pipe(I, x, y, h, f, k=0, face=False):
    """Tubo de órgão de ouro com boca; face = rosto humano gritando no alto."""
    x, y = int(round(x)), int(round(y))
    for j in range(h):
        for i in (-1, 0, 1): I.px(x + i, y - j, (GOLD[2], GOLD[3] if j % 6 else GOLD[2], GOLD[0])[i + 1])
    for j in (4, 5): I.px(x, y - j, INSIDE); I.px(x - 1, y - j, GOLD[0])
    for i in (-1, 0, 1): I.px(x + i, y - 7, GOLD[0])
    if face:
        op = (f + k * 3) % 8 < 4
        stamp(I, x, y - h + 1, [".hhh.", "hFFFh", "FdFdF", "FFFFF", ".mmm." if op else ".FmF.", ".FmF." if op else ".FFF."],
              {'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'm': GORE[0]})
    else:
        for i in (-1, 0, 1): I.px(x + i, y - h, GOLD[3] if i else INSIDE)


# ----------------------------------------------------------------------------- serraria
def serraria(f):
    """Serraria: pórtico de mármore com frontão virado para a frente; debaixo dele a pilha de toras de pontas
    amarelas com um morto no meio; do lado, o cavalete onde a serra de arco de ouro corta tronco e condenado."""
    I = Iso(2, 72)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    x0, y0, x1, y1, zb, zc = 0.42, 0.2, 1.72, 1.12, 4, 25
    dk = lambda u, v, x, y: (48, 34, 60) if int(v) % 7 == 0 or v > 15 else (84, 64, 98)
    tip = {}
    def body(J):
        stylobate(J, x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.1, n=2, hz=2)
        J.box(x0, y0, x1, y0 + 0.1, zb, zc, dk, dk); J.box(x0, y0, x0 + 0.1, y1 - 0.2, zb, zc, dk, dk)
        p = J.P(x1 - 0.06, y0 + 0.1, zb); mcolumn(J, p[0], p[1], zc - zb + 1, seed=2)
        ends = log_stack(J, x0 + 0.26, y1 - 0.14, zb - 1, rows=(3, 2, 1), step=0.36, dz=6, depth=9, seed=4, gore=0.3)
        arm_out(J, ends[1][0] + 1, ends[1][1] - 3, L=5); head(J, ends[1][0] - 3, ends[1][1] - 3)
        for k, tx in enumerate((x0 + 0.04, x1 - 0.05)):
            p = J.P(tx, y1, zb); mcolumn(J, p[0], p[1], zc - zb + 1, seed=k + 4, band=(TEAM[2], TEAM[1]) if k else None)
        J.box(x0 - 0.03, y0, x1 + 0.03, y1 + 0.04, zc, zc + 5, frieze(True, f), frieze(False, f), top=lambda x, y: INSIDE)
        tip.update(pediment_roof(J, x0, y0, x1, y1, zc + 5, zc + 18))
    OV(body)
    X, Y = tip['mid']
    OV(lambda J: big_mask(J, int(X) + 1, int(Y), f))
    gold_drips(I, [I.P(x0 + (x1 - x0) * t, y1 + 0.04, zc) for t in (0.2, 0.33, 0.5, 0.68, 0.8)], f, seed=6)
    X, Y = I.P(x1 + 0.03, 0.62, zc)
    OV(lambda J: hanging_body(J, int(X), int(Y), f, k=1, chain_len=1))
    OV(lambda J: framed_sign(J, 0.0, 1.75, 'axe', f, z=16))
    for i in range(-12, 13):
        for j in range(-1, 2):
            if hsh(i, j + 4) > 0.3: I.px(22 + i, oy + 30 + j, GORE[1] if hsh(i, j) > 0.5 else CUT[1])
    OV(lambda J: sawhorse_body(J, 24, oy + 30, f))
    OV(lambda J: limb_heap(J, 48, oy + 28))
    blood_pool(I, 25, oy + 30, w=5, seed=2); blood_pool(I, 48, oy + 28, w=5, seed=3)
    sx_, sy_ = I.P(1.1, 1.05)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- mineracao
ASH_MINE = {
    'collar': (lambda u, v, x, y: GOLD[2] if int(v) == 4 else GORE[2] if hsh(int(u / 2), 3) > 0.88 else MB[2] if int(u) % 9 == 0 else MB[4],
               lambda u, v, x, y: GOLD[1] if int(v) == 4 else GORE[2] if hsh(int(u / 2), 4) > 0.88 else MB[1] if int(u) % 9 == 0 else MB[2]),
    'rim': (MB[5], MB[3]), 'wall': (TILE[1], TILE[0]),
    'glow': [(96, 26, 60), ROSE[0], ROSE[1], ROSE[2]],
    'leg': (MB[5], MB[2], GOLD[2]), 'brace': MB[1], 'iron': GOLD[0],
    'plat': (lambda u, v, x, y: GOLD[2], lambda u, v, x, y: GOLD[1], MB[4]),
    'wheel': (GOLD[2], GOLD[1], TILE[3]), 'rope': (150, 90, 110),
    'bucket': (MB[4], MB[2]), 'ore': (GOLD[2], GOLD[3]), 'tie': TILE[1],
    'slag': (MB[1], MB[2], MB[4]),
}


def mineracao(f):
    """Mina: o poço com guindaste de mármore e ouro cavado no meio de um templo em ruína, luz rosada no fundo, carne
    viva brotando da boca do poço, colunas quebradas atrás, carrinho com ouro e cabeças, morto na escória."""
    I = Iso(2, 76)
    OV = lambda draw: HH.overlay(I, draw)
    M, oy = ASH_MINE, I.oy
    OV(lambda J: [mcolumn(J, 20, oy + 8, 20, broken=True, seed=3), mcolumn(J, 12, oy + 12, 11, broken=True, seed=6)])
    pts = HH.shaft_mine(I, f, M)
    tx, ty = pts['top']
    OV(lambda J: hanging_body(J, int(tx) - 8, int(ty) + 3, f, k=1, chain_len=3))
    X, Y = I.P(0.95, 1.22, 4)
    OV(lambda J: flesh_patch(J, X, Y, 5, 4, f, 'mouth', k=1, seed=2))
    def front(J):
        x, y = HH.rails_cart(J, f, M)
        head(J, int(x) - 2, int(y) - 4); J.px(x + 2, y - 5, GOLD[3]); J.px(x + 3, y - 4, GOLD[2]); J.px(x + 4, y - 4, GOLD[3])
        sx, sy = J.P(1.4, 1.72, 0)
        HH.slag_heap(J, sx, sy, M, seed=3)
        for k in range(7): J.px(sx - 6 + (k * 5) % 13, sy - 1 - (k * 3) % 5, GOLD[2 + k % 2])
        arm_out(J, int(sx) - 1, int(sy) - 4, L=3)
    OV(front)
    OV(lambda J: framed_sign(J, 2.0, 1.3, 'pick', f, z=14))
    px, py = pts['pit']
    for k in range(4):
        ph = ((f + k * 2) % FR) / FR
        I.px(px - 4 + k * 3 + math.sin(ph * 6 + k), py - 2 - ph * 20, ROSE[3] if ph < 0.5 else ROSE[1])
    OV(lambda J: silk_pennant(J, int(tx) + 1, int(ty) - 2, f, h=11, k=2))
    sx, sy = I.P(1.4, 1.72, 0)
    blood_pool(I, int(sx) - 2, int(sy) + 1, w=4, seed=2)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- moinho
def moinho(f):
    """Moinho: torre redonda de mármore com pilastras e telhado cônico baixo de telha roxa; velas de pele humana
    esticada em varas de ouro com uma máscara no cubo; embaixo, a mó de mármore esmagando um condenado."""
    I = Iso(2, 88)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy, R, H = 1.04, 0.92, 0.46, 40
    C = circ(R)
    def tower(J):
        for k in range(2):
            r = R + 0.2 - 0.09 * k
            cyl_wall(J, cx, cy, r, k * 2, k * 2 + 2, lambda u, v, s: (MB[5] if int(v) else MB[3]) if s > 0 else MB[3] if int(v) else MB[2])
            ell(J, cx, cy, r, k * 2 + 2, lambda ex, ey, d, x, y: MB[4])
        base, dark = marble_fn(True, 2), marble_fn(False, 2)
        def face(u, v, s):
            o = abs(u - C * 0.66)
            if o < 4.2 and v < 14 - (o / 4.2) ** 2 * 3:
                if o > 3.1 or v > 13 - (o / 4.2) ** 2 * 3: return GOLD[2]
                return ROSE[0] if v < 3 else TILE[3] if o > 1.8 else INSIDE
            if v > H - 10: return GOLD[2 if s > 0 else 1] if int(v) in (H - 5, H - 9) else (TEAM[2] if s > 0 else TEAM[1]) if int(u) % 5 < 2 else MB[4 if s > 0 else 2]
            q = int(u + 2) % 10
            if q < 3: return (MB[5], MB[4], MB[2])[q] if s > -0.2 else (MB[3], MB[2], MB[1])[q]    # pilastra
            if hsh(int(u), 14) > 0.93 and v > 12: return GORE[2]
            c = base(u, v) if s > 0.1 else MB[2] if s > -0.45 else MB[1]
            return tuple(int(w * 0.86) for w in c)
        cyl_wall(J, cx, cy, R, 4, H, face)
        ap = cone_roof(J, cx, cy, R + 0.15, 0.02, H, H + 17, curve=0.12)
        for j in range(3): J.px(ap[0], ap[1] - j, GOLD[2])
        J.px(ap[0] - 1, ap[1] - 3, GOLD[2]); J.px(ap[0] + 1, ap[1] - 3, GOLD[1]); J.px(ap[0], ap[1] - 4, ROSE[2] if f % 4 < 2 else ROSE[3])
    OV(tower)
    X, Y = cyl_point(I, cx, cy, R, C * 0.86, 24)
    OV(lambda J: flesh_patch(J, X - 2, Y, 3, 5, f, 'eye', k=2, seed=1))
    OV(lambda J: sack(J, 1.66, 0.42))
    OV(lambda J: mill_grind(J, 33, oy + 31, f))
    OV(lambda J: framed_sign(J, 2.02, 1.12, 'wheat', f, z=13))
    hx, hy = I.P(cx, cy + R + 0.1, 31)
    OV(lambda J: skin_sail(J, hx, hy, f))
    OV(lambda J: big_mask(J, int(hx), int(hy) + 5, f))
    blood_pool(I, 28, oy + 31, w=4, seed=3)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- arquearia
def arquearia(f):
    """Galeria de tiro: êxedra (meia-lua de colunas aberta para a frente) com viga de ouro quebrada numa ponta e
    cortinas do time; no meio um condenado pendurado cravado de flechas, na frente três alvos com rostos arrancados
    e dois arcos de ouro."""
    I = Iso(3, 72)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy, R, hc = 1.36, 1.3, 1.22, 27
    Cx, Cy = I.P(cx, cy, 3)
    Cx, Cy = int(round(Cx)), int(round(Cy))
    rx, ry = (R - 0.1) * 16 * SQ2, (R - 0.1) * 8 * SQ2
    at = lambda nx: (Cx + rx * nx, Cy - ry * math.sqrt(max(0, 1 - nx * nx)))
    def floor(J):
        cyl_wall(J, cx, cy, R, 0, 3, lambda u, v, s: MB[5 if int(v) == 2 else 3] if s > 0 else MB[3 if int(v) == 2 else 1])
        fl = floor_fn(3, blood=0.95)
        ell(J, cx, cy, R, 3, lambda ex, ey, d, x, y: GOLD[1] if d > 0.95 else fl(x, y))
    OV(floor)
    def back(J):
        for x in range(int(Cx - rx), int(Cx + rx * 0.62) + 1):                       # muro de trás, escuro
            X, Y = at((x - Cx) / rx)
            for j in range(hc): J.px(x, Y - j, (48, 34, 60) if j > hc - 8 or j % 7 == 0 else (92, 70, 106) if x < Cx else (76, 56, 90))
        for a, b, k in ((-0.62, -0.26, 0), (0.24, 0.6, 1)):                          # cortinas do time
            A, B = at(a), at(b)
            curtain(J, (A[0], A[1] - hc + 2), (B[0], B[1] - hc + 2), hc - 4, f, k=k)
    OV(back)
    def cols(J):
        for k, nx in enumerate((-0.24, 0.22, -0.64, 0.62, -0.97, 0.93)):
            br = nx > 0.8
            X, Y = at(nx)
            mcolumn(J, X, Y + 1, int(hc * 0.5) if br else hc + 1, broken=br, seed=k)
        for x in range(int(Cx - rx) - 3, int(Cx + rx * 0.66) + 1):                   # viga curva
            nx = max(-1, (x - Cx) / (rx + 3))
            Y = Cy - (ry + 1) * math.sqrt(1 - nx * nx) - hc
            for j in range(6):
                c = GOLD[2] if j == 5 else GOLD[1] if j == 0 else (TILE[3] if x % 6 < 2 else MB[4] if x < Cx + 8 else MB[3])
                if x > Cx + rx * 0.6 and hsh(x, j) > 0.5: continue
                J.px(x, int(Y) - j, c)
    OV(cols)
    X, Y = at(-0.02)
    def martyr(J):
        mx, yb = hanging_body(J, int(X), int(Y) - hc + 2, f, k=1, chain_len=6)
        for d, yy in ((1, yb - 5), (-1, yb - 7), (1, yb - 9)): stuck_arrow(J, mx + d, yy, d, L=4)
    OV(martyr)
    for t, k in ((-0.66, 0), (0.45, 1)):
        X, Y = at(t)
        gold_drips(I, [(X + i * 3, Y - hc + 1) for i in range(3)], f, seed=k + 3)
    X, Y = at(-0.93)
    OV(lambda J: silk_pennant(J, int(X), int(Y) - hc - 4, f, h=12, k=1))
    OV(lambda J: flesh_target(J, 34, oy + 35, f, k=0))
    OV(lambda J: flesh_target(J, 51, oy + 40, f, k=1))
    OV(lambda J: flesh_target(J, 68, oy + 34, f, k=2))
    def bows(J):                                                                     # arcos num pedestal
        for j in range(5):
            for i in range(-11, 10): J.px(84 + i, oy + 31 - j, GOLD[1] if j == 4 else MB[4] if i < -3 else MB[3] if i < 5 else MB[2])
        gold_bow(J, 76, oy + 16); gold_bow(J, 86, oy + 16)
    OV(bows)
    OV(lambda J: framed_sign(J, 0.28, 2.3, 'bow', f))
    for k, (x, y) in enumerate(((34, 36), (51, 41), (68, 35))): blood_pool(I, x, oy + y, w=4, seed=k)
    sx_, sy_ = I.P(1.5, 1.45)
    I.shadow(sx_, sy_, 45, 20, 0.4)
    return I


# ----------------------------------------------------------------------------- estabulo
def estabulo(f):
    """Estábulo: ala comprida de mármore com baias em arco de onde saem cabeças de feras pálidas e um corpo central
    mais alto com frontão; na frente, uma fera encilhada na cor do time come de um cocho cheio de gente."""
    I = Iso(3, 76)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    x0, y0, x1, y1, zb, zc = 0.2, 0.3, 2.8, 1.15, 2, 20
    stalls = (7, 39.5)
    base = marble_fn(True, 4)
    def wall(u, v, x, y):
        for uc in stalls:
            o = abs(u - uc)
            if o < 6 and v < 15 - (o / 6) ** 2 * 5:
                if o > 4.8 or v > 14 - (o / 6) ** 2 * 5: return GOLD[2]
                return GOLD[0] if int(v) == 4 else WOOD[2] if v < 4 else INSIDE
        return base(u, v, x, y)
    OV(lambda J: J.box(0.1, 0.15, 2.9, 2.75, 0, 2, lambda u, v, x, y: MB[4] if v > 1 else MB[2], lambda u, v, x, y: MB[3] if v > 1 else MB[1],
                       top=lambda x, y: CUT[1] if hsh(x // 2, y, 5) > 0.8 else GORE[1] if hsh(x // 3, y, 2) > 0.95 else MB[3] if hsh(x // 5, y // 2) > 0.3 else MB[2]))
    def body(J):
        J.box(x0, y0, x1, y1, zb, zc, wall, marble_fn(False, 4), top=lambda x, y: INSIDE)
        J.box(x0 - 0.03, y0 - 0.03, x1 + 0.03, y1 + 0.04, zc, zc + 3, lambda u, v, x, y: GOLD[2] if v > 2 else TEAM[2] if int(u) % 5 < 2 else MB[4],
              lambda u, v, x, y: GOLD[1] if v > 2 else TEAM[1] if int(u) % 5 < 2 else MB[2], top=lambda x, y: INSIDE)
        J.gable_roof_x(x0, y0, x1, y1, zc + 3, zc + 14, over=0.08, front_fn=tile_fn(True, ((41, 0.5, 5, 0.3),)), back_fn=tile_fn(False), gable_fn=lambda x, y: MB[3] if (x + y) % 8 else MB[2])
    OV(body)
    tip = {}
    def center(J):
        a0, a1, b1 = 1.0, 1.78, 1.34
        W = (a1 - a0) * 17.9
        def gate(u, v, x, y):
            o = abs(u - W / 2)
            if o < 5 and v < 20 - (o / 5) ** 2 * 5:
                if o > 3.9 or v > 19 - (o / 5) ** 2 * 5: return GOLD[2]
                return ROSE[0] if v < 4 else TILE[3] if o > 2.6 + (f % 8 in (2, 3)) * 0.6 else INSIDE
            return base(u, v, x, y)
        J.box(a0, 0.75, a1, b1, zb, 28, gate, marble_fn(False, 6), top=lambda x, y: INSIDE)
        J.box(a0 - 0.03, 0.75, a1 + 0.03, b1 + 0.03, 28, 31, lambda u, v, x, y: GOLD[2] if v > 2 else MB[4], lambda u, v, x, y: GOLD[1] if v > 2 else MB[2], top=lambda x, y: INSIDE)
        tip.update(pediment_roof(J, a0, 0.75, a1, b1, 31, 41, back_to=0.5))
    OV(center)
    X, Y = tip['mid']
    OV(lambda J: big_mask(J, int(X), int(Y) + 2, f, sad=True))
    X, Y = tip['tip']
    OV(lambda J: silk_pennant(J, int(X), int(Y), f, h=10, k=1))
    for k, uc in enumerate(stalls):
        X, Y = I.P(x0 + uc / 17.9, y1, zb + 5)
        OV(lambda J: stall_head(J, int(X), int(Y) + 1, f, k=k))
    X, Y = I.P(2.83, 0.75, zc)
    OV(lambda J: hanging_body(J, int(X), int(Y), f, k=2, chain_len=1))
    gold_drips(I, [I.P(t, 1.19, zc) for t in (0.3, 0.5, 0.85, 2.0, 2.3, 2.62)], f, seed=5)
    X, Y = I.P(1.79, 1.04, 17)
    OV(lambda J: flesh_patch(J, X, Y, 4, 5, f, 'mouth', k=2, seed=4))
    def trough(J):                                                                   # cocho de mármore cheio de gente
        x, y = 30, oy + 37
        for j in range(6):
            for i in range(-11, 12): J.px(x + i, y - j, GOLD[1] if j == 5 else GORE[2] if hsh(i, 3) > 0.8 and j > 1 else MB[4] if i < 4 else MB[2])
        for i in range(-9, 10): J.px(x + i, y - 6, GORE[2] if i % 3 else GORE[1])
        arm_out(J, x - 5, y - 6, L=4); head(J, x + 5, y - 6); arm_out(J, x, y - 6, L=3)
    OV(lambda J: pale_beast(J, 54, oy + 41, f))
    OV(trough)
    def rail(J):                                                                     # cerca de ouro e ossos
        for k in range(4):
            x, y = 70 + k * 7, oy + 36 - k * 3
            for j in range(10): J.px(x, y - j, GOLD[2] if j % 4 else GOLD[1]); J.px(x + 1, y - j, GOLD[0])
            J.px(x, y - 10, BONE[3]); J.px(x + 1, y - 10, BONE[2]); J.px(x, y - 11, BONE[3])
        for z in (4, 8): J.line((70, oy + 36 - z), (91, oy + 27 - z), BONE[3])
    OV(rail)
    OV(lambda J: framed_sign(J, 0.28, 2.35, 'paw', f))
    blood_pool(I, 30, oy + 38, w=6, seed=2)
    sx_, sy_ = I.P(1.5, 1.4)
    I.shadow(sx_, sy_, 47, 21, 0.4)
    return I


# ----------------------------------------------------------------------------- torre
def torre(f):
    """Torre: uma coluna comemorativa gigante de mármore com friso de ouro em espiral e seda do time enrolada; no
    capitel dourado, corpos acorrentados e, em cima, três corpos em pose segurando a bacia de fogo rosado."""
    I = Iso(1, 112)
    OV = lambda draw: HH.overlay(I, draw)
    cx, cy, R = 0.5, 0.5, 0.27
    z0, z1 = 15, 66
    def shaft(J):
        bl, bd = marble_fn(True, 1), marble_fn(False, 1)
        J.box(0.06, 0.06, 0.94, 0.94, 0, 2, lambda u, v, x, y: MB[4], lambda u, v, x, y: MB[2], top=lambda x, y: MB[5])
        J.box(0.14, 0.14, 0.86, 0.86, 2, 13, lambda u, v, x, y: GORE[2] if hsh(int(u), 5) > 0.88 else bl(u, v), bd, top=lambda x, y: MB[5])
        J.box(0.1, 0.1, 0.9, 0.9, 12, 14, lambda u, v, x, y: GOLD[2], lambda u, v, x, y: GOLD[1], top=lambda x, y: MB[4])
        cyl_wall(J, cx, cy, R + 0.07, 14, 17, lambda u, v, s: GOLD[2] if s > 0 else GOLD[1])
        def face(u, v, s):
            b = 5 if s > 0.5 else 4 if s > 0 else 3 if s > -0.5 else 2
            q = (v - u * 0.45) % 17
            if q < 1 or 5 <= q < 6: return GOLD[2] if s > -0.1 else GOLD[1]
            if q < 5:                                                                # friso de corpinhos
                a = (int(u) + int(v / 17) * 2) % 4
                return (CORPSE[4] if q > 3 else CORPSE[3]) if a in (1, 2) and q > 1.4 - (a == 1) else TILE[1]
            if 10 <= q < 13: return TEAM[2] if s > 0 else TEAM[1] if s > -0.6 else TEAM[0]
            return MB[b - 1] if int(u) % 3 == 0 else MB[b]
        cyl_wall(J, cx, cy, R, z0, z1, face)
        for k in range(5):                                                           # capitel que se abre
            cyl_wall(J, cx, cy, R + 0.03 * k, z1 + k, z1 + k + 1.4, lambda u, v, s: GOLD[2] if int(u) % 4 < 2 and s > -0.3 else GOLD[1] if s > -0.5 else GOLD[0])
        J.box(0.08, 0.08, 0.92, 0.92, z1 + 5, z1 + 9, lambda u, v, x, y: GOLD[2] if v > 3 or v < 1 else MB[4], lambda u, v, x, y: GOLD[1] if v > 3 or v < 1 else MB[2],
              top=lambda x, y: MB[4] if hsh(x, y) > 0.2 else GORE[2])
    OV(shaft)
    X, Y = I.P(0.5, 0.5, z1 + 9)
    X, Y = int(X), int(Y)
    def group(J):                                                                    # três corpos segurando a bacia
        pal = {'a': CORPSE[3], 'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'T': CORPSE[4], 'B': GORE[3], 'G': GORE[2], 'L': CORPSE[3]}
        for d in (-1, 1): stamp(J, X + d * 5, Y + 2, ["a...", "a.h.", "ahFF", ".aFd", ".TTT", ".TBT", ".TT.", ".LL.", ".L.L"], pal, d < 0)
        stamp(J, X, Y + 4, ["a.hh.a", "a.FF.a", ".aFda.", ".TTTT.", ".TBGT.", "..TT..", "..LL..", ".LL.L."], pal)
        for j in range(4):
            for i in range(-8, 9):
                if abs(i) <= 8 - j * 2: J.px(X + i, Y - 8 + j, GOLD[3] if j == 0 and i < 2 else GOLD[2] if i < 1 else GOLD[1])
        rose_flames(J, X, Y - 9, f, w=6, h=13)
    OV(group)
    A, B = I.P(0.08, 0.92, z1 + 5), I.P(0.92, 0.08, z1 + 5)
    OV(lambda J: hanging_body(J, int(A[0]) + 3, int(A[1]) + 2, f, k=0, chain_len=3))
    OV(lambda J: hanging_head(J, int(B[0]) - 3, int(B[1]) + 2, f, k=1, chain_len=3))
    X2, Y2 = I.P(0.5, 0.9, 2)
    blood_pool(I, int(X2) - 4, int(Y2) + 3, w=3, seed=2)
    Xs, Ys = I.P(0.5, 0.5, 0)
    I.shadow(Xs + 2, Ys + 1, 15, 7, 0.4)
    return I


# ----------------------------------------------------------------------------- templo
def colossal_face(I, x, y, f):
    """Estátua colossal das Mil Faces dentro do templo: rosto de porcelana com relevo, coroa de ouro, um lado
    quebrado mostrando músculo, olho sem pálpebra e dentes; da boca jorra sangue. (x, y) = queixo."""
    H, W = 27, 10
    prof = lambda t: 0.5 + 0.5 * math.sin(min(1, t / 0.5) * math.pi / 2) if t < 0.5 else 1 - 0.18 * ((t - 0.5) / 0.5) ** 2
    crack = lambda j: 2.6 + 1.5 * math.sin(j * 1.1) + max(0, 13 - j) * 0.9
    for k, i in enumerate((-9, -6, -3, 0, 3, 6, 9)):                               # coroa, atrás da testa
        L = 6 + 3 * (k % 2) + 2 * (k == 3)
        for j in range(L):
            for q in (-1, 0, 1):
                if abs(q) <= (L - j) * 0.32: I.px(x + i + q, y - H + 1 - j, GOLD[3] if q < 0 else GOLD[2] if q == 0 else GOLD[1])
    for j in range(H):
        t = j / (H - 1)
        w = W * prof(t)
        for i in range(-W - 1, W + 2):
            if abs(i) > w: continue
            lum = 3.9 - (1.2 if t > 0.86 else 0) - (0.5 if abs(i) > w - 2 else 0) - (i + W * 0.35) / W * 1.9 - (0.9 if t < 0.12 else 0) + (0.5 if 0.36 < t < 0.5 and -8 < i < -3 else 0)
            c = MB[max(1, min(5, int(round(lum))))]
            if i > crack(j) and j > 4:                                               # lado quebrado
                c = MB[1] if i < crack(j) + 1 else MEAT[0] if (i * 2 + j) % 5 == 0 else MEAT[3] if i < w - 4 else MEAT[2] if i < w - 1 else MEAT[1]
            I.px(x + i, y - j, c)
    for i in range(-9, 10): I.px(x + i, y - H + 2, GOLD[2] if i < 3 else GOLD[1]); I.px(x + i, y - H + 3, GOLD[1] if i < 3 else GOLD[0])
    lk = [0, 0, 1, 1, 0, 0, -1, -1][f % FR]
    for i in range(-8, -1):                                                          # olho de porcelana
        a = (i + 5) / 3.4
        h = int(round(2.2 * math.sqrt(max(0, 1 - a * a))))
        for j in range(-h + 1, h): I.px(x + i, y - 15 - j, INSIDE)
        I.px(x + i, y - 18 - (1 if -7 < i < -3 else 0), GOLD[1])
    for (a, b, c) in ((0, 0, ROSE[3]), (1, 0, ROSE[2]), (0, 1, ROSE[2]), (1, 1, ROSE[1])): I.px(x - 5 + lk + a, y - 15 - b, c)
    for j in range(-2, 3):                                                           # olho sem pálpebra
        for i in range(-2, 3):
            if i * i + j * j <= 5: I.px(x + 7 + i, y - 15 + j, (244, 236, 226) if i + j < 2 else (206, 186, 186))
    for (a, b) in ((0, 0), (0, 1), (1, 0), (1, 1)): I.px(x + 6 + a + (lk > 0), y - 15 + b, GORE[1] if a + b else HOLE)
    for j in range(7): I.px(x - 1, y - 10 - j, MB[5]); I.px(x, y - 10 - j, MB[2])     # nariz
    I.px(x - 2, y - 10, MB[3]); I.px(x + 1, y - 10, MB[1]); I.px(x - 1, y - 9, MB[1]); I.px(x, y - 9, MB[1])
    for j in range(7):                                                               # boca aberta
        w = 4.4 * math.sqrt(max(0, 1 - ((j - 3.2) / 4.0) ** 2))
        for i in range(-5, 6):
            if abs(i) <= w: I.px(x + i, y - 1 - j, INSIDE if j > 3 else GORE[1])
    for i in (-3, -1, 1, 3): I.px(x + i, y - 7, BONE[3])
    for j in range(6): I.px(x + 5 + j // 3, y - 5 - j // 2, BONE[3] if j % 2 == 0 else MEAT[0])   # dentes na bochecha aberta
    for j in range(8): I.px(x - 5, y - 13 + j, GORE[3] if (j + f) % 4 else GORE[2])
    for j in range(5): I.px(x - 7, y - 13 + j, GORE[2])


def writhing_flesh(I, lobes, f, seed=0):
    """Massa de carne em lóbulos que pulsam; lobes = [(x, y, r)] em tela."""
    L = [(x, y, r + (0.5 if (f + k * 3) % 8 in (2, 3, 4) else 0)) for k, (x, y, r) in enumerate(lobes)]
    x0, x1 = int(min(x - r for x, y, r in L)) - 1, int(max(x + r for x, y, r in L)) + 2
    y0, y1 = int(min(y - r for x, y, r in L)) - 1, int(max(y + r for x, y, r in L)) + 2
    for y in range(y0, y1):
        for x in range(x0, x1):
            best = None
            for k, (cx, cy, r) in enumerate(L):
                d = math.hypot(x - cx, (y - cy) * 1.05) / r
                if d <= 1 and (best is None or d < best[0]): best = (d, (x - cx + (y - cy) * 1.2) / r, k)
            if not best: continue
            d, l, k = best
            c = MEAT[4] if l < -1.0 else MEAT[3] if l < -0.2 else MEAT[2] if l < 0.7 else MEAT[1]
            if d > 0.86: c = MEAT[1] if l < 0.4 else MEAT[0]
            if abs(math.sin(x * 0.8 + seed + k) + math.sin(y * 0.6 - k)) < 0.14: c = GUTS[0]
            I.px(x, y, c)


def flesh_arm(I, x, y, dx, h, f, k=0):
    """Braço humano brotando da carne e se esticando; dx = para onde pende."""
    sw = [0, 0, 1, 1, 1, 0, 0, 0][(f + k * 3) % FR] * (1 if dx >= 0 else -1)
    X = x
    for j in range(h):
        t = j / max(h - 1, 1)
        X = x + int(round(dx * t * t + sw * t))
        I.px(X, y - j, CORPSE[4] if j > 1 else GORE[3]); I.px(X + 1, y - j, CORPSE[2] if j > 1 else GORE[2])
    for (a, b) in ((-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (1, 1), (-2, 2), (0, 2), (2, 2), (3, 1)): I.px(X + a, y - h - b, CORPSE[4] if a < 2 else CORPSE[3])


def templo(f):
    """Templo do Êxtase: templo redondo de colunas rachado ao meio. Da fenda do telhado brota carne viva com olhos,
    bocas e braços; lá dentro, entre as colunas, o rosto colossal de porcelana jorra sangue pela boca, e o sangue
    desce pela escadaria larga cheia de corpos. Seda do time nas colunas, enforcados e estátuas de gente dos lados."""
    I = Iso(2, 108)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy, R = 1.0, 0.9, 0.92
    zf, hc = 9, 33
    zr = zf + hc
    Cx, Cy = I.P(cx, cy, zf)
    Cx, Cy = int(round(Cx)), int(round(Cy))
    rx, ry = (R - 0.08) * 16 * SQ2, (R - 0.08) * 8 * SQ2
    at = lambda nx, fr=1: (Cx + rx * nx, Cy + fr * ry * math.sqrt(max(0, 1 - nx * nx)))
    def base(J):
        for k in range(3):
            r = R + 0.1 - 0.05 * k
            cyl_wall(J, cx, cy, r, k * 3, k * 3 + 3, lambda u, v, s: GORE[2] if hsh(int(u / 2), 31) > 0.9 else MB[5 if s > 0 else 4] if int(v) == 2 else MB[3] if s > 0.2 else MB[2] if s > -0.5 else MB[1])
            ell(J, cx, cy, r, k * 3 + 3, lambda ex, ey, d, x, y: MB[4])
        fl = floor_fn(2, blood=0.88)
        ell(J, cx, cy, R, zf, lambda ex, ey, d, x, y: GOLD[1] if d > 0.94 else fl(x, y))
        for x in range(int(Cx - rx), int(Cx + rx) + 1):                              # parede de dentro, na sombra
            X, Y = at((x - Cx) / rx, -1)
            for j in range(hc + 4):
                glow = math.hypot(x - Cx, (j - 10) * 0.8)
                J.px(x, int(Y) - j, (150, 60, 96) if glow < 13 and (x + j) % 2 else (104, 44, 84) if glow < 17 else (48, 34, 60) if j % 7 == 0 else (66, 46, 80))
    OV(base)
    OV(lambda J: colossal_face(J, Cx, Cy + 4, f))
    for k, nx in enumerate((-0.99, 0.99, -0.73, 0.73)):                              # colunas em pares, abrindo o meio
        X, Y = at(nx)
        OV(lambda J: mcolumn(J, X, Y + 1, hc + 1, seed=k + 3, band=(TEAM[2], TEAM[1]) if k > 1 else None))
    # telhado: cone baixo e anel de viga, desenhados inteiros e depois partidos em duas metades
    zc = zr + 6
    Rr = R + 0.08
    ax, ay = I.P(cx, cy, zc + 18)
    ax, ay = int(round(ax)), int(round(ay))
    OV(lambda J: ell(J, cx, cy, R, zr + 2, lambda ex, ey, d, x, y: INSIDE))
    def mass(J):
        writhing_flesh(J, [(ax, ay + 12, 8), (ax - 3, ay + 4, 5), (ax + 4, ay + 5, 5.4), (ax, ay - 1, 4.6), (ax - 1, ay + 21, 6), (ax + 2, ay + 27, 4.4)], f, seed=2)
    OV(mass)
    L = Iso(2, oy)
    cyl_wall(L, cx, cy, R, zr, zr + 6, lambda u, v, s: (GOLD[2] if s > -0.1 else GOLD[1]) if int(v) in (0, 5) else GORE[2] if hsh(int(u), 17) > 0.9
             else (TEAM[2] if s > 0 else TEAM[1]) if int(u) % 6 < 2 else MB[4] if s > 0 else MB[3] if s > -0.5 else MB[2])
    steps = 80
    for st in range(steps + 1):
        h = st / steps
        rr = Rr * (1 - h)
        X0, Y0 = L.P(cx, cy, zc + 18 * h ** 0.9)
        rx_, ry_ = max(rr * 16 * SQ2, 0.6), rr * 8 * SQ2
        for x in range(int(X0 - rx_) - 1, int(X0 + rx_) + 2):
            nx = (x + 0.5 - X0) / rx_
            if abs(nx) > 1: continue
            u = math.asin(nx) * 14
            b = 4 if nx < -0.5 else 3 if nx < 0.15 else 2 if nx < 0.65 else 1
            row = int(h * 7)
            c = (GOLD[2] if nx < 0.3 else GOLD[1]) if h < 0.06 else TILE[max(b - 2, 0)] if (h * 7) % 1 < 0.22 else TILE[max(b - 1, 0)] if int(u + (row % 2) * 2) % 4 == 0 else TILE[min(b, 3)]
            if abs((u + 5) % 10 - 5) < 0.5 and h > 0.06: c = GOLD[1] if nx < 0.3 else GOLD[0]
            L.px(x, int(Y0 + ry_ * math.sqrt(1 - nx * nx)), c)
    yb = int(Cy + ry) - hc                                                           # beira de baixo da viga, na frente
    def fissure(y):
        t = max(0, min(1, (y - ay) / max(yb - ay, 1)))
        return Cx + 0.5 + 1.5 * math.sin(y * 0.9) + 0.9 * math.sin(y * 0.37), 6.2 - 3.2 * t
    def half(side):
        def draw(J):
            for y in range(L.H):
                m, w = fissure(y)
                for x in range(L.W):
                    if L.img[y, x, 3] != 255: continue
                    d = (x - m) * side
                    if d < w: continue
                    c = tuple(int(q) for q in L.img[y, x, :3])
                    if d < w + 1.2: c = MB[5] if side < 0 else MB[2]                 # beira quebrada
                    J.px(x + side, y + (2 if side > 0 else 0), c)
        return draw
    OV(half(-1)); OV(half(1))
    def sinews(J):                                                                   # tendões esticados entre as metades
        for k, dy in enumerate((6, 12, 19, 25)):
            m, w = fissure(ay + dy)
            n = int(2 * w) + 5
            for i in range(n):
                q = i / (n - 1)
                yy = ay + dy + int(round(2.4 * 4 * q * (1 - q))) + (1 if (f + k) % 8 in (2, 3) else 0)
                J.px(m - w - 2 + i, yy + int(q * 2), MEAT[3] if k % 2 else GUTS[3]); J.px(m - w - 2 + i, yy + 1 + int(q * 2), MEAT[1] if k % 2 else GUTS[1])
    sinews(I)
    OV(lambda J: [flesh_arm(J, ax - 4, ay, -7, 8, f, 0), flesh_arm(J, ax + 5, ay + 1, 8, 8, f, 1), flesh_arm(J, ax - 1, ay - 4, -1, 10, f, 2), flesh_arm(J, ax + 3, ay - 3, 4, 7, f, 3)])
    eye(I, ax, ay + 9, f, k=1, big=True, iris=[(150, 60, 140), (214, 120, 190)])
    eye(I, ax - 2, ay + 1, f, k=4, big=False, iris=[(150, 60, 140), (214, 120, 190)])
    eye(I, ax + 3, ay + 4, f, k=6, big=False, iris=[(150, 60, 140), (214, 120, 190)])
    for i in range(-2, 3):                                                           # boca da massa
        op = f % 8 in (2, 3, 4, 5)
        I.px(ax + i, ay + 17, BONE[3] if i % 2 == 0 else GORE[0]); I.px(ax + i, ay + 18, GORE[0])
        if op: I.px(ax + i, ay + 19, GORE[0])
        I.px(ax + i, ay + 19 + op, BONE[3] if i % 2 else GORE[0])
    for k, nx in enumerate((-0.87, 0.87)):
        X, Y = at(nx)
        OV(lambda J: hanging_body(J, int(X), int(Y) - hc + 3 + k * 2, f, k=k + 1, chain_len=2))
    # escadaria larga voltada para quem olha, com o rio de sangue
    top = int(Cy + ry) + 1
    def stairs(J):
        n = 5
        for s in range(n):
            w = 13 + s * 2
            for j in range(3):
                for i in range(-w, w + 1):
                    c = MB[5] if j == 0 else MB[3] if j == 1 else MB[1]
                    if i > w * 0.55: c = MB[max(1, MB.index(c) - 1)]
                    if hsh(i // 2, s, 5) > 0.93: c = GORE[2]
                    J.px(Cx + i, top + s * 3 + j, c)
    OV(stairs)
    fy = Cy + 2
    for y in range(fy, top + 15):                                                    # o rio: sai da boca, alarga nos degraus
        w = 2 + max(0, y - top) * 0.28 + 0.7 * math.sin(y * 0.8)
        for i in range(-6, 8):
            if abs(i) > w: continue
            q = (y - f + int(hsh(i, 23) * 8)) % 8
            I.px(Cx + i, y, GORE[3] if q < 3 and abs(i) < w - 0.8 else GORE[2] if abs(i) < w - 0.8 else GORE[1])
    fallen = ["LLf.........", ".LLLL.......", "...LLTT.a...", "....TGTTa...", "....TTGTTa..", "...aaTTTFh..", "..a...aFdFh.", ".a......FFhh"]
    OV(lambda J: stamp(J, Cx - 11, top + 13, fallen, {'L': CORPSE[3], 'f': CORPSE[2], 'T': CORPSE[4], 'G': GORE[3], 'a': CORPSE[3], 'F': CORPSE[4], 'd': HOLE, 'h': HAIR}))
    OV(lambda J: head(J, Cx + 9, top + 5)); OV(lambda J: head(J, Cx + 14, top + 13)); OV(lambda J: arm_out(J, Cx + 6, top + 10, L=4))
    OV(lambda J: flesh_statue(J, 6, oy + 24, k=0))
    OV(lambda J: flesh_statue(J, 57, oy + 24, k=1))
    for k, (dx, dy) in enumerate(((-20, 9), (20, 9))): OV(lambda J: candle(J, Cx + dx, top + dy, f, k=k, h=5))
    blood_pool(I, Cx, oy + 31, w=8, seed=3)
    sx_, sy_ = I.P(1.02, 1.0)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- ferraria
def ferraria(f):
    """Ferraria: abóbada comprida de mármore (antigas termas) com a boca em arco cheia de fogo e ouro derretido,
    chaminé quadrada rachada; na frente, bigorna em tambor de coluna, um condenado sendo banhado em ouro e a
    estátua de ouro em que o anterior virou."""
    I = Iso(2, 92)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    hh = 62
    def chimney(J):
        bl, bd = marble_fn(True, 6), marble_fn(False, 6)
        band = lambda g, fn: lambda u, v, x, y: g if int(v) % 18 in (0, 1) or v > hh - 3 else fn(u, v, x, y)
        J.box(1.14, 0.12, 1.56, 0.54, 0, hh, band(GOLD[2], bl), band(GOLD[1], bd), top=lambda x, y: ROSE[1] if hsh(x, y, f) > 0.4 else ROSE[2])
    OV(chimney)
    cht = I.P(1.35, 0.33, hh)
    xc, Rv, y0, y1, zw, zh = 0.98, 0.64, 0.3, 1.24, 10, 24
    def vault(J):
        stylobate(J, xc - Rv - 0.06, y0 - 0.05, xc + Rv + 0.06, y1 + 0.1, n=1, hz=2)
        J.box(xc - Rv, y0, xc + Rv, y1, 2, zw, marble_fn(True, 1), marble_fn(False, 1))
        n = 60
        for s in range(n + 1):                                                       # casca da abóbada, de trás para a frente
            y = y0 + (y1 - y0) * s / n
            al = (y - y0) * 17.9
            for q in range(150):
                dk = q / 149
                th = math.pi * (1 - dk)
                X, Y = J.P(xc + Rv * math.cos(th), y, zw + zh * math.sin(th))
                b = 4 if dk < 0.45 else 3 if dk < 0.65 else 2 if dk < 0.85 else 1
                k = int(dk * 34)
                if int(al) % 9 < 1 or s > n - 5: c = GOLD[2] if dk < 0.6 else GOLD[1]
                elif k % 4 == 0 or int(al + (k // 4 % 2) * 2) % 4 == 0: c = TILE[max(b - 2, 0)]
                else: c = TILE[min(b - 1, 3)]
                J.px(X, Y, c)
        bl = marble_fn(True, 3)                                                      # parede da frente com o arco
        A, B = J.P(xc - Rv, y1, 2), J.P(xc + Rv, y1, 2)
        for x in range(int(A[0]), int(B[0]) + 1):
            t = (x + 0.5 - A[0]) / (B[0] - A[0]); e = 2 * t - 1
            yb = int(A[1] + (B[1] - A[1]) * t)
            H = zw - 2 + zh * math.sqrt(max(0, 1 - e * e))
            Hi = 4 + (zh - 1) * math.sqrt(max(0, 1 - (e / 0.72) ** 2)) if abs(e) < 0.72 else 0
            for v in range(int(H) + 1):
                if v > H - 2: c = GOLD[2]
                elif v > H - 4.5: c = TEAM[2] if int(x) % 5 < 3 else MB[4]
                elif v < Hi - 2:
                    d = math.hypot(e * 14, v - 4)
                    c = ROSE[3] if d < 4 + (f % 3) * 0.5 else ROSE[2] if d < 7 else ROSE[1] if d < 10 + hsh(x, f) * 2 else ROSE[0] if d < 14 else INSIDE
                elif v < Hi: c = GOLD[1]
                else: c = bl(t * 22, v)
                J.px(x, yb - v, c)
    OV(vault)
    X, Y = I.P(xc, y1 + 0.02, 3)
    X, Y = int(X), int(Y)
    def crucible(J):                                                                 # forno de ouro derretido com caveira
        for j in range(7):
            for i in range(-7, 8):
                if abs(i) <= 7 - (j == 0): J.px(X + i, Y - j, (GOLD[3] if (i + f) % 4 == 0 else GOLD[2]) if j == 6 else (92, 78, 104) if i < 0 else (62, 50, 76))
        for d in (-4, 3):
            for j in range(3 + (f + d) % 3): J.px(X + d, Y - 5 + j, GOLD[2])
        stamp(J, X, Y - 1, [".SSS.", "SdSdS", ".SSS.", ".s.s."], {'S': BONE[3], 's': BONE[2], 'd': HOLE})
        stamp(J, X + 3, Y - 7, ["a.a", "aaa", ".a.", ".a."], {'a': CORPSE[4]})
    OV(crucible)
    X3, Y3 = I.P(xc + Rv + 0.01, 0.75, 13)
    OV(lambda J: flesh_patch(J, X3, Y3, 3, 4, f, 'eye', k=1, seed=2))
    OV(lambda J: gold_anvil(J, 31, oy + 31, f))
    OV(lambda J: gilding(J, 11, oy + 27, f))
    OV(lambda J: gold_statue(J, 44, oy + 29))
    OV(lambda J: framed_sign(J, 2.12, 1.08, 'anvil', f, z=14))
    old = V2.SMOKE; V2.SMOKE = [(196, 150, 176), (146, 104, 136)]
    smoke(I, cht[0], cht[1] - 3, f, n=3, rise=20, drift=5, size=2.4)
    V2.SMOKE = old
    blood_pool(I, 31, oy + 31, w=4, seed=2)
    sx_, sy_ = I.P(1.05, 1.0)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- biblioteca
def biblioteca(f):
    """Biblioteca: palácio de dois andares cuja fachada desabou e mostra as estantes cheias de livros; colunas em
    duas ordens, sacada de ouro, frontão partido com um grande livro aberto de páginas de pele; na frente um escriba
    esfolado escreve com sangue nas costas de um condenado."""
    I = Iso(2, 100)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    x0, y0, x1, y1 = 0.14, 0.4, 1.82, 1.22
    zb, z1, z2 = 4, 28, 50
    L = (x1 - x0) * 17.9
    cols = (x0 + 0.06, (x0 + x1) / 2 - 0.36, (x0 + x1) / 2 + 0.36, x1 - 0.06)
    def body(J):
        stylobate(J, x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.16, n=2, hz=2)
        def front(u, v, x, y):
            if v > z2 - zb - 3: return (48, 34, 60)
            if z1 - zb - 4 <= v < z1 - zb: return GOLD[1] if int(v) % 4 == 3 else MB[3]
            low = v < z1 - zb - 4
            o = abs(u - L / 2)
            if v < 15 and o < 4.4 - max(0, v - 10) * 0.6:
                return GOLD[2] if o > 3.3 - max(0, v - 10) * 0.6 else ROSE[0] if v < 4 else INSIDE
            return book_shelf(u, v if low else v - (z1 - zb), per=7 if low else 6)
        J.box(x0, y0, x1, y1, zb, z2, front, marble_fn(False, 5), top=lambda x, y: INSIDE)
        for tx in cols: p = J.P(tx, y1 + 0.08, zb); slim_column(J, p[0], p[1], z1 - zb + 1)          # ordem de baixo
        J.box(x1, y0, x1 + 0.03, y1, z1, z1 + 4, frieze(True, f), frieze(False, f))
        J.box(x0 - 0.03, y1 - 0.02, x1 + 0.03, y1 + 0.14, z1, z1 + 4, frieze(True, f), frieze(False, f), top=lambda x, y: MB[5])
        for k, tx in enumerate(cols):
            p = J.P(tx, y1 + 0.08, z1 + 4); slim_column(J, p[0], p[1], z2 - z1 - 3 if k < 3 else 9, broken=k == 3, seed=4)
        A, B = J.P(x0, y1 + 0.12, z1 + 4), J.P(x1 - 0.06, y1 + 0.12, z1 + 4)         # sacada
        n = int(B[0] - A[0])
        for i in range(n + 1):
            y = int(A[1] + (B[1] - A[1]) * i / n)
            J.px(A[0] + i, y - 4, GOLD[2])
            if i % 3 == 0:
                for j in range(4): J.px(A[0] + i, y - j, GOLD[1])
        J.box(x0 - 0.03, y0, x1 + 0.03, y1 + 0.14, z2, z2 + 4, frieze(True, f), frieze(False, f), top=lambda x, y: TILE[2] if (x + y) % 4 else TILE[1])
        P = lambda t: J.P(x0 + (x1 - x0) * t, y1 + 0.1, z2 + 4)                       # frontão partido
        for (a, b, sgn) in ((0.0, 0.27, 1), (1.0, 0.73, -1)):
            for q in range(27):
                X, Y = P(a + (b - a) * q / 26); h = 11 * q / 26
                for j in range(int(h) + 1): J.px(X, Y - j, GOLD[2 if sgn > 0 else 1] if j > h - 2 else TILE[2] if j % 3 else TILE[1])
    OV(body)
    X, Y = I.P((x0 + x1) / 2, y1 + 0.1, z2 + 4)
    X, Y = int(X), int(Y)
    OV(lambda J: big_open_book(J, X, Y - 2))
    X2, Y2 = I.P(x1 + 0.02, y0 + 0.4, 12)
    bloody_skin(I, X2, Y2)
    X3, Y3 = I.P(x1 + 0.02, y0 + 0.42, 40)
    OV(lambda J: flesh_patch(J, X3, Y3, 4, 4, f, 'eye', k=2, seed=3))
    gold_drips(I, [I.P(x0 + (x1 - x0) * t, y1 + 0.14, z2) for t in (0.12, 0.3, 0.62, 0.8)], f, seed=8)
    X4, Y4 = I.P(x1 + 0.03, y0 + 0.36, z2 + 3)
    OV(lambda J: silk_pennant(J, int(X4) - 2, int(Y4), f, h=13, k=1))
    OV(lambda J: living_desk(J, 24, oy + 30, f))
    OV(lambda J: book_pile(J, 44, oy + 30, n=4, seed=1))
    OV(lambda J: book_pile(J, 7, oy + 22, n=3, seed=5))
    OV(lambda J: framed_sign(J, 2.12, 1.1, 'book', f, z=14))
    for k in range(5):                                                               # páginas soltas voando
        ph = ((f + k * 1.6) % FR) / FR
        x = X - 18 + k * 9 + math.sin(ph * 6 + k) * 3; y = Y - 6 - ph * 18
        I.px(x, y, (250, 226, 200)); I.px(x + 1, y + (f + k) % 2, SKIN[3])
    blood_pool(I, 29, oy + 30, w=6, seed=1)
    sx_, sy_ = I.P(1.02, 1.0)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- altar
def altar(f):
    """Altar do Êxtase: grande altar de escadaria com alas laterais; em cima a laje com o sacrificado e o sangue
    descendo os degraus; no fundo um órgão de tubos de ouro feito de gente, com rostos que gritam as notas."""
    I = Iso(2, 96)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    zt = 14
    bl = marble_fn(True, 2)
    rel = lambda lit: lambda u, v, x, y: (GOLD[2] if lit else GOLD[1]) if v > zt - 4 or int(v) == 1 else \
        (CORPSE[4 if lit else 3] if hsh(int(u / 2), int(v / 3), 4) > 0.35 else TILE[1]) if 2 < v < zt - 5 and int(u) % 5 in (1, 2, 3) else (MB[4] if lit else MB[2])
    def podium(J):
        J.box(0.06, 0.06, 1.94, 1.94, 0, 2, lambda u, v, x, y: MB[4], lambda u, v, x, y: MB[2], top=floor_fn(6))
        J.box(0.16, 0.16, 1.84, 1.12, 2, zt, bl, rel(False), top=floor_fn(1, blood=0.9))
        for k in range(5):                                                           # escadaria com sangue
            ya, z = 1.12 + 0.1 * k, zt - (k + 1) * 2
            J.box(0.5, ya, 1.5, ya + 0.1, 2, z, lambda u, v, x, y: GORE[3 if (int(v) + f) % 6 == 0 else 2] if 6 < u < 11.5 + hsh(int(v / 2), k) else MB[4], lambda u, v, x, y: MB[2],
                  top=lambda x, y, z=z: GORE[2] if abs(((x - J.ox) / 16 + (y - J.oy + z) / 8) / 2 - 1.0) < 0.17 else MB[5])
        for xa, xb in ((0.16, 0.5), (1.5, 1.84)):
            J.box(xa, 1.12, xb, 1.74, 2, zt, rel(True), rel(False), top=lambda x, y: MB[5] if (x + y) % 7 else MB[3])
    OV(podium)
    def organ(J):                                                                    # órgão
        hs = (20, 26, 33, 27, 22, 27, 33, 26, 20)
        J.box(0.3, 0.22, 1.7, 0.5, zt, zt + 9, lambda u, v, x, y: GOLD[2] if v > 8 else TILE[3] if int(u) % 6 else GOLD[1], lambda u, v, x, y: GOLD[1] if v > 8 else TILE[1],
              top=lambda x, y: TILE[2])
        for k, h in enumerate(hs):
            p = J.P(0.36 + 1.28 * k / (len(hs) - 1), 0.42, zt + 8)
            organ_pipe(J, p[0], p[1], h, f, k=k, face=k % 2 == 0)
    OV(organ)
    A, B = I.P(0.36, 0.42, zt + 22), I.P(1.64, 0.42, zt + 22)
    OV(lambda J: swag(J, (A[0] - 1, A[1]), (B[0] + 2, B[1]), 5, pal=(TEAM[0], TEAM[1], TEAM[2], TEAM[3]), w=3))
    def slab(J):                                                                     # laje com toalha roxa e o sacrificado aberto
        J.box(0.5, 0.72, 1.28, 1.0, zt, zt + 8, lambda u, v, x, y: GOLD[2] if v > 7 or v < 1 else GORE[2] if hsh(int(u), 3) > 0.72 and v > 2 else TILE[3] if int(u) % 4 else TILE[2],
              lambda u, v, x, y: GOLD[1] if v > 7 or v < 1 else TILE[1], top=lambda x, y: TILE[1])
        a = J.P(0.56, 0.86, zt + 9)
        ax, ay = int(a[0]), int(a[1])
        body = ["hhFF..............", "hFdFFTTTGGTT......", "hFFdFTTGgGTTLLL...", ".hFF.TTGGgTTLLLLLf", ".....TTTGGTT.LLLLf"]
        col = {'h': HAIR, 'F': CORPSE[4], 'd': HOLE, 'T': CORPSE[4], 'G': GORE[3], 'g': GUTS[3], 'L': CORPSE[3], 'f': CORPSE[2]}
        for r, row in enumerate(body):                                               # inclinado junto com a laje
            for q, ch in enumerate(row):
                if ch != '.': J.px(ax - 3 + q, ay - 4 + r + int(q * 0.45), col[ch])
        for k in range(7): J.px(ax + 2, ay + 2 + k, CORPSE[3] if k < 6 else CORPSE[4]); J.px(ax + 3, ay + 2 + k, CORPSE[2])
        for k in range(4): J.px(ax + 5 + (f + k) % 2, ay - 6 - k * 2 - (f % 4), GORE[3])
    OV(slab)
    OV(lambda J: rose_brazier(J, 0.33, 1.58, f, z=zt, seed=2))
    def relics(J):
        for k, ty in enumerate((1.22, 1.44, 1.64)):
            p = J.P(1.67, ty, zt)
            if k == 1: skull(J, int(p[0]), int(p[1]) + 1, 5)
            else: candle(J, int(p[0]), int(p[1]) + 1, f, k=k, h=4)
    OV(relics)
    OV(lambda J: hanging_body(J, *[int(q) for q in I.P(1.86, 0.75, zt)], f, k=1, chain_len=0))
    for k in range(5):                                                               # notas subindo dos tubos
        ph = ((f + k * 1.6) % FR) / FR
        x, y = I.P(0.4 + 0.3 * k, 0.42, zt + 40)
        x += math.sin(ph * 5 + k) * 2; y -= ph * 14
        c = ROSE[2] if ph < 0.6 else ROSE[1]
        for (a, b) in ((0, 0), (1, 0), (1, 1), (1, 2), (2, 3)): I.px(int(x) + a, int(y) - b, c)
    for k, (dx, dy) in enumerate(((14, 27), (24, 31), (42, 30))): OV(lambda J: candle(J, dx, oy + dy, f, k=k, h=4))
    blood_pool(I, 31, oy + 30, w=6, seed=4)
    sx_, sy_ = I.P(1.02, 1.02)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


TRIBAL = {'centro': (centro, 3), 'casa': (casa, 2), 'serraria': (serraria, 2), 'mineracao': (mineracao, 2), 'moinho': (moinho, 2),
          'quartel': (quartel, 3)}
CHEF = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3), 'torre': (torre, 1), 'templo': (templo, 2),
        'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2), 'altar': (altar, 2)}
ALL = dict(TRIBAL, **CHEF)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_ashaeloth_{k}.png')
        print(k, im.size)
