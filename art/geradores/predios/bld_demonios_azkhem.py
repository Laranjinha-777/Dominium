"""Prédios de Azkhem, o Deus dos Sussurros: as TORRES DO CONCLAVE (escolhido pelo usuário em 17/12/2026,
continuando a casa aprovada). Torres redondas e finas de pedra azul, de alturas diferentes e ligadas por
passarelas, telhados pontudos e tortos cor de índigo com nervuras de ouro e faixa do time, janelas em ogiva
com luz ciano, olhos que vigiam, rostos que sussurram na pedra, corujas de pedra, círculos de invocação
com sacrificados, cérebros em potes e grimórios de pele.
Nada de chifres, ferro negro ou arenito: isso é da Horda e de Vastrak. Nada futurista: a luz é de magia.
Uso: python bld_demonios_azkhem.py SAIDA [centro casa ...]  -> SAIDA/bld_azkhem_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios_horda import *
import bld_demonios as BD
import bld_demonios_horda as HH
import bld_v2 as V2
from bld_demonios_vastrak import ell, ell_far, cyl_wall, cyl_point, rim_point, circ, SQ2, CUT, log_stack, arm_out, limb_heap
from bld_all import sack

NIGHT = (10, 12, 28)
CFIRE = [(30, 84, 150), (60, 160, 206), (150, 232, 244), (240, 255, 255)]                         # fogo azul
GLEGS = [GOLD[0], GOLD[0], GOLD[1]]
STEEL = [(66, 74, 104), (112, 124, 156), (176, 190, 214)]


# ----------------------------------------------------------------------------- texturas
def lz(s):
    """Luz da pedra azul: esquerda clara, direita escura."""
    return 4 if s > 0.3 else 3 if s > -0.4 else 2


def blue_stone(u, v, s, seed=0):
    row = int(v) // 4
    if int(v) % 4 == 0: return AZ[lz(s) - 2]
    if int(u + (row % 2) * 3.5 + seed) % 7 == 0: return AZ[lz(s) - 2]
    h = hsh(int((u + (row % 2) * 3.5 + seed) / 7), row, seed)
    return AZ[lz(s) - 1] if h > 0.8 else AZ[min(5, lz(s) + 1)] if h < 0.08 else AZ[lz(s)]


def ogive(du, dv, hw, oh):
    """Dentro de uma ogiva de meia-largura hw e altura oh? Devolve 'rim', 'in' ou None."""
    if dv < 0 or dv >= oh or abs(du) > hw: return None
    st = oh - hw * 1.5
    w = hw if dv < st else hw * math.sqrt(max(0.0, 1 - ((dv - st) / (hw * 1.5)) ** 2))
    if abs(du) > w: return None
    return 'rim' if abs(du) > w - 1 or dv > oh - 1.2 else 'in'


def glow(dv, oh, f, k):
    """Luz de vela azul atrás do vidro, tremulando."""
    t = dv / oh + 0.12 * (((f + k * 3) % FR) in (2, 5))
    return CYAN[3] if t < 0.25 else CYAN[2] if t < 0.5 else CYAN[1] if t < 0.78 else CYAN[0]


def win_fill(kind, du, dv, hw, oh, f, k):
    if kind == 'dark': return NIGHT if dv > 1 else AZ[1]
    if kind == 'team':                                                                # cortina do time
        return TEAM[1] if int(du + 20) % 3 == 0 else TEAM[2]
    if kind == 'watcher':                                                             # demônio-coruja espiando
        if dv < oh * 0.55 and abs(du) < hw - 1.2: return NIGHT
        if oh * 0.42 < dv < oh * 0.62 and 0.6 < abs(du) < 1.6: return GOLD[2]
        return glow(dv, oh, f, k)
    if kind == 'door':
        if abs(du) < 0.6: return AZ[0]
        if int(dv) in (3, 8): return GOLD[1]
        return WOOD[2] if du < 0 else WOOD[1]
    if kind == 'curtain':                                                             # porta aberta com cortina
        if abs(du) > hw * 0.42 + 0.25 * dv * 0.2: return TEAM[2] if int(abs(du) * 2) % 3 else TEAM[1]
        return CYAN[1] if dv < 2 else NIGHT
    return glow(dv, oh, f, k)


def tower_face(wins=(), cornices=(), f=0, seed=0, runes=(), base=3, H=99):
    """Parede de torre. wins = [(u, v0, hw, oh, tipo)]; cornices = alturas das faixas de ouro;
    runes = colunas (u, v0, v1) de escrita que acende e apaga."""
    def fn(u, v, s):
        for k, (uc, v0, hw, oh, kind) in enumerate(wins):
            part = ogive(u - uc, v - v0, hw, oh)
            if part == 'rim': return GOLD[2] if s > -0.2 else GOLD[1]
            if part: return win_fill(kind, u - uc, v - v0, hw, oh, f, k + seed)
            if v0 - 1 <= v < v0 and abs(u - uc) <= hw + 0.5 and v0 > 3: return AZ[5]
        vi = int(v)
        for vc in cornices:
            if vi == vc: return GOLD[2] if s > 0.1 else GOLD[1]
            if vi == vc - 1: return AZ[1]
        for k, (uc, v0, v1) in enumerate(runes):
            if abs(u - uc) < 1.1 and v0 <= v < v1 and int(v - v0) % 5 != 4:
                r = int((v - v0) // 5)
                if hsh(int(u - uc + 2), int(v - v0) % 5, r + seed) > 0.42:
                    return CYAN[2] if (r + f + k * 2) % 4 == 0 else CYAN[0]
        if v < base: return AZ[lz(s) - 1] if vi else AZ[0]
        return blue_stone(u, v, s, seed)
    return fn


def top_ring(ex, ey, d, x, y):
    return GOLD[1] if d > 0.88 else AZ[4]


def drum(I, cx, cy, R, z0, z1, face, top=top_ring):
    ell(I, cx, cy, R, z1, top)
    cyl_wall(I, cx, cy, R, z0, z1, face)


def tiles(team=(0.1, 0.2), rib=11):
    """Telhado índigo em escamas, beira e nervuras de ouro, faixa do time."""
    def fn(s, h, nx):
        if h < 0.035: return GOLD[2] if nx < 0.3 else GOLD[1]
        if team and team[0] < h < team[1]: return TEAM[2] if nx < -0.1 else TEAM[1] if nx < 0.6 else TEAM[0]
        if team and team[1] <= h < team[1] + 0.03: return GOLD[1]
        if abs(((s + rib / 2) % rib) - rib / 2) < 0.6 and (team[1] if team else 0.04) < h < 0.5: return GOLD[1] if nx < 0.3 else GOLD[0]
        row = int(h * 22)
        lit = 3 if nx < -0.3 else 2 if nx < 0.45 else 1
        return AZ[lit - 1] if int(s + (row % 2) * 2) % 4 == 0 and h < 0.7 else AZ[lit]
    return fn


def crooked_roof(I, cx, cy, R, z0, z1, bend=0.2, k=1.35, team=(0.1, 0.2)):
    """Telhado pontudo e torto (bend > 0 entorta para a direita). Devolve o ponto da ponta."""
    return BD.hat(I, cx, cy, R, z0, z1, tiles(team), k=k, bend=bend)


# ----------------------------------------------------------------------------- pontas e enfeites
def star_tip(I, p, f, k=0):
    """Ponta de ouro com estrela que pisca."""
    x, y = p
    for j in range(4): I.px(x, y - j, GOLD[1] if j % 2 else GOLD[2])
    big = (f + k) % 4 < 2
    c = CYAN[3] if big else CYAN[2]
    I.px(x, y - 6, c)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): I.px(x + d[0], y - 6 + d[1], CYAN[2] if big else CYAN[1])


def claw_tip(I, p):
    """Ponta de ouro em forma de garra de coruja segurando uma gema ciano."""
    x, y = p
    for j in range(3): I.px(x, y - j, GOLD[1])
    stamp(I, x, y - 3, ["G...g", "G.C.g", "GCCcg", ".GCg.", "..G.."], {'G': GOLD[2], 'g': GOLD[1], 'C': CYAN[2], 'c': CYAN[1]})


OWL = ["o.....o",
       "oo.o.oo",
       "OOOoOOo",
       "OyyOyyo",
       "OykokyO",
       "oOOgOOo",
       "OoOOOoo",
       "OoOoOoo",
       "OooOooo",
       ".oOoOo.",
       "..g.g.."]


def owl_statue(I, x, y, f, k=0, ped=5):
    """Coruja de pedra num pedestal, olhos de ouro que se acendem em ciano."""
    for j in range(ped):
        for i in range(-4, 5):
            I.px(x + i, y - j, (GOLD[1] if i < 1 else GOLD[0]) if j == ped - 1 else AZ[4] if i < -1 else AZ[3] if i < 2 else AZ[2])
    on = (f + k * 3) % FR in (2, 3, 4)
    stamp(I, x, y - ped, OWL, {'o': STEEL[0], 'O': STEEL[1] if k < 9 else AZ[4], 'y': GOLD[2], 'k': CYAN[3] if on else NIGHT, 'g': GOLD[1]})


def whisper_face(I, x, y, f, k=0):
    """Rosto preso na pedra, boca aberta sussurrando: letras ciano saem dela."""
    stamp(I, x, y, [".SSS.", "SsSsS", "SdSdS", "SsSsS", ".mmm.", ".SmS."],
          {'S': AZ[5], 's': AZ[4], 'd': NIGHT, 'm': NIGHT if (f + k) % 4 < 2 else CYAN[0]})


def whispers(I, x, y, f, k=0, d=1, n=3):
    """Letras do sussurro flutuando (depois do contorno)."""
    for m in range(n):
        ph = ((f + m * 2.7 + k) % FR) / FR
        px, py = x + d * (2 + ph * 9), y - ph * 4 + math.sin(ph * 7 + m) * 1.5
        c = CYAN[2] if ph < 0.6 else CYAN[1]
        I.px(px, py, c)
        if m % 2: I.px(px + 1, py, c)
        else: I.px(px, py - 1, c)


def great_eye(I, x, y, f):
    """O Olho de Azkhem: olho grande com pálpebras de ouro na fachada, a íris passeia e pisca."""
    closed = f % FR == 7
    look = [0, 1, 2, 2, 0, -2, -2, 0][f % FR]
    for i in range(-7, 8):
        hh = int(round(3.4 * math.sqrt(max(0, 1 - (i / 7.4) ** 2))))
        for j in range(-hh, hh + 1):
            c = (236, 228, 214) if i < 3 else (204, 196, 190)
            if closed: c = AZ[4] if j < 0 else AZ[3]
            else:
                d = math.hypot(i - look, j)
                if d < 2.9: c = CYAN[1] if i - look < 1 else CYAN[0]
                if d < 1.5: c = NIGHT
                if i - look == -1 and j == -1: c = CYAN[3]
                if abs(i) > 4 and (i + j) % 3 == 0: c = GORE[3]
            if closed and j == 0: c = NIGHT
            if abs(j) == hh: c = GOLD[2] if j < 0 else GOLD[1]
            I.px(x + i, y + j, c)
    I.px(x - 8, y, GOLD[2]); I.px(x + 8, y, GOLD[1])
    for i in (-4, 0, 4): I.px(x + i, y - 5, GOLD[2]); I.px(x + i, y - 6, GOLD[1])            # cílios de ouro
    if not closed:
        for dx, n in ((-3, 11), (2, 6), (4, 3)):                                          # chora sangue
            for j in range(n): I.px(x + dx, y + 3 + j, GORE[3] if j in (0, n - 1) else GORE[2])


def skybridge(I, P, Q, arch=3, rail=True):
    """Passarela de pedra entre duas torres, com parapeito de ouro e arco por baixo (pontos de tela)."""
    (x0, y0), (x1, y1) = P, Q
    n = int(abs(x1 - x0))
    for k in range(n + 1):
        t = k / max(n, 1)
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t - math.sin(math.pi * t) * arch
        if rail: I.px(x, y - 4, GOLD[2] if k % 3 else GOLD[1])
        if rail and k % 3 == 0:
            for j in (1, 2, 3): I.px(x, y - j, GOLD[0])
        I.px(x, y - 1, AZ[5]) if not (rail and k % 3 == 0) else None
        I.px(x, y, AZ[4]); I.px(x, y + 1, AZ[3]); I.px(x, y + 2, AZ[2])
        drop = int(5 * abs(2 * t - 1) ** 3)
        for j in range(drop): I.px(x, y + 3 + j, AZ[2] if j % 3 else AZ[1])
        I.px(x, y + 3 + drop, AZ[1])


def on_bridge(P, Q, t, arch=3):
    return P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t - math.sin(math.pi * t) * arch + 4


SPLAY = ["a...........a",
         ".aa..hhh..aa.",
         "..aa.FFF.aa..",
         "...aTTTTTa...",
         "....TBGBT....",
         "....TGGGT....",
         "....TTGTT....",
         "...LLL.LLL...",
         "..LL.....LL..",
         ".f.........f."]


def ritual(I, cx, cy, R, f, z=0, body=True, n=6, star=True, dark=True):
    """Círculo de invocação no chão: piso escuro, dois aros, estrela riscada com sangue, runas acesas
    girando e um sacrificado aberto no meio. Devolve os pontos das velas."""
    Cx, Cy = I.P(cx, cy, z)
    rx, ry = R * 16 * SQ2, R * 8 * SQ2
    def el(r, a): return Cx + math.cos(a) * rx * r, Cy + math.sin(a) * ry * r
    if dark: ell(I, cx, cy, R, z, lambda ex, ey, d, x, y: NIGHT if hsh(x, y, 8) > 0.25 else AZ[0])
    for rad in (1.0, 0.74):
        for k in range(200): I.px(*el(rad, 2 * math.pi * k / 200), DARK[2] if rad == 1.0 else DARK[1])
    for k in range(24):                                                              # runas
        a = 2 * math.pi * (k + f / FR) / 24
        x, y = el(0.87, a)
        c = CYAN[3] if (k + f) % 6 == 0 else DARK[3]
        I.px(x, y, c)
        if k % 2: I.px(x + 1, y, DARK[2])
    if star:
        pts = [el(0.74, -math.pi / 2 + 2 * math.pi * k * 2 / 5) for k in range(6)]
        for a, b in zip(pts, pts[1:]): I.line(a, b, GORE[2])
        for k in range(5): I.px(*pts[k], GORE[3])
    if body:
        for w, dy in ((6, 2), (7, 3), (6, 4)):
            for i in range(-w, w + 1): I.px(Cx + i, Cy + dy, GORE[1] if abs(i) < w else GORE[0])
        stamp(I, Cx, Cy + 4, SPLAY, {'a': CORPSE[3], 'h': HAIR, 'F': CORPSE[4], 'T': CORPSE[4], 'B': GORE[2],
                                     'G': GUTS[2] if f % 4 < 2 else GUTS[1], 'L': CORPSE[3], 'f': CORPSE[2]})
    return [el(1.0, 2 * math.pi * (k + 0.5) / n) for k in range(n)]


def flesh_vein(I, pt, u0, du, z0, z1, seed=0):
    """Veia grossa de carne viva subindo pela pedra; pt(u, z) dá o ponto de tela."""
    n = int((z1 - z0) * 1.5)
    for k in range(n + 1):
        t = k / n
        u = u0 + du * t + math.sin(t * 7 + seed) * 1.6
        x, y = pt(u, z0 + (z1 - z0) * t)
        w = 2 if t < 0.45 else 1
        for i in range(w + 1): I.px(x + i, y, GUTS[1] if i == 0 else GUTS[0])
        if k % 6 == 0: I.px(x, y, GUTS[2])
        if k % 9 == 4 and t < 0.8:
            d = -1 if (k // 9) % 2 else 1
            for j in range(3): I.px(x + d * (j + 1), y - j // 2 - 1, GUTS[0] if j else GUTS[1])


def soul_wisp(I, x, y, f, k=0, rise=22):
    """Alma arrancada subindo do sacrificado (depois do contorno)."""
    for m in range(3):
        ph = ((f + m * 2.7 + k) % FR) / FR
        px, py = x + math.sin(ph * 6 + m * 2) * 2.5, y - ph * rise
        I.px(px, py, CYAN[3] if ph < 0.4 else CYAN[2]); I.px(px, py + 1, CYAN[1]); I.px(px - 0.6, py + 2, CYAN[0])


def blue_brazier(I, tx, ty, f, z=0, seed=0):
    return iron_bowl_fire(I, tx, ty, f, z=z, pal=CFIRE, seed=seed, legs=GLEGS)


SLATE_COL = {'S': GOLD[2], 'W': AZ[5], 'G': GOLD[2], 'R': CYAN[1], 'T': TEAM[2], 'B': CYAN[2], 'K': CYAN[1]}


def slate_sign(I, tx, ty, icon, f, z=15):
    """Placa de ardósia com moldura de ouro pendurada num poste azul, desenho em ouro e ciano."""
    x, y = I.P(tx, ty, 0)
    for j in range(z + 2): I.px(x, y - j, AZ[4] if j % 4 else AZ[2]); I.px(x + 1, y - j, AZ[2])
    for i in range(13): I.px(x + i, y - z - 1, GOLD[2] if i < 7 else GOLD[1])
    I.px(x, y - z - 2, GOLD[2]); I.px(x, y - z - 3, CYAN[2])
    bx, by = x + 2, y - z + 1
    for i in (2, 8): I.px(bx + i, by - 1, GOLD[0])
    for j in range(11):
        for i in range(11):
            edge = i in (0, 10) or j in (0, 10)
            I.px(bx + i, by + j, (GOLD[2] if i + j < 11 else GOLD[1]) if edge else NIGHT if (i + j) % 7 else AZ[1])
    for j, row in enumerate(V2.ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.': I.px(bx + 2 + i, by + 2 + j, SLATE_COL[ch])


def flayed_banner(I, x, y, team=True):
    """Pele esfolada com rosto, esticada como estandarte, com barra do time."""
    stamp(I, x, y, FLAYED, flayed_col(True))
    if team:
        for i in range(-2, 3): I.px(x + i, y - 5, TEAM[2]); I.px(x + i, y - 4, TEAM[1])


def gold_ring(I, x, y, rx, ry, f, front):
    """Anel de runas de ouro girando em volta de um telhado."""
    for k in range(90):
        a = 2 * math.pi * k / 90
        if (math.sin(a) > 0) != front: continue
        ph = (k + f * 3) % 10
        if ph in (0, 1): continue
        px, py = x + math.cos(a) * rx, y + math.sin(a) * ry
        lit = ph == 5
        I.px(px, py, (CYAN[3] if lit else GOLD[2]) if front else (CYAN[1] if lit else GOLD[1]))
        I.px(px, py + 1, (CYAN[0] if lit else GOLD[0]))


def tank(I, x, y, f, h=15):
    """Cuba de vidro com cérebro e espinha boiando em líquido ciano, tampa e base de ouro."""
    bob = [0, 0, -1, -1, -1, 0, 0, 0][f % FR]
    for j in range(h):
        for i in range(-4, 5):
            if j in (0, 1, h - 1): c = GOLD[2] if i < 0 else GOLD[1]
            elif abs(i) == 4: c = (150, 190, 210) if i < 0 else (90, 130, 160)
            else: c = CYAN[0] if (i + j) % 5 else (52, 138, 168)
            I.px(x + i, y - j, c)
    stamp(I, x, y - h + 8 + bob, [".bBbb.", "bBbBbB", "BbbBbb", ".BbBb."], {'b': GUTS[3], 'B': GUTS[1]})
    for j in range(4): I.px(x + (j % 2), y - h + 9 + j + bob, BONE[3] if j % 2 else BONE[1])
    ph = (f % FR) / FR
    I.px(x - 2, y - 3 - ph * 8, CYAN[3]); I.px(x + 2, y - 2 - ((ph + 0.5) % 1) * 8, CYAN[2])
    for j in range(3, h - 3): I.px(x - 3, y - j, (200, 236, 244)) if j % 5 < 3 else None


# ----------------------------------------------------------------------------- centro
def centro(f):
    """O Conclave: torre alta do Olho no meio, com galeria de ouro de onde pendem cabeças e anel de runas em
    volta do telhado torto, ligada por passarelas a duas torres menores, com corpos pendurados nelas; veias
    de carne viva subindo pela pedra; plataforma redonda com o grande círculo de invocação e um sacrificado
    aberto, corujas de pedra, cuba com cérebro e espinha, mesa de dissecação."""
    I = Iso(3, 100)
    OV = lambda draw: HH.overlay(I, draw)
    px_, py_, Rp = 1.5, 1.5, 1.46
    def paving(ex, ey, d, x, y):
        if d > 0.94: return GOLD[1] if ex < 0.2 else GOLD[0]
        if hsh(x // 4, y // 2, 3) > 0.8: return AZ[2]
        return AZ[3] if (x + (y // 3) * 3) % 7 and y % 3 else AZ[2]
    ell(I, px_, py_, Rp, 4, paving)
    cyl_wall(I, px_, py_, Rp, 0, 4, lambda u, v, s: GOLD[0] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1] if int(u) % 8 else AZ[1])
    # torre do Olho
    cx, cy, R, H = 1.08, 1.08, 0.52, 50
    C = circ(R)
    drum(I, cx, cy, R + 0.12, 4, 9, lambda u, v, s: GOLD[1] if int(v) == 4 else AZ[lz(s) - 1] if int(u) % 6 else AZ[1])
    face = tower_face(wins=[(C * 0.5, 0, 3.8, 13, 'curtain'), (C * 0.22, 11, 2.3, 9, 'watcher'), (C * 0.78, 11, 2.3, 9, 'light')],
                      cornices=(16, 24, 39), f=f, seed=2)
    cyl_wall(I, cx, cy, R, 9, H, face)
    pt = lambda u, z: cyl_point(I, cx, cy, R, u, z)
    flesh_vein(I, pt, C * 0.12, 5, 9, 46, seed=1)
    flesh_vein(I, pt, C * 0.9, -5, 9, 34, seed=3)
    Rg = 0.64
    crown = tower_face(wins=[(circ(Rg) * t, 1, 1.9, 6, 'dark') for t in (0.14, 0.32, 0.5, 0.68, 0.86)], cornices=(8,), f=f, seed=5, base=0)
    ell(I, cx, cy, Rg, 59, top_ring)
    cyl_wall(I, cx, cy, Rg, 50, 59, crown)
    Tx, Ty = I.P(cx, cy, 73)
    gold_ring(I, Tx, Ty, 20, 7, f, False)
    apex = crooked_roof(I, cx, cy, Rg + 0.1, 59, 96, bend=0.2)
    I.outline()
    X, Y = I.P(cx, cy, 0)
    front = Y + R * 8 * SQ2
    great_eye(I, int(X), int(front) - 41, f)
    bob = [0, -1, -1, -2, -2, -1, -1, 0][f]
    OV(lambda J: floating_eye(J, apex[0] + 1, apex[1] - 4 + bob, f, r=3))
    def heads(J):
        for k, u in enumerate((0.1, 0.27, 0.73, 0.9)):
            hx, hy = cyl_point(J, cx, cy, Rg, circ(Rg) * u, 50)
            hanging_head(J, int(hx), int(hy), f, k=k, chain_len=2 + k % 2)
    OV(heads)
    gold_ring(I, Tx, Ty, 20, 7, f, True)
    # torres menores e passarelas
    side = [((0.42, 2.2), 0.26, 36, 60, -0.12, 30), ((2.2, 0.42), 0.25, 27, 48, 0.12, 22)]
    for k, ((tx, ty), r, h, zr, bend, zb) in enumerate(side):
        d = -1 if k == 0 else 1
        P = (X + d * (R * 16 * SQ2 - 1), Y + 2 - zb - 2)
        Sx, Sy = I.P(tx, ty, zb)
        Q = (Sx - d * (r * 16 * SQ2 - 2), Sy + 1)
        OV(lambda J: skybridge(J, P, Q, arch=1))
        bx, by = on_bridge(P, Q, 0.5, arch=1)
        if k == 0: OV(lambda J: hanging_body(J, int(bx), int(by), f, k=1, chain_len=2))
        else: OV(lambda J: hanging_head(J, int(bx), int(by), f, k=2, chain_len=4))
        c = circ(r)
        def turret(J):
            drum(J, tx, ty, r + 0.06, 0, 6, lambda u, v, s: GOLD[1] if int(v) == 5 else AZ[0] if v < 1 else AZ[lz(s) - 1])
            wins = [(c * 0.36, 17, 2.1, 8, 'light'), (c * 0.68, 6, 2.1, 8, 'watcher')] if k == 0 else [(c * 0.32, 4, 2.1, 8, 'watcher'), (c * 0.62, 11, 2.1, 8, 'light')]
            cyl_wall(J, tx, ty, r, 6, h, tower_face(wins=wins, cornices=(h - 8,), f=f, seed=7 + k))
            flesh_vein(J, lambda u, z: cyl_point(J, tx, ty, r, u, z), c * (0.85 if k else 0.15), 2, 6, 22, seed=k)
            ap = crooked_roof(J, tx, ty, r + 0.13, h, zr, bend=bend, k=1.25, team=(0.12, 0.26))
            if k == 0: claw_tip(J, ap)
            else: star_tip(J, ap, f, k=3)
        OV(turret)
    # pátio: círculo de invocação
    spots = ritual(I, 1.95, 1.95, 0.62, f, z=4, n=5)
    for k, (x, y) in enumerate(spots): OV(lambda J: candle(J, int(x), int(y), f, k=k))
    for k, dx in enumerate((-19, 19)): OV(lambda J: owl_statue(J, 48 + dx, I.oy + 31, f, k=k))
    OV(lambda J: tank(J, 48 - 30, I.oy + 27, f))
    OV(lambda J: dissection_table(J, 48 + 31, I.oy + 27, f, slab=(AZ[5], AZ[3], GOLD[1])))
    X, Y = I.P(1.95, 1.95, 4)
    soul_wisp(I, X, Y - 4, f)
    for k, dx in ((0, 31), (1, -19)):                                                 # sangue escorrendo da plataforma
        yy = I.oy + 24 + Rp * 8 * SQ2 * math.sqrt(1 - (dx / (Rp * 16 * SQ2)) ** 2) - 4
        for j in range(5): I.px(48 + dx, yy + j, GORE[2]); I.px(49 + dx, yy + j - 1, GORE[1])
    sx_, sy_ = I.P(1.6, 1.6)
    I.shadow(sx_, sy_, 47, 21, 0.4)
    return I


# ----------------------------------------------------------------------------- quartel
HALBERD_OWL = [".o...o.",
               ".OoOoO.",
               ".yOgOy.",
               ".OOOOO.",
               "SSTTTss",
               "S.TTT.s",
               "S.StS.s",
               "..S.s..",
               "..S.s..",
               ".SS.ss."]


def owl_guard(I, x, y, f, k=0):
    """Armadura de guarda do Conclave num suporte: elmo de coruja, tabardo do time e alabarda."""
    stamp(I, x, y, HALBERD_OWL, {'o': AZ[3], 'O': STEEL[2], 'y': CYAN[2] if (f + k) % 4 else CYAN[3], 'g': GOLD[2],
                                 'S': STEEL[2], 's': STEEL[1], 'T': TEAM[2], 't': TEAM[1]})
    for j in range(15): I.px(x + 4, y - j, WOOD[4] if j % 2 else WOOD[3])
    for j in range(12, 16):
        for i in range(1, 4 - abs(j - 13)): I.px(x + 4 + i, y - j, STEEL[2])
    I.px(x + 4, y - 15, STEEL[2]); I.px(x + 4, y - 16, STEEL[2]); I.px(x + 3, y - 13, STEEL[1])


def bound_pell(I, x, y, f, k=0):
    """Poste de treino azul com um prisioneiro acorrentado pelos pulsos, barriga aberta."""
    for j in range(17): I.px(x, y - j, AZ[4] if j % 4 else AZ[2]); I.px(x + 1, y - j, AZ[2])
    for i in range(-4, 5): I.px(x + i, y - 16, GOLD[2] if i < 1 else GOLD[1])
    I.px(x, y - 18, CYAN[2]); I.px(x, y - 17, GOLD[2])
    stamp(I, x, y - 1, ["G.......G", "a..hhh..a", "a..hFF..a", ".a.FdF.a.", ".aTTTTTa.", "..TTBTT..", "..TBGBT..", "...GGt...",
                        "..LLgLL..", "..LL.LL..", "..L...L..", "..f...f.."],
          {'G': GOLD[2] if False else GUTS[2], 'h': HAIR, 'a': CORPSE[3], 'F': CORPSE[4], 'd': GORE[1], 'T': CORPSE[4], 'B': GORE[3],
           'g': GUTS[1], 't': GORE[2], 'L': CORPSE[3], 'f': CORPSE[2]}, k % 2 == 1)
    I.px(x - 4, y - 13, GOLD[2]); I.px(x + 4, y - 13, GOLD[1])
    falling_drop(I, x, y - 4, y, f, k)


def halberd_rack(I, tx, ty):
    """Suporte de alabardas e lanças, em azul e ouro."""
    x, y = I.P(tx, ty, 0)
    for dx in (-8, 8):
        for j in range(10): I.px(x + dx, y - j + dx * 0.5, AZ[4] if dx < 0 else AZ[2])
        I.px(x + dx, y - 10 + dx * 0.5, GOLD[2])
    I.line((x - 8, y - 11), (x + 8, y - 3), GOLD[1]); I.line((x - 8, y - 6), (x + 8, y + 2), GOLD[0])
    for k in range(5):
        bx, by = x - 6 + k * 3, y + (-6 + k * 3) * 0.5
        for j in range(15): I.px(bx, by - j, WOOD[4] if j % 2 else WOOD[3])
        if k % 2:
            for j in range(12, 16):
                for i in range(1, 3 - abs(j - 14) // 2): I.px(bx + i, by - j, STEEL[2])
        I.px(bx, by - 15, STEEL[2]); I.px(bx, by - 16, STEEL[2]); I.px(bx, by - 17, STEEL[1])
        if k == 2: I.px(bx, by - 14, GORE[3]); I.px(bx, by - 13, GORE[2])


def hall_face(L, wins, f, seed=0, cornice=14):
    base = tower_face(wins=wins, cornices=(cornice,), f=f, seed=seed)
    return base


def scale_roof(lit, stripe=(0.62, 0.8)):
    """Telhado reto de escamas índigo, com faixa do time e cumeeira de ouro."""
    def fn(x, y, uv):
        u, v = uv
        if v < 0.07: return GOLD[2] if lit else GOLD[1]
        if v > 0.94: return GOLD[1] if lit else GOLD[0]
        if stripe and stripe[0] < v < stripe[1]: return TEAM[2] if lit else TEAM[1]
        if int(u) % 12 == 0: return GOLD[1] if lit else GOLD[0]
        row = int(v * 9)
        b = 3 if lit else 2
        return AZ[b - 1] if int(u + (row % 2) * 2) % 4 == 0 else AZ[b]
    return fn


def quartel(f):
    """Guarda do Conclave: salão comprido de pedra azul com telhado de escamas entre duas torres de alturas
    diferentes, com corpos e cabeças pendurados nas beiras; na frente, pátio de treino num círculo de runas com
    prisioneiros acorrentados em postes, armaduras com elmo de coruja, suporte de alabardas e a placa."""
    I = Iso(3, 92)
    OV = lambda draw: HH.overlay(I, draw)
    x0, y0, x1, y1 = 0.55, 0.4, 2.45, 0.96
    L, Lr = (x1 - x0) * 17.9, (y1 - y0) * 17.9
    I.box(x0, y0, x1, y1, 0, 20, boxf2(tower_face([(L * 0.36, 4, 2.4, 10, 'light'), (L * 0.6, 0, 4.0, 14, 'curtain'),
                                                   (L * 0.82, 4, 2.2, 10, 'watcher')], (16,), f, 3), 0.6),
          boxf2(tower_face([(Lr * 0.5, 4, 2.2, 9, 'light')], (16,), f, 4), -0.7))
    I.gable_roof_x(x0, y0, x1, y1, 20, 34, over=0.12, front_fn=scale_roof(True), back_fn=scale_roof(False),
                   gable_fn=lambda x, y: AZ[2] if (x + y) % 5 else AZ[1])
    I.outline()
    def eave(J):
        for k, tx in enumerate((1.42,)):
            hx, hy = J.P(tx, y1 + 0.12, 20)
            hanging_head(J, int(hx), int(hy) + 1, f, k=k, chain_len=2)
    OV(eave)
    for k, (tx, ty, r, h, zr, bend) in enumerate(((2.58, 0.62, 0.32, 31, 55, 0.14), (0.45, 0.8, 0.38, 43, 73, -0.16))):
        c = circ(r)
        def turret(J):
            drum(J, tx, ty, r + 0.07, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
            wins = [(c * 0.36, 7, 2.1, 8, 'light'), (c * 0.64, 17, 2.1, 8, 'watcher')] if k == 0 else [(c * 0.3, 9, 2.2, 9, 'watcher'), (c * 0.66, 18, 2.2, 9, 'light'), (c * 0.34, 27, 2.0, 7, 'dark')]
            cyl_wall(J, tx, ty, r, 4, h, tower_face(wins=wins, cornices=(h - 7,), f=f, seed=9 + k))
            flesh_vein(J, lambda u, z: cyl_point(J, tx, ty, r, u, z), c * (0.84 if k == 0 else 0.5), 3, 4, 20 + 4 * k, seed=k)
            ap = crooked_roof(J, tx, ty, r + 0.15, h, zr, bend=bend, k=1.25, team=(0.12, 0.25))
            if k: floating_eye(J, int(ap[0]), int(ap[1]) - 3 + [0, -1, -1, -2, -2, -1, -1, 0][f], f, r=2)
            else: claw_tip(J, ap)
        OV(turret)
    hx, hy = cyl_point(I, 0.45, 0.8, 0.53, circ(0.53) * 0.16, 43)
    OV(lambda J: hanging_body(J, int(hx), int(hy) + 1, f, k=0, chain_len=2))
    # pátio de treino
    cx, cy, Rr = 1.92, 2.0, 0.86
    ell(I, cx, cy, Rr, 0, lambda ex, ey, d, x, y: GOLD[0] if d > 0.93 else GORE[1] if hsh(x, y, 2) > 0.93 else
        AZ[2] if hsh(x // 3, y // 2, 4) > 0.72 else AZ[3])
    spots = ritual(I, cx, cy, Rr - 0.1, f, body=False, star=True, dark=False)
    for k, (dx, dy) in enumerate(((-8, 0), (8, -1))):
        X, Y = I.P(cx, cy, 0)
        blood_pool(I, int(X) + dx, int(Y) + dy + 1, w=4, seed=k)
        OV(lambda J: bound_pell(J, int(X) + dx, int(Y) + dy, f, k=k))
    OV(lambda J: halberd_rack(J, 0.42, 1.72))
    for k, (dx, dy) in enumerate(((-26, 39), (23, 38))): OV(lambda J: owl_guard(J, 48 + dx, I.oy + dy, f, k=k))
    OV(lambda J: slate_sign(J, 0.2, 2.88, 'war', f))
    I.outline()
    sx_, sy_ = I.P(1.5, 1.3)
    I.shadow(sx_, sy_, 46, 19, 0.4)
    return I


def boxf2(face, s):
    return lambda u, v, x, y: face(u, v, s)


def az_pennant(I, x, y, f, h=14, k=0):
    """Haste de ouro com flâmula do time de duas pontas e uma estrela no alto."""
    for j in range(h): I.px(x, y - j, GOLD[1] if j % 4 else GOLD[0])
    top = y - h
    I.px(x, top, GOLD[2]); I.px(x, top - 1, CYAN[3]); I.px(x, top - 2, CYAN[1])
    for i in range(9):
        wy = int(round(math.sin(i * 0.8 - f * math.pi / 4 + k) * 1.3 * (i / 9)))
        for j in range(5):
            if i > 5 and j == 2: continue
            I.px(x + 1 + i, top + 1 + j + wy, TEAM[1] if j == 4 or i % 4 == 3 else TEAM[2])


def column(I, x, y, h):
    """Coluna fina de pedra azul com base e capitel de ouro (ponto de tela no pé)."""
    for j in range(h):
        for i in (-1, 0, 1): I.px(x + i, y - j, AZ[5] if i < 0 else AZ[4] if i == 0 else AZ[2])
    for i in (-2, -1, 0, 1, 2):
        I.px(x + i, y, GOLD[1]); I.px(x + i, y - h + 1, GOLD[2] if i < 1 else GOLD[1])
        if abs(i) < 2: I.px(x + i, y - h + 2, GOLD[1])


def thought(I, a, b, f, k=0):
    """Fio de pensamento ciano que liga o cérebro àquilo que ele comanda."""
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]))
    for t in range(n + 1):
        q = t / max(n, 1)
        x = a[0] + (b[0] - a[0]) * q
        y = a[1] + (b[1] - a[1]) * q - math.sin(math.pi * q) * 5 + math.sin(q * 14 + f * 1.6 + k)
        I.px(x, y, CYAN[3] if (t - f * 2) % 6 == 0 else CYAN[1])


def brain_post(I, x, y, f, k=0):
    """Pedestal azul e ouro com um cérebro em jarra."""
    for j in range(6):
        w = 3 if j in (0, 5) else 2
        for i in range(-w, w + 1): I.px(x + i, y - j, (GOLD[2] if i < 0 else GOLD[1]) if j == 5 else AZ[4] if i < 0 else AZ[2])
    brain_jar(I, x, y - 6, f, k)


# ----------------------------------------------------------------------------- serraria
def ghost_saw(I, x, y, f):
    """Serra encantada que corta sozinha, com cabos de ouro e brilho ciano. (x, y) = o corte."""
    up = [0, 1, 2, 3, 3, 2, 1, 0][f % FR]
    for j in range(15):
        yy = y + 3 - j - up
        I.px(x, yy, STEEL[2]); I.px(x + 1, yy, STEEL[1])
        if j % 2: I.px(x - 1, yy, STEEL[1])
        if y - 4 < yy: I.px(x, yy, GORE[3])
    for i in range(-2, 4): I.px(x + i, y - 12 - up, GOLD[2] if i < 1 else GOLD[1])
    I.px(x - 3, y - 13 - up, CYAN[2]); I.px(x + 4, y - 13 - up, CYAN[2])


def screaming_log(I, x, y, f, w=10):
    """Tora viva no cavalete: tem rosto, grita e sangra no corte."""
    for dx in (-w + 4, w - 4):
        I.line((x + dx - 3, y), (x + dx + 2, y - 6), GOLD[1]); I.line((x + dx + 3, y), (x + dx - 2, y - 6), GOLD[0])
    cols = [WOOD[1], WOOD[2], WOOD[2], WOOD[3], WOOD[3], WOOD[4]]
    for i in range(-w, w + 1):
        for j, c in enumerate(cols):
            I.px(x + i, y - 6 - j, WOOD[1] if hsh(i // 3, j) > 0.82 else c)
    for j in range(6): I.px(x - w - 1, y - 6 - j, CUT[2] if 0 < j < 5 else WOOD[1]); I.px(x + w + 1, y - 6 - j, CUT[1] if 0 < j < 5 else WOOD[1])
    wide = f % 4 < 2                                                                 # rosto gritando na casca
    stamp(I, x - w + 6, y - 5, [".FFFFF.", "FddFddF", "FdrFrdF", "FFFFFFF", "FFmmmFF", ".FmmmF." if wide else ".FFFFF."],
          {'F': WOOD[5], 'd': NIGHT, 'r': GORE[3], 'm': GORE[0]})
    for j in range(7): I.px(x + 3, y - 9 + j, GORE[3] if j % 3 else GORE[2]); I.px(x + 4, y - 8 + j, GORE[2])


def serraria(f):
    """Serraria do Conclave: rotunda aberta de colunas com telhado torto, uma pilha de toras com as pontas
    serradas e um morto no meio delas; na frente, uma tora viva que grita no cavalete enquanto a serra
    encantada corta sozinha, comandada por um cérebro em jarra. Corpos pendurados na beira e placa do machado."""
    I = Iso(2, 72)
    OV = lambda draw: HH.overlay(I, draw)
    cx, cy, R = 1.12, 0.8, 0.6
    ze = 27
    drum(I, cx, cy, R + 0.07, 0, 3, lambda u, v, s: GOLD[1] if int(v) == 2 else AZ[lz(s) - 1], top=lambda ex, ey, d, x, y: AZ[1] if hsh(x, y) > 0.3 else GORE[0])
    cyl_wall(I, cx, cy, R - 0.02, 3, ze + 2, lambda u, v, s: GOLD[0] if int(v) in (13, 14) and int(u) % 3 else AZ[0] if hsh(int(u / 4), int(v / 4)) > 0.3 else AZ[1], far=True)
    ends = log_stack(I, cx - 0.26, cy + 0.2, 3, rows=(3, 2, 1), step=0.42, depth=8, seed=4, gore=0.4)
    X, Y = ends[3]
    arm_out(I, X + 1, Y + 3, L=5); head(I, X, Y + 3)
    for dx in (-13, 13):
        bx, by = I.P(cx, cy, 3)
        column(I, int(bx) + dx, int(by + (R * 8 * SQ2) * math.sqrt(max(0, 1 - (dx / (R * 16 * SQ2)) ** 2))), ze - 2)
    ap = crooked_roof(I, cx, cy, R + 0.16, ze, ze + 27, bend=0.16, k=1.25, team=(0.1, 0.22))
    I.outline()
    OV(lambda J: star_tip(J, ap, f, k=1))
    for k, (u, body) in enumerate(((0.9, True), (0.2, False))):
        hx, hy = cyl_point(I, cx, cy, R + 0.14, circ(R + 0.14) * u, ze)
        if body: OV(lambda J: hanging_body(J, int(hx), int(hy) + 1, f, k=k, chain_len=1))
        else: OV(lambda J: hanging_head(J, int(hx), int(hy) + 1, f, k=k, chain_len=3))
    oy = I.oy
    OV(lambda J: slate_sign(J, 0.0, 1.88, 'axe', f, z=16))
    sx, sy = 15, oy + 29
    for i in range(-9, 10):
        for j in range(-1, 2):
            if hsh(i, j + 4) > 0.3: I.px(sx + i, sy + j, GORE[1] if hsh(i, j) > 0.6 else CUT[1] if hsh(i, j) > 0.2 else CUT[2])
    OV(lambda J: screaming_log(J, sx, sy, f))
    OV(lambda J: ghost_saw(J, sx + 3, sy - 9, f))
    OV(lambda J: brain_post(J, 34, oy + 31, f))
    OV(lambda J: limb_heap(J, 50, oy + 27))
    thought(I, (33, oy + 17), (sx + 8, sy - 21), f)
    blood_pool(I, sx + 4, sy, w=4, seed=2)
    blood_pool(I, 50, oy + 27, w=5, seed=3)
    sx_, sy_ = I.P(1.1, 1.05)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- mineracao
def _az_collar(u, v, s):
    if int(v) == 4: return GOLD[2] if s > 0 else GOLD[1]
    return blue_stone(u, v, s, 1) if v > 1 else AZ[0]


AZK_MINE = {
    'collar': (lambda u, v, x, y: _az_collar(u, v, 0.6), lambda u, v, x, y: _az_collar(u, v, -0.7)),
    'rim': (AZ[4], AZ[3]), 'wall': (AZ[2], AZ[1]),
    'glow': [(24, 54, 100), CYAN[0], CYAN[1], CYAN[2]],
    'leg': (AZ[5], AZ[3], GOLD[2]), 'brace': AZ[3], 'iron': GOLD[0],
    'plat': (lambda u, v, x, y: GOLD[1], lambda u, v, x, y: GOLD[0], AZ[4]),
    'wheel': (GOLD[2], GOLD[1], CYAN[2]), 'rope': (90, 100, 140),
    'bucket': (AZ[4], AZ[2]), 'ore': (CYAN[1], CYAN[2]), 'tie': AZ[2],
    'slag': (AZ[2], AZ[3], AZ[5]),
}


def crystal(I, x, y, h, lean=0):
    """Cristal ciano pontudo brotando do chão."""
    for j in range(h):
        w = 1 if j < h - 2 else 0
        xx = x + lean * j / h
        I.px(xx - w, y - j, CYAN[2]); I.px(xx, y - j, CYAN[3] if j > h // 2 else CYAN[1])
        if w: I.px(xx + 1, y - j, CYAN[0])


def mineracao(f):
    """Mina do Conclave: o poço com guindaste em pedra azul e ouro, luz ciano lá do fundo, cristais, roda de
    ouro, escravo enforcado na torre, carrinho cheio de cristais e cabeças, morto soterrado na escória."""
    I = Iso(2, 76)
    OV = lambda draw: HH.overlay(I, draw)
    M = AZK_MINE
    oy = I.oy
    pts = HH.shaft_mine(I, f, M, behind=lambda L: [crystal(L, 41, oy + 10, 9, 2), crystal(L, 45, oy + 12, 6, 1)])
    tx, ty = pts['top']
    OV(lambda L: hanging_body(L, int(tx) - 8, int(ty) + 3, f, k=1, chain_len=3))
    OV(lambda L: floating_eye(L, int(tx) - 5, int(ty) - 5 + [0, -1, -1, -1, 0, 0, 0, 0][f], f, r=3))
    def front(L):
        x, y = HH.rails_cart(L, f, M)
        head(L, int(x) - 2, int(y) - 4); head(L, int(x) + 3, int(y) - 4)
        sx, sy = L.P(1.4, 1.72, 0)
        HH.slag_heap(L, sx, sy, M, seed=3)
        crystal(L, sx - 4, sy - 4, 6, -1); crystal(L, sx + 2, sy - 6, 7, 1)
        arm_out(L, int(sx) - 1, int(sy) - 4, L=3)
    OV(lambda L: owl_statue(L, 8, oy + 10, f, k=1))
    OV(front)
    OV(lambda L: slate_sign(L, 2.0, 1.3, 'pick', f, z=14))
    px, py = pts['pit']
    for k in range(4):
        ph = ((f + k * 2) % FR) / FR
        I.px(px - 4 + k * 3 + math.sin(ph * 6 + k), py - 2 - ph * 20, CYAN[3] if ph < 0.5 else CYAN[1])
    az_pennant(I, int(tx) + 2, int(ty) - 2, f, h=11, k=2)
    sx, sy = I.P(1.4, 1.72, 0)
    blood_pool(I, int(sx) - 2, int(sy) + 1, w=4, seed=2)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- moinho
MILLSTONE = ["..LL.LL......",
             "..L..L.......",
             "..LLLL.......",
             ".GTTTTG......",
             "sSSSSSSSSSSs.",
             "SSsSSSsSSSsSS",
             "aaaaaaaaaaaab",
             "GaaGaaaaGaabb",
             "GbbGbbbbGbbb.",
             "AAAAAAAAAAAAA",
             ".AAAAAAAAAAB."]


def millstone(I, x, y, f):
    """Mó moendo um corpo: as pernas ainda para fora, o sangue escorrendo pela calha."""
    kick = f % 4 < 2
    rows = list(MILLSTONE)
    if kick: rows[0] = ".LL..LL......"
    stamp(I, x, y, rows, {'L': CORPSE[3], 'T': CORPSE[2], 'G': GORE[3], 's': AZ[4], 'S': AZ[5], 'a': AZ[4], 'b': AZ[2],
                          'A': GOLD[1], 'B': GOLD[0]})
    falling_drop(I, x - 5, y - 3, y + 1, f, 1)


def moinho(f):
    """Moinho do Conclave: torre fina de pedra azul com telhado torto e faixa do time, velas em forma de asas de
    penas azuis com ossos de ouro, um olho no cubo; ao lado, a mó esmagando um condenado, sacos e placa do trigo."""
    I = Iso(2, 96)
    OV = lambda draw: HH.overlay(I, draw)
    cx, cy, R, H = 1.02, 0.93, 0.42, 38
    C = circ(R)
    drum(I, cx, cy, R + 0.1, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
    cyl_wall(I, cx, cy, R, 4, H, tower_face(wins=[(C * 0.62, 0, 3.4, 12, 'curtain'), (C * 0.8, 14, 2.0, 8, 'watcher'), (C * 0.6, 22, 2.0, 8, 'light')],
                                            cornices=(32,), f=f, seed=3))
    flesh_vein(I, lambda u, z: cyl_point(I, cx, cy, R, u, z), C * 0.92, -4, 4, 26, seed=2)
    ap = crooked_roof(I, cx, cy, R + 0.16, H, H + 26, bend=0.16, k=1.25, team=(0.12, 0.25))
    I.outline()
    OV(lambda J: claw_tip(J, ap))
    oy = I.oy
    OV(lambda J: sack(J, 1.62, 0.42))
    OV(lambda J: millstone(J, 33, oy + 31, f))
    OV(lambda J: slate_sign(J, 2.02, 1.12, 'wheat', f, z=13))
    hx, hy = I.P(cx, cy + R + 0.1, 31)
    rot = f * (90 / FR)
    def sails(J):
        for k in range(4):
            a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
            for t2 in range(8, 45):
                t = t2 / 2
                wd = 7.5 * math.sin(min(1, (t - 3) / 7) * math.pi / 2) * (1 if t < 18 else (23 - t) / 5)
                wd += 1.2 * ((t2 // 2) % 3 == 0) - 0.6
                s = 0.0
                while s < wd:
                    feather = int(t + s * 0.6) % 4
                    c = AZ[5] if feather == 1 else AZ[4] if feather else AZ[2]
                    if s > wd - 1.4: c = CYAN[1] if feather else AZ[3]
                    elif s < 2.2 and feather == 2: c = STEEL[2]
                    J.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
                    s += 0.5
            for t in range(2, 23): J.px(hx + ux * t, hy + uy * t, GOLD[2] if t % 4 else GOLD[1])
    OV(sails)
    OV(lambda J: floating_eye(J, int(hx), int(hy), f, r=3))
    blood_pool(I, 28, oy + 31, w=4, seed=3)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


def orb(I, x, y, f, r=6):
    """Olho gigante flutuando: íris ciano larga com anel de ouro, pupila, veias de sangue."""
    look = [0, 0, 1, 2, 1, 0, -1, -1][f % FR] * r / 6
    x, y = int(x), int(y)
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = math.hypot(i, j)
            if d > r + 0.3: continue
            c = (236, 228, 214) if i + j < r * 0.4 else (200, 190, 180)
            if d > r - 0.8: c = (150, 60, 70)
            elif d > r * 0.55 and hsh(int(math.atan2(j, i) * 3 + 10), 5) > 0.45 and (i + j) % 2 == 0: c = (196, 70, 78)
            q = math.hypot(i - look, j)
            if q < r * 0.62: c = GOLD[2]
            if q < r * 0.52: c = CYAN[2] if i - look + j < -1 else CYAN[1] if i - look + j < 2 else CYAN[0]
            if q < r * 0.26: c = NIGHT
            I.px(x + i, y + j, c)
    I.px(x + look - r * 0.25, y - r * 0.3, (255, 255, 255))


# ============================================================================= Chefatura
def frustum(I, cx, cy, R0, R1, z0, z1, fn):
    """Saia de telhado cônica cortada: fn(u, h, nx), h de 0 (beira) a 1 (alto)."""
    steps = int((z1 - z0 + (R0 - R1) * 12) * 3)
    for st in range(steps + 1):
        h = st / steps
        rr = R0 + (R1 - R0) * h
        Cx, Cy = I.P(cx, cy, z0 + (z1 - z0) * h)
        rx, ry = rr * 16 * SQ2, rr * 8 * SQ2
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) > 1: continue
            c = fn(math.asin(nx) * R0 * 16 * SQ2, h, nx)
            if c is not None: I.px(x, int(Cy + ry * math.sqrt(1 - nx * nx)), c)


def skirt(team=(0.28, 0.5), rib=9):
    def fn(u, h, nx):
        if h < 0.08: return GOLD[2] if nx < 0.3 else GOLD[1]
        if team and team[0] < h < team[1]: return TEAM[2] if nx < -0.1 else TEAM[1] if nx < 0.6 else TEAM[0]
        if abs(((u + rib / 2) % rib) - rib / 2) < 0.6: return GOLD[1] if nx < 0.3 else GOLD[0]
        lit = 3 if nx < -0.3 else 2 if nx < 0.45 else 1
        return AZ[lit - 1] if int(u + int(h * 8) % 2 * 2) % 4 == 0 else AZ[lit]
    return fn


def dome(I, cx, cy, R, z0, H, fn):
    """Cúpula: fn(u, h, nx)."""
    for st in range(H * 3 + 1):
        h = st / (H * 3)
        rr = R * math.sqrt(max(0.0, 1 - h * h))
        if rr < 0.02: continue
        Cx, Cy = I.P(cx, cy, z0 + H * h)
        rx, ry = rr * 16 * SQ2, rr * 8 * SQ2
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) > 1: continue
            c = fn(math.asin(nx) * R * 16 * SQ2, h, nx)
            yy = int(Cy + ry * math.sqrt(1 - nx * nx))
            if c is not None: I.px(x, yy, c); I.px(x, yy - 1, c)
    return I.P(cx, cy, z0 + H)


def steps(I, cx, n, y0, y1, w0, w1, blood=True):
    """Escadaria de frente (tela), com sangue escorrendo no meio."""
    for k in range(n):
        y = y0 + (y1 - y0) * k / n
        w = w0 + (w1 - w0) * k / n
        h = int(math.ceil((y1 - y0) / n))
        for j in range(h + 1):
            for i in range(int(-w), int(w) + 1):
                c = AZ[5] if j == 0 else AZ[3] if i < w * 0.4 else AZ[2]
                if abs(i) > w - 1.5: c = GOLD[2] if i < 0 else GOLD[1]
                I.px(cx + i, y + j, c)
        if blood:
            for i in range(-2, 2):
                for j in range(h + 1):
                    if hsh(i, k) > 0.22: I.px(cx + i + (k % 3 == 1), y + j, GORE[3] if j == 0 else GORE[2])


# ----------------------------------------------------------------------------- arquearia
def arrow(I, x, y, d=1, L=6, glow=True):
    """Flecha cravada: pena ciano do lado de fora."""
    for t in range(L): I.px(x + d * t, y - t // 2, WOOD[4] if t % 2 else WOOD[3])
    I.px(x + d * L, y - L // 2, CYAN[2]); I.px(x + d * L, y - L // 2 - 1, CYAN[1]); I.px(x + d * (L - 1), y - L // 2 - 1, CYAN[2])


def arrow_target(I, x, y, f, k=0):
    """Alvo redondo com anéis, um rosto esfolado pregado no centro e flechas cravadas."""
    I.line((x - 4, y), (x, y - 8), GOLD[1]); I.line((x + 5, y), (x + 1, y - 8), GOLD[0])
    r = 7
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = math.hypot(i, j)
            if d > r + 0.2: continue
            c = GOLD[1] if d > r - 0.9 else BONE[3] if d > 4.6 else AZ[3]
            if i > 2 and c == BONE[3]: c = BONE[2]
            I.px(x + i, y - 10 + j, c)
    stamp(I, x, y - 8, [".SSS.", "SdSdS", "SSSSS", ".mmm.", ".SmS."], {'S': SKIN[3], 'd': HOLE, 'm': GORE[0]})
    for j in range(4 + k): I.px(x - 1, y - 7 + j, GORE[3] if j % 3 else GORE[2])
    arrow(I, x + 1, y - 11, 1 if k % 2 == 0 else -1); arrow(I, x - 3, y - 13, -1, L=5)


def pierced(I, x, y, f, k=0, chain_len=3):
    """Corpo pendurado pelos pés cravado de flechas: alvo vivo."""
    cx, yb = hanging_body(I, x, y, f, k=k, chain_len=chain_len)
    top = y + chain_len
    arrow(I, cx + 1, top + 6, 1, L=4); arrow(I, cx - 1, top + 8, -1, L=4)
    I.px(cx, top + 7, GORE[3])
    return cx, yb


def bow_rack(I, tx, ty):
    x, y = I.P(tx, ty, 0)
    x, y = int(x), int(y)
    for dx in (-7, 7):
        for j in range(13): I.px(x + dx, y - j + dx // 2, AZ[4] if dx < 0 else AZ[2])
        I.px(x + dx, y - 13 + dx // 2, GOLD[2])
    I.line((x - 7, y - 15), (x + 7, y - 8), GOLD[1])
    for k in range(3):
        bx, by = x - 4 + k * 4, y - 2 + (-4 + k * 4) // 2
        for j in range(11):
            off = int(round(2.4 * math.sin(math.pi * j / 10)))
            I.px(bx - off + 1, by - j, WOOD[4] if j % 5 else GOLD[2]); I.px(bx + 1, by - j, STEEL[1])


def arquearia(f):
    """Galeria dos Arqueiros: um aqueduto comprido de três arcos altos e vazados, com caminho de ronda em cima e
    uma torre fina na ponta; de cada arco pende um condenado cravado de flechas. Na frente, a pista com alvos
    redondos com rostos esfolados no centro, flecha encantada voando, suporte de arcos e placa do arco."""
    I = Iso(3, 96)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    x0, y0, x1, y1, H = 0.72, 0.72, 2.86, 0.92, 40
    L, dp = (x1 - x0) * 17.9, y1 - y0
    per = L / 2
    def opening(u, v):
        k = int(u // per)
        return 0 <= k < 2 and ogive(u - (k + 0.5) * per, v, per / 2 - 2.6, 32)
    stone = tower_face(cornices=(H - 4,), f=f, seed=6)
    def wall(u, v, x, y):
        o = opening(u, v)
        if o == 'rim': return GOLD[2]
        if o == 'in':
            return None if opening(u - dp * 17.9, v - 16 * dp) else AZ[1] if int(v) % 4 else AZ[0]
        return stone(u, v, 0.6)
    I.box(x0, y0, x1, y1, 0, H, wall, boxf2(tower_face(cornices=(H - 4,), f=f, seed=2), -0.7),
          top=lambda x, y: AZ[4] if (x + y) % 5 else AZ[3])
    for k in range(13):                                                              # ameias de ouro
        tx = x0 + 0.06 + (x1 - x0 - 0.12) * k / 12
        X, Y = I.P(tx, y1, H)
        for j in range(4): I.px(X, Y - j, AZ[5] if j < 3 else GOLD[2]); I.px(X + 1, Y - j, AZ[3] if j < 3 else GOLD[1])
    for tx in (x0 + (x1 - x0) / 2, x1 - 0.14):                                         # panos do time nos pilares
        X, Y = I.P(tx, y1, H - 6)
        for j in range(16):
            for i in range(-2, 3):
                if j < 14 or abs(i) == (j - 13): I.px(X + i, Y + j + i * 0.5, GOLD[2] if j == 0 else TEAM[1] if i == 2 else TEAM[2])
    I.outline()
    for k in range(2):
        X, Y = I.P(x0 + (x1 - x0) * (k + 0.5) / 2, (y0 + y1) / 2, 31)
        OV(lambda J: pierced(J, int(X) - 1, int(Y), f, k=k, chain_len=5 + 3 * k))
    tx, ty, r, h = 0.42, 0.95, 0.31, 50
    c = circ(r)
    def turret(J):
        drum(J, tx, ty, r + 0.07, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
        cyl_wall(J, tx, ty, r, 4, h, tower_face(wins=[(c * 0.5, 0, 2.8, 10, 'curtain'), (c * 0.34, 17, 1.9, 8, 'watcher'), (c * 0.62, 31, 1.9, 8, 'light')], cornices=(h - 8,), f=f, seed=11))
        flesh_vein(J, lambda u, z: cyl_point(J, tx, ty, r, u, z), c * 0.85, -3, 4, 30, seed=5)
        ap = crooked_roof(J, tx, ty, r + 0.13, h, h + 27, bend=-0.12, k=1.25, team=(0.12, 0.26))
        star_tip(J, ap, f, k=2)
    OV(turret)
    # pista
    for k, (dx, dy) in enumerate(((-12, 40), (6, 43), (25, 38))):
        blood_pool(I, 48 + dx, oy + dy + 1, w=4, seed=k)
        OV(lambda J: arrow_target(J, 48 + dx, oy + dy, f, k=k))
    OV(lambda J: bow_rack(J, 0.72, 2.0))
    OV(lambda J: slate_sign(J, 0.1, 2.85, 'bow', f))
    q = f / FR                                                                       # flecha encantada voando
    ax, ay = 74 - q * 18, oy - 2 + q * 34
    for t in range(6): I.px(ax + t * 0.5, ay - t, CYAN[3] if t < 2 else CYAN[2] if t < 4 else CYAN[1])
    sx_, sy_ = I.P(1.5, 1.3)
    I.shadow(sx_, sy_, 46, 19, 0.4)
    return I


# ----------------------------------------------------------------------------- estabulo
BIRD = ["....hh.......hh....",
        "...hHHh.....hHHh...",
        "..gHeHh.....hHeHg..",
        ".ggHHHh.....hHHHgg.",
        "....hHHh...hHHh....",
        ".....hHHh.hHHh.....",
        "......hHHHHHh......",
        "w....hHHHHHHHh....w",
        "wWw..HHHBBBHHH..wWw",
        "wWWw.HHBBBBBHH.wWWw",
        ".wWWwHHBBBBBHHwWWw.",
        ".cwWWWHBBBBBHWWWwc.",
        "..cwWWWBBBBBWWWwc..",
        "...cwWWHBBBHWWwc...",
        "....ccwHHBHHwcc....",
        "......chHHHhc......",
        ".......hh.hh.......",
        ".......g...g.......",
        "......ggg.ggg......"]
BIRD_FOLD = [r.replace('w', '.', 1)[::-1].replace('w', '.', 1)[::-1] if i in (7, 8) else r for i, r in enumerate(BIRD)]


def fate_bird(I, x, y, f):
    """Ave do Destino: ave azul de duas cabeças, olhos acesos, bico sujo de sangue."""
    blink = f % FR == 5
    rows = BIRD if f % FR in (2, 3, 4) else BIRD_FOLD
    stamp(I, x, y, rows, {'h': AZ[3], 'H': AZ[4], 'e': NIGHT if blink else CYAN[3], 'g': GOLD[2], 'B': CYAN[2], 'w': AZ[3],
                          'W': AZ[5], 'c': CYAN[1]})
    for j in range(3): I.px(x - 8, y - 14 + j, GORE[3]); 
    for dx, dy in ((-1, -8), (1, -10), (0, -6)): I.px(x + dx, y + dy, CYAN[1])


def cage_bars(I, cx, cy, R, z0, z1, Hd, far, n=16):
    """Grades de ouro da gaiola: barras, aros e cúpula. far=True desenha a metade de trás."""
    Cx, Cy0 = I.P(cx, cy, 0)
    rx, ry = R * 16 * SQ2, R * 8 * SQ2
    c1, c2 = (GOLD[0], GOLD[0]) if far else (GOLD[2], GOLD[1])
    def pt(a, z):
        if z <= z1: q = 1.0
        else: q = math.sqrt(max(0.0, 1 - ((z - z1) / Hd) ** 2))
        return Cx + math.cos(a) * rx * q, Cy0 + math.sin(a) * ry * q - z
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        if (math.sin(a) < 0) != far: continue
        z = z0
        while z <= z1 + Hd:
            x, y = pt(a, z)
            I.px(x, y, c1 if math.cos(a) < 0.2 else c2)
            z += 0.4 if z > z1 else 1
    for z in (z0, (z0 + z1) / 2, z1):
        for k in range(200):
            a = 2 * math.pi * k / 200
            if (math.sin(a) < 0) != far: continue
            x, y = pt(a, z)
            I.px(x, y, c1 if math.cos(a) < 0.2 else c2)


def estabulo(f):
    """Viveiro das Aves do Destino: gaiola redonda gigante de grades de ouro com cúpula, sobre base de pedra com
    cortina do time na cornija; dentro, a ave azul de duas cabeças num poleiro, ninho de ossos e restos de gente.
    Ao lado, a casa do tratador, cocho com pedaços de corpos, cerca e placa da pata."""
    I = Iso(3, 92)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    # casa do tratador (fundo, direita)
    tx, ty, r, h = 2.45, 0.7, 0.36, 24
    c = circ(r)
    def house(J):
        drum(J, tx, ty, r + 0.07, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
        cyl_wall(J, tx, ty, r, 4, h, tower_face(wins=[(c * 0.6, 0, 3.0, 11, 'curtain'), (c * 0.82, 6, 1.9, 8, 'watcher')], cornices=(h - 6,), f=f, seed=12))
        ap = crooked_roof(J, tx, ty, r + 0.15, h, h + 25, bend=0.14, k=1.25, team=(0.12, 0.26))
        claw_tip(J, ap)
    OV(house)
    # gaiola
    cx, cy, R, zb, zc, Hd = 1.22, 1.3, 0.92, 7, 34, 20
    base = tower_face(cornices=(zb - 1,), f=f, seed=4, base=1)
    def cage(J):
        def floor(ex, ey, d, x, y):
            if d > 0.92: return GOLD[1]
            q = hsh(x, y, 6)
            return GORE[1] if q > 0.86 else THATCH[3] if q > 0.5 else THATCH[2] if q > 0.2 else THATCH[1]
        ell(J, cx, cy, R + 0.06, zb, floor)
        cyl_wall(J, cx, cy, R + 0.06, 0, zb, base)
        cage_bars(J, cx, cy, R, zb, zc, Hd, True)
    OV(cage)
    X, Y = I.P(cx, cy, zb)
    X, Y = int(X), int(Y)
    def inside(J):
        bone_pile(J, X - 11, Y + 3, n=8, seed=4)
        head(J, X + 11, Y + 3); limb_heap(J, X + 4, Y + 6)
        for i in range(-12, 13): J.px(X + i, Y - 10, WOOD[4] if i % 3 else WOOD[3]); J.px(X + i, Y - 9, WOOD[2])
        for dx in (-9, 9):
            for j in range(10): J.px(X + dx, Y - j, WOOD[3])
    OV(inside)
    OV(lambda J: fate_bird(J, X, Y - 10 + (f % 4 == 2), f))
    def near(J):
        cage_bars(J, cx, cy, R, zb, zc, Hd, False, n=12)
        Cx, Cy = J.P(cx, cy, zb)                                                        # sanefa do time
        rx, ry = (R + 0.07) * 16 * SQ2, (R + 0.07) * 8 * SQ2
        for x in range(int(Cx - rx), int(Cx + rx) + 1):
            nx = (x + 0.5 - Cx) / rx
            if abs(nx) >= 1: continue
            yb = Cy + ry * math.sqrt(1 - nx * nx)
            ln = 4 + (1 if x % 6 in (2, 3) else 0)
            for j in range(-1, ln): J.px(x, yb + j, GOLD[2] if j == -1 else TEAM[1] if x % 6 == 0 or nx > 0.5 else TEAM[2])
    near(I)
    I.outline()
    ap = I.P(cx, cy, zc + Hd)
    OV(lambda J: floating_eye(J, int(ap[0]), int(ap[1]) - 5 + [0, -1, -1, -1, 0, 0, 0, 0][f], f, r=3))
    # cocho, cerca e placa
    def trough(J):
        bx, by = 74, oy + 37
        for j in range(6):
            for i in range(-9, 10): J.px(bx + i, by - j, GOLD[1] if j == 5 and abs(i) > 7 else GORE[2] if j == 5 else AZ[4] if i < 2 else AZ[3])
        limb_heap(J, bx, by - 5)
    OV(trough)
    def fence(J):
        for k in range(9):
            X_, Y_ = J.P(2.78 - k * 0.12, 1.5 + k * 0.17, 0)
            for j in range(9): J.px(X_, Y_ - j, GOLD[1] if j == 8 else AZ[4])
        for z in (3, 6):
            J.line(J.P(2.78, 1.5, z), J.P(2.78 - 0.96, 1.5 + 8 * 0.17, z), AZ[3])
    OV(lambda J: slate_sign(J, 0.12, 2.5, 'paw', f))
    OV(lambda J: impaled(J, 30, oy + 42))
    blood_pool(I, 30, oy + 43, w=4, seed=1)
    blood_pool(I, 74, oy + 38, w=7, seed=2)
    for k in range(3):                                                               # penas caindo
        ph = ((f + k * 2.7) % FR) / FR
        I.px(40 + k * 14 + math.sin(ph * 6 + k) * 3, oy - 14 + ph * 30, CYAN[2]); I.px(41 + k * 14 + math.sin(ph * 6 + k) * 3, oy - 14 + ph * 30, AZ[5])
    sx_, sy_ = I.P(1.5, 1.4)
    I.shadow(sx_, sy_, 46, 20, 0.4)
    return I


# ----------------------------------------------------------------------------- torre
def sentinel_eye(I, x, y, f, r=5):
    """Olho da Torre Sentinela: fica parado no lugar e só a íris desliza de um lado para o outro, sempre em
    passos inteiros de pixel para não deformar."""
    look = [0, 1, 2, 1, 0, -1, -2, -1][f % FR]
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            d = math.hypot(i, j)
            if d > r + 0.3: continue
            c = (236, 228, 214) if i + j < 2 else (200, 190, 180)
            if d > r - 0.8: c = (150, 60, 70)
            elif (i, j) in ((-3, -2), (-4, 1), (3, 2), (4, -1), (-2, 3), (2, -3)): c = (196, 70, 78)
            q = math.hypot(i - look, j)
            if d < r - 0.7:
                if q < 2.5: c = CYAN[2] if i - look + j < -1 else CYAN[1] if i - look + j < 2 else CYAN[0]
                if abs(i - look) <= 1 and abs(j) <= 1: c = NIGHT
            I.px(x + i, y + j, c)
    I.px(x + look - 1, y - 1, (255, 255, 255))


def torre(f):
    """Torre Sentinela: fuste fino de pedra azul, galeria de ouro com corpos pendurados e, no alto, uma câmara
    de vigia aberta: o grande olho fica lá dentro, no escuro, atrás das colunas e debaixo do telhadinho torto,
    varrendo os lados enquanto a luz ciano da câmara pulsa."""
    I = Iso(1, 116)
    OV = lambda draw: HH.overlay(I, draw)
    cx, cy = 0.5, 0.5
    drum(I, cx, cy, 0.42, 0, 5, lambda u, v, s: GOLD[1] if int(v) == 4 else AZ[0] if v < 1 else AZ[lz(s) - 1])
    r, h = 0.3, 46
    c = circ(r)
    cyl_wall(I, cx, cy, r, 5, h, tower_face(wins=[(c * 0.5, 0, 2.8, 10, 'curtain'), (c * 0.34, 16, 1.9, 8, 'light'), (c * 0.64, 26, 1.9, 8, 'watcher')],
                                            cornices=(13, 37), f=f, seed=8))
    flesh_vein(I, lambda u, z: cyl_point(I, cx, cy, r, u, z), c * 0.14, 4, 5, 36, seed=4)
    drum(I, cx, cy, 0.42, h, h + 6, lambda u, v, s: GOLD[2 if s > 0 else 1] if int(v) in (0, 5) else NIGHT if int(u) % 5 in (2, 3) and 1 < v < 4 else AZ[lz(s)])
    # câmara de vigia: fundo escuro, olho, colunas da frente e parapeito; o telhado vem por último, por cima
    zf, zt = h + 6, h + 27
    Cx, Cy = I.P(cx, cy, zf)
    Cx, Cy = int(Cx), int(Cy)
    Rr = 0.36
    ey = Cy - 8
    glow_r = [7.4, 7.8, 8.4, 8.8, 8.8, 8.4, 7.8, 7.4][f % FR]
    rx, ry = Rr * 16 * SQ2, Rr * 8 * SQ2
    for x in range(int(Cx - rx), int(Cx + rx) + 1):
        nx = (x + 0.5 - Cx) / rx
        if abs(nx) >= 1: continue
        yf = int(round(Cy + ry * math.sqrt(1 - nx * nx)))
        for y in range(Cy - (zt - zf), yf + 1):
            d = math.hypot(x - Cx, y - ey)
            I.px(x, y, CYAN[0] if d < glow_r - 1.2 else (30, 78, 112) if d < glow_r else AZ[1] if d < glow_r + 1.6 else NIGHT)
    sentinel_eye(I, Cx, ey, f)
    for dx in (-7, 7):                                                               # colunas da frente
        yb = int(round(Cy + ry * math.sqrt(1 - (dx / rx) ** 2)))
        for j in range(zt - zf + 3):
            for i in (0, 1): I.px(Cx + dx - (1 if dx > 0 else 0) + i, yb - j, GOLD[2] if i == 0 else GOLD[1] if dx < 0 else GOLD[0])
    for x in range(int(Cx - rx), int(Cx + rx) + 1):                                  # parapeito
        nx = (x + 0.5 - Cx) / rx
        if abs(nx) >= 1: continue
        yf = int(round(Cy + ry * math.sqrt(1 - nx * nx)))
        for j in range(3): I.px(x, yf - j, (GOLD[2] if nx < 0.2 else GOLD[1]) if j == 2 else AZ[4] if nx < 0 else AZ[3])
    ap = crooked_roof(I, cx, cy, 0.46, zt, zt + 21, bend=0.1, k=1.25, team=(0.14, 0.34))
    I.outline()
    OV(lambda J: star_tip(J, ap, f))
    for k, dx in enumerate((-9, 9)):
        if k: OV(lambda J: hanging_head(J, Cx + dx - 1, Cy + 6, f, k=2, chain_len=3))
        else: OV(lambda J: hanging_body(J, Cx + dx, Cy + 6, f, k=1, chain_len=2))
    X, Y = I.P(0.5, 0.5, 0)
    blood_pool(I, Cx - 8, int(Y) + 6, w=3, seed=2)
    I.shadow(X + 2, Y + 1, 15, 7, 0.4)
    return I


# ----------------------------------------------------------------------------- templo
def talon(I, pts, w0=2.6):
    """Garra curva de ouro: pontos de controle (curva quadrática), grossa na base, ponta escura e afiada."""
    (ax, ay), (bx, by), (cx, cy) = pts
    n = 60
    for k in range(n + 1):
        t = k / n
        x = (1 - t) ** 2 * ax + 2 * t * (1 - t) * bx + t * t * cx
        y = (1 - t) ** 2 * ay + 2 * t * (1 - t) * by + t * t * cy
        w = max(0.8, w0 * (1 - t) ** 0.6)
        for j in range(-3, 4):
            for i in range(-3, 4):
                if math.hypot(i, j) > w + 0.2: continue
                if t > 0.74: c = STEEL[2] if i < 0 else STEEL[0]
                elif int(t * 22) % 4 == 0: c = GOLD[0]
                else: c = GOLD[2] if i + j < 1 else GOLD[1]
                I.px(x + i, y + j, c)


def templo(f):
    """Templo do Olho: rotunda de dois andares com arcadas acesas, saia de telhado com faixa do time e, no lugar
    do telhado, uma garra de coruja de ouro gigante segurando o Olho de Azkhem; escadaria encharcada de sangue,
    corujas de pedra, cabeças e corpos pendurados nas beiras, velas."""
    I = Iso(2, 112)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy = 0.95, 0.95
    drum(I, cx, cy, 0.95, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
    R, C = 0.74, circ(0.74)
    cyl_wall(I, cx, cy, R, 4, 27, tower_face(wins=[(C * t, 3, 2.4, 14, kd) for t, kd in ((0.1, 'light'), (0.24, 'watcher'), (0.38, 'light'), (0.62, 'light'), (0.76, 'watcher'), (0.9, 'light'))] +
                                                 [(C * 0.5, 0, 3.4, 16, 'curtain')], cornices=(20,), f=f, seed=1))
    frustum(I, cx, cy, R + 0.13, 0.46, 27, 35, skirt())
    r2, c2 = 0.44, circ(0.44)
    cyl_wall(I, cx, cy, r2, 35, 50, tower_face(wins=[(c2 * t, 2, 2.0, 10, 'light' if k % 2 else 'dark') for k, t in enumerate((0.15, 0.38, 0.62, 0.85))], cornices=(13,), f=f, seed=2, base=1))
    frustum(I, cx, cy, r2 + 0.1, 0.16, 50, 57, skirt(team=None, rib=7))
    I.outline()
    X, Y = I.P(cx, cy, 0)
    X, Y = int(X), int(Y)
    my = Y - 74
    def claws_back(J):
        for j in range(9):
            for i in range(-3, 4):
                if abs(i) <= 2 + (j in (0, 4, 8)): J.px(X + i, my + 11 + j, GOLD[0] if j in (0, 4, 8) else GOLD[2] if i < 0 else GOLD[1])
        talon(J, ((X - 2, my + 12), (X - 25, my - 4), (X - 4, my - 14)))
        talon(J, ((X + 2, my + 12), (X + 25, my - 4), (X + 4, my - 14)))
    OV(claws_back)
    OV(lambda J: orb(J, X, my - 2 + [0, 0, 0, -1, -1, -1, 0, 0][f], f, r=7))
    OV(lambda J: talon(J, ((X, my + 13), (X + 1, my + 9), (X - 1, my + 3)), w0=2.0))
    for k, (u, body) in enumerate(((0.1, True), (0.3, False), (0.72, False), (0.92, True))):
        hx, hy = cyl_point(I, cx, cy, R + 0.12, circ(R + 0.12) * u, 27)
        if body: OV(lambda J: hanging_body(J, int(hx), int(hy) + 1, f, k=k, chain_len=1))
        else: OV(lambda J: hanging_head(J, int(hx), int(hy) + 1, f, k=k, chain_len=1))
    by = Y + int(R * 8 * SQ2) - 5
    OV(lambda J: steps(J, X, 5, by, by + 12, 5, 8))
    for k, dx in enumerate((-18, 18)): OV(lambda J: owl_statue(J, X + dx, oy + 28, f, k=k * 2))
    for k, dx in enumerate((-11, 11)): OV(lambda J: candle(J, X + dx, oy + 30, f, k=k, h=5))
    blood_pool(I, X, by + 14, w=5, seed=4)
    for k in range(4):                                                               # preces subindo até o olho
        ph = ((f + k * 2) % FR) / FR
        I.px(X - 9 + k * 6 + math.sin(ph * 6 + k) * 2, my + 12 - ph * 12, CYAN[3] if ph < 0.5 else CYAN[1])
    sx_, sy_ = I.P(1.02, 1.02)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


# ----------------------------------------------------------------------------- ferraria
def blue_fire(I, x, y, f, w=4, h=12, seed=0):
    for i in range(-w, w + 1):
        base = h * (1 - (abs(i) / (w + 0.8)) ** 2)
        tip = base * (0.65 + 0.5 * hsh(i * 7 + seed, f % FR))
        for j in range(int(tip + 0.5)):
            r = max(abs(i) / (w + 0.5), j / max(tip, 1))
            c = CFIRE[0] if r > 0.82 else CFIRE[1] if r > 0.55 else CFIRE[2] if r > 0.28 else CFIRE[3]
            I.px(x + i + int(round(math.sin(f * math.pi / 4 + j * 0.6 + seed) * j / h * 1.3)), y - j, c)


def rune_anvil(I, x, y, f):
    """Bigorna de ferro num toco azul, com uma lâmina rúnica ciano e o martelo que bate sozinho."""
    for j in range(5):
        for i in range(-4, 5): I.px(x + i, y - j, AZ[4] if i < 0 else AZ[2])
    for i in range(-4, 5): I.px(x + i, y - 5, GOLD[1])
    stamp(I, x, y - 6, ["..LLLLLLLL..", "HMMMMMMMMMM.", ".HMMMMMMMM..", "....DDDD...."],
          {'L': STEEL[1], 'M': STEEL[0], 'H': STEEL[0], 'D': (46, 50, 74)})
    for i in range(-6, 6): I.px(x + i, y - 10, CYAN[3] if (i + f) % 5 == 0 else CYAN[2] if f % 4 < 2 else CYAN[1])
    up = [6, 8, 9, 7, 0, 1, 3, 5][f % FR]
    for i in range(-2, 3):
        for j in range(3): I.px(x + 1 + i, y - 12 - up - j, STEEL[2] if j == 2 else STEEL[1])
    for j in range(4): I.px(x + 4 + j, y - 13 - up - j // 2, GOLD[1])
    if up == 0:
        for k in range(5): I.px(x - 6 + k * 3, y - 13 - (k * 5) % 4, CYAN[3])


def blood_quench(I, x, y, f):
    """Condenado de joelhos com a lâmina em brasa azul atravessada: a têmpera é no sangue."""
    stamp(I, x, y, ["...hhh..", "..hFFF..", "..hFdF..", "...mF...", ".aTTTTa.", ".aTTTTa.", ".aTTTTa.", ".aTTTTa.", "..aaaT..",
                    ".LLLLLL.", "LLLLLLL.", "ff...LL."],
          {'h': HAIR, 'F': CORPSE[4], 'd': NIGHT, 'm': GORE[2], 'a': CORPSE[2], 'T': CORPSE[4], 'L': CORPSE[3], 'f': CORPSE[2]})
    for t in range(-9, 10):                                                          # espada atravessada
        yy = y - 6 - (t // 5)
        if -2 <= t <= 2: continue
        c = GOLD[2] if t < -7 else GORE[3] if t in (3, 4) else (CYAN[3] if (t + f) % 4 == 0 else CYAN[2]) if t > 0 else STEEL[2]
        I.px(x + t, yy, c); I.px(x + t, yy + 1, GOLD[1] if t < -7 else GORE[2] if t in (3, 4) else CYAN[0] if t > 0 else STEEL[1])
    for j in (-2, -1, 2, 3): I.px(x - 7, y - 4 + j, GOLD[2])
    for j in range(5): I.px(x + 2, y - 6 + j, GORE[3] if j < 4 else GORE[2]); I.px(x - 2, y - 4 + j // 2, GORE[2])
    I.px(x + 1, y - 7, GORE[3]); I.px(x + 1, y - 4, GORE[2])
    ph = (f % FR) / FR
    for k in range(2): blend(I, x + 7 + k, y - 9 - ph * 8 - k * 2, (190, 220, 236), 0.7 * (1 - ph))


def ferraria(f):
    """Forja do Conclave: casa redonda baixa com uma fornalha em ogiva de fogo azul e chaminé alta e torta com
    aros de ouro cuspindo faíscas ciano; bigorna com lâmina rúnica e martelo encantado que bate sozinho,
    condenado servindo de têmpera para a espada, cabeças na beira e placa da bigorna."""
    I = Iso(2, 104)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy, R = 0.98, 0.82, 0.66
    C = circ(R)
    # chaminé torta atrás
    z0, z1 = 18, 70
    def chimney(J):
        for st in range((z1 - z0) * 2 + 1):
            h = st / ((z1 - z0) * 2)
            z = z0 + (z1 - z0) * h
            off = 0.16 * math.sin(h * 5.2)
            r = 0.26 - 0.08 * h
            Cx, Cy = J.P(cx + 0.18 + off, cy - 0.3 - off, z)
            rx, ry = r * 16 * SQ2, r * 8 * SQ2
            band = int(z) % 13 in (0, 1) or h > 0.97
            for x in range(int(Cx - rx), int(Cx + rx) + 1):
                nx = (x + 0.5 - Cx) / rx
                if abs(nx) > 1: continue
                s = -nx
                c = (GOLD[2] if s > -0.2 else GOLD[1]) if band else AZ[lz(s)] if int(z) % 4 else AZ[lz(s) - 2]
                yb = Cy + ry * math.sqrt(1 - nx * nx)
                J.px(x, yb, c)
        Cx, Cy = J.P(cx + 0.18 + 0.16 * math.sin(5.2), cy - 0.3 - 0.16 * math.sin(5.2), z1)
        for i in range(-3, 4):
            for j in (-1, 0, 1):
                if abs(i) + abs(j) * 2 < 5: J.px(Cx + i, Cy + j, CFIRE[2] if abs(i) < 2 else CFIRE[1])
    OV(chimney)
    chx, chy = I.P(cx + 0.18 + 0.16 * math.sin(5.2), cy - 0.3 - 0.16 * math.sin(5.2), z1)
    def house(J):
        drum(J, cx, cy, R + 0.08, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1])
        base = tower_face(wins=[(C * 0.12, 5, 2.0, 9, 'watcher'), (C * 0.86, 5, 2.2, 9, 'light')], cornices=(20,), f=f, seed=2)
        def face(u, v, s):
            o = ogive(u - C * 0.48, v, 8.5, 19)
            if o == 'rim': return GOLD[2] if s > -0.3 else GOLD[1]
            if o == 'in':
                o2 = ogive(u - C * 0.48, v, 6.8, 16.5)
                if o2 == 'rim' or not o2: return AZ[5] if int(u + v) % 4 else AZ[3]
                return CFIRE[0] if v > 10 or hsh(int(u), int(v), f % FR) > 0.6 else (24, 50, 100)
            return base(u, v, s)
        cyl_wall(J, cx, cy, R, 4, 25, face)
        fx, fy = cyl_point(J, cx, cy, R, C * 0.48, 4)
        for i in range(-5, 6): J.px(fx + i, fy, CFIRE[3] if (i + f) % 3 else CFIRE[1])
        blue_fire(J, int(fx), int(fy) - 1, f, w=5, h=13, seed=3)
        sk = [(236, 222, 186), (150, 128, 98)]                                        # crânio no meio do fogo
        stamp(J, int(fx) - 1, int(fy) - 1, [".SSS.", "SdSdS", "SSsSS", ".SSS."], {'S': sk[0], 's': sk[1], 'd': NIGHT})
        frustum(J, cx, cy, R + 0.14, 0.2, 25, 37, skirt(team=(0.16, 0.34)))
        ell(J, cx, cy, 0.2, 37, lambda ex, ey, d, x, y: GOLD[1] if d > 0.6 else AZ[3])
    OV(house)
    for k, u in enumerate((0.2, 0.8)):
        hx, hy = cyl_point(I, cx, cy, R + 0.13, circ(R + 0.13) * u, 25)
        if k: OV(lambda J: hanging_body(J, int(hx), int(hy) + 1, f, k=k, chain_len=1))
        else: OV(lambda J: hanging_head(J, int(hx), int(hy) + 1, f, k=k, chain_len=2))
    OV(lambda J: rune_anvil(J, 20, oy + 30, f))
    OV(lambda J: blood_quench(J, 39, oy + 32, f))
    OV(lambda J: slate_sign(J, 2.02, 1.12, 'anvil', f, z=13))
    blood_pool(I, 39, oy + 31, w=6, seed=2)
    for k in range(6):                                                               # faíscas e fumaça
        ph = ((f + k * 1.5) % FR) / FR
        I.px(chx + math.sin(ph * 7 + k * 2) * (2 + ph * 4), chy - 2 - ph * 20, CYAN[3] if ph < 0.35 else CYAN[2] if ph < 0.7 else CYAN[0])
    old = V2.SMOKE; V2.SMOKE = [(86, 98, 140), (58, 66, 104)]
    smoke(I, chx, chy - 4, f, n=3, rise=18, drift=5, size=2.4)
    V2.SMOKE = old
    sx_, sy_ = I.P(1.05, 1.0)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- biblioteca
TOMES = [(150, 44, 52), (58, 128, 120), (196, 150, 60), (112, 66, 140), (214, 196, 160), (64, 96, 176), (160, 92, 60)]


def shelf_face(u, v, s, f=0):
    """Estantes curvas cheias de livros coloridos, vistas por dentro da torre."""
    row = int(v) // 8
    dv = int(v) % 8
    if int(v) % 8 == 7 or dv == 0: return WOOD[4] if dv == 0 else WOOD[2]
    if int(u) % 15 == 0: return WOOD[3]
    b = int(u) // 2
    hgt = 4 + int(hsh(b, row) * 3)
    if dv > hgt: return NIGHT
    if hsh(b, row, 9) > 0.93: return BONE[3] if dv in (2, 3) else NIGHT                 # crânio entre os livros
    c = TOMES[int(hsh(b, row, 3) * len(TOMES)) % len(TOMES)]
    if dv == hgt - 1 and hsh(b, row, 4) > 0.5: return GOLD[2]
    return c if int(u) % 2 == 0 else tuple(int(q * 0.72) for q in c)


OPENBOOK = [["ll.....rr", "lllK.Krrr", ".lllKrrr.", "..CCCCC.."],
            ["..ll.rr..", ".lllKrrr.", ".lllKrrr.", "..CCCCC.."]]


def flying_book(I, x, y, f, k=0):
    """Livro aberto voando, batendo as páginas como asas."""
    rows = OPENBOOK[((f + k) // 2) % 2]
    stamp(I, x, y, rows, {'l': (236, 224, 190), 'r': (206, 190, 154), 'K': GORE[2], 'C': TOMES[k % len(TOMES)]})


def chained_scribe(I, x, y, f):
    """Escriba acorrentado ao púlpito, com o crânio aberto e o cérebro à mostra, copiando um grimório de pele."""
    stamp(I, x, y, [".bBb...", "bBbBb..", "hFFFh..", ".FdF...", "cTTTaa.", "cTTTc.a", "cTcTc..", "cccCc..", "cCccCc.", "ccCcccc"],
          {'b': GUTS[3], 'B': GUTS[1], 'h': GORE[2], 'F': CORPSE[4], 'd': NIGHT, 'T': (70, 60, 96), 'a': CORPSE[3],
           'c': (70, 60, 96), 'C': (44, 38, 62)})
    for j in range(8):                                                               # púlpito
        for i in range(-2, 3): I.px(x + 8 + i, y - j, WOOD[3] if i < 1 else WOOD[2])
    stamp(I, x + 8, y - 8, ["SSSpppp", "SdSpRpp", "SmSpppp"], {'S': SKIN[3], 'd': HOLE, 'm': GORE[1], 'p': (236, 224, 190), 'R': GORE[2]})
    for i in range(5): I.px(x - 3 - i, y - 1 + i % 2, GOLD[1])


def biblioteca(f):
    """Biblioteca do Conclave: torre larga com um portal em ogiva da altura de três andares, por onde se veem as
    estantes curvas cheias de livros; cúpula índigo com nervuras de ouro e esfera armilar girando; livros
    abertos voando em volta; um escriba com o cérebro à mostra, cubas com cérebros e peles secando para virar página."""
    I = Iso(2, 112)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy, R, H = 1.0, 0.92, 0.74, 47
    C = circ(R)
    drum(I, cx, cy, R + 0.1, 0, 4, lambda u, v, s: GOLD[1] if int(v) == 3 else AZ[0] if v < 1 else AZ[lz(s) - 1],
         top=lambda ex, ey, d, x, y: GOLD[1] if d > 0.9 else (122, 36, 46) if abs(ex) < 0.3 else AZ[3])
    # parede de trás com estantes: usa o chão recuado para as prateleiras encherem o portal
    Cx, Cy = I.P(cx, cy, 4)
    rx, ry = (R - 0.04) * 16 * SQ2, (R - 0.04) * 8 * SQ2
    for x in range(int(Cx - rx), int(Cx + rx) + 1):
        nx = (x + 0.5 - Cx) / rx
        if abs(nx) >= 1: continue
        u = (math.pi - math.acos(nx)) * R * 17.9
        yb = Cy - ry * math.sqrt(1 - nx * nx) * 0.35
        for v in range(H - 2): I.px(x, int(yb) - v, shelf_face(u, v, 0, f))
    base = tower_face(wins=[(C * 0.09, 12, 1.8, 9, 'watcher'), (C * 0.91, 12, 1.8, 9, 'light'), (C * 0.09, 27, 1.8, 9, 'light'), (C * 0.91, 27, 1.8, 9, 'watcher')],
                      cornices=(H - 6,), f=f, seed=3)
    def face(u, v, s):
        o = ogive(u - C * 0.5, v, 13.5, 39)
        if o == 'rim': return GOLD[2] if s > -0.2 else GOLD[1]
        if o == 'in': return None
        o = ogive(u - C * 0.5, v, 15, 41)
        if o: return CYAN[1] if int(v + f) % 7 == 0 else AZ[5]
        return base(u, v, s)
    cyl_wall(I, cx, cy, R, 4, H, face)
    ell(I, cx, cy, R + 0.1, H, lambda ex, ey, d, x, y: GOLD[1])
    cyl_wall(I, cx, cy, R + 0.1, H - 1, H + 5, lambda u, v, s: (GOLD[2] if s > 0 else GOLD[1]) if int(v) in (0, 5) else TEAM[2] if s > 0.1 else TEAM[1] if s > -0.6 else TEAM[0])
    def dfn(u, h, nx):
        if abs(((u + 4.5) % 9) - 4.5) < 0.6 and h < 0.93: return GOLD[1] if nx < 0.3 else GOLD[0]
        lit = 3 if nx < -0.3 else 2 if nx < 0.45 else 1
        return AZ[lit - 1] if (int(u) + int(h * 9) * 2) % 5 == 0 else AZ[lit]
    ap = dome(I, cx, cy, R + 0.04, H + 5, 19, dfn)
    I.outline()
    X, top = int(ap[0]), int(ap[1])
    def sphere(J):                                                                   # esfera armilar
        for j in range(5): J.px(X, top - j, GOLD[2]); J.px(X + 1, top - j, GOLD[1])
        gy = top - 12
        for a in range(64):
            t = 2 * math.pi * a / 64
            J.px(X + math.cos(t) * 7, gy + math.sin(t) * 7, GOLD[2] if math.cos(t) < 0.2 else GOLD[1])
            w = math.cos(f * math.pi / FR)
            J.px(X + math.cos(t) * 7 * w, gy + math.sin(t) * 7, GOLD[1])
            J.px(X + math.cos(t) * 7, gy + math.sin(t) * 2.5, GOLD[2])
        for j in (-1, 0, 1):
            for i in (-1, 0, 1): J.px(X + i, gy + j, CYAN[3] if (i, j) == (0, 0) else CYAN[2])
    OV(sphere)
    fx, fy = int(Cx), int(Cy)
    OV(lambda J: chained_scribe(J, fx - 4, fy + 5, f))
    for k in range(3):                                                               # livros voando
        a = 2 * math.pi * (k / 3 + f / FR / 3)
        bx, by = X + math.cos(a) * 25, oy - 42 + math.sin(a) * 9
        if math.sin(a) > -0.3 or abs(math.cos(a)) > 0.75: OV(lambda J: flying_book(J, int(bx), int(by), f, k=k))
    for k, dx in enumerate((-22, -27)): OV(lambda J: brain_jar(J, 32 + dx, oy + 25 - k * 3, f, k))
    def drying(J):                                                                   # peles secando para virar página
        for dx in (0, 13):
            for j in range(17): J.px(48 + dx, oy + 30 - j - dx // 3, GOLD[1] if j == 16 else WOOD[3])
        J.line((48, oy + 15), (61, oy + 11), WOOD[4])
        stamp(J, 55, oy + 25, FLAYED, flayed_col(True))
    OV(drying)
    OV(lambda J: slate_sign(J, 0.42, 1.98, 'book', f, z=13))
    for k in range(4):                                                               # letras saindo dos livros
        ph = ((f + k * 2) % FR) / FR
        I.px(fx - 6 + k * 4 + math.sin(ph * 6 + k) * 2, fy - 6 - ph * 26, CYAN[3] if ph < 0.5 else CYAN[2])
    blood_pool(I, 55, oy + 28, w=3, seed=1)
    sx_, sy_ = I.P(1.02, 1.0)
    I.shadow(sx_, sy_, 31, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- altar
def portal(I, x, y, f, R=18, r=13):
    """Portal dos Sussurros: anel de pedra azul em pé, chaves de ouro com runas, redemoinho ciano e roxo e mãos
    saindo lá de dentro. (x, y) = centro."""
    for j in range(-R, R + 1):
        for i in range(-R, R + 1):
            d = math.hypot(i, j)
            if d > R + 0.2: continue
            a = math.atan2(j, i)
            if d > r:
                seg = (a / (2 * math.pi) * 14) % 1
                if d > R - 1 or d < r + 1: c = GOLD[2] if i + j < 4 else GOLD[1]
                elif seg < 0.1: c = AZ[1]
                else: c = AZ[4] if i + j < -6 else AZ[3] if i + j < 12 else AZ[2]
                if abs(d - (R + r) / 2) < 0.9 and 0.35 < seg < 0.7:
                    c = CYAN[3] if (int((a + math.pi) / (2 * math.pi) * 14) + f) % 4 == 0 else CYAN[1]
            else:
                sp = (a * 3 / (2 * math.pi) + d / 6.5 - f / FR * 1.0) % 1
                c = DARK[2] if sp < 0.25 else DARK[1] if sp < 0.5 else CYAN[1] if sp < 0.68 else CYAN[2] if sp < 0.78 else DARK[0]
                if d < 3: c = CYAN[3]
                elif d < 4.5: c = CYAN[2]
            I.px(x + i, y + j, c)


def reaching_hand(I, x, y, d, f, k=0):
    """Mão comprida e escura saindo do portal."""
    ext = [0, 0, 1, 2, 2, 2, 1, 0][(f + k) % FR]
    n = 6 + ext
    for t in range(n):
        px, py = x + d * t, y + t * 0.6
        I.px(px, py, (150, 136, 196)); I.px(px, py + 1, (98, 84, 146)); I.px(px, py + 2, (40, 30, 70))
    hx, hy = x + d * n, y + n * 0.6
    for dy in (-2, 0, 2): I.px(hx + d, hy + dy, (196, 184, 226)); I.px(hx + 2 * d, hy + dy + (dy > 0), (196, 184, 226))
    I.px(hx, hy - 1, (174, 160, 212)); I.px(hx, hy, (174, 160, 212)); I.px(hx, hy + 1, (120, 104, 168))


def altar(f):
    """Altar dos Sussurros: portal redondo de pedra em pé sobre um estrado em degraus, com redemoinho de magia e
    mãos que saem de dentro; na frente, a laje com o sacrificado aberto, o sangue subindo para o portal; dois
    obeliscos rúnicos com cabeças penduradas, flâmulas do time, velas e crânios."""
    I = Iso(2, 108)
    OV = lambda draw: HH.overlay(I, draw)
    oy = I.oy
    cx, cy = 1.0, 1.0
    st = lambda u, v, s: (GOLD[2] if s > 0 else GOLD[1]) if int(v) == 4 else AZ[0] if v < 1 else GORE[2] if abs(u - circ(0.9) / 2) < 2.5 and hsh(int(u), int(v)) > 0.2 else blue_stone(u, v, s, 2)
    def slab_top(ex, ey, d, x, y):
        if d > 0.93: return AZ[5]
        if abs(ex) < 0.09 and ey > 0: return GORE[2]
        return DARK[1] if 0.66 < d < 0.72 else DARK[2] if 0.5 < d < 0.6 and (x + y + f) % 5 == 0 else AZ[3] if hsh(x // 4, y // 2) > 0.25 else AZ[2]
    drum(I, cx, cy, 0.92, 0, 5, st, top=slab_top)
    drum(I, cx - 0.12, cy - 0.12, 0.6, 5, 10, st, top=slab_top)
    I.outline()
    X, Y = I.P(cx, cy, 0)
    X, Y = int(X), int(Y)
    py = Y - 10 - 22
    def ring(J):
        for dx in (-11, 11):                                                         # pés do anel
            for j in range(13):
                for i in range(-3, 4): J.px(X + dx + i, Y - 8 - j, GOLD[1] if j == 12 else AZ[4] if i < 0 else AZ[2])
        portal(J, X, py, f)
    OV(ring)
    for k, (hx, hy, d) in enumerate(((X - 4, py - 3, -1), (X + 5, py + 1, 1), (X + 2, py - 8, 1))): OV(lambda J: reaching_hand(J, hx, hy, d, f, k=k * 3))
    OV(lambda J: floating_eye(J, X, py - 22 + [0, -1, -1, -1, 0, 0, 0, 0][f], f, r=3))
    for k, dx in enumerate((-24, 23)):                                               # obeliscos
        def obelisk(J):
            for j in range(34):
                w = 3 if j < 3 else 2.6 - j * 0.035
                lean = (1 if k == 0 else -1) * j * 0.07
                for i in range(-3, 4):
                    if abs(i) > w: continue
                    c = AZ[4] if i < 0 else AZ[3] if i == 0 else AZ[2]
                    if j in (3, 30): c = GOLD[2] if i < 1 else GOLD[1]
                    if i == 0 and 5 < j < 28 and j % 4 < 2: c = CYAN[3] if (j // 4 + f) % 4 == 0 else CYAN[1]
                    J.px(X + dx + i + lean, oy + 20 - j, c)
        OV(obelisk)
        tipx = X + dx + (2 if k == 0 else -2)
        az_pennant(I, tipx, oy + 20 - 33, f, h=8, k=k * 2)
        OV(lambda J: hanging_head(J, X + dx + (5 if k == 0 else -5), oy - 8, f, k=k, chain_len=3))
    # laje com o sacrificado
    def slab(J):
        bx, by = X, Y + 7
        for j in range(8):
            for i in range(-11, 12):
                c = GOLD[2] if j == 7 else AZ[5] if j == 6 else AZ[4] if i < 3 else AZ[3]
                if j < 6 and i in (-11, 11, -4, 4): c = GOLD[1]
                if j < 6 and hsh(i, 7) > 0.66 and j > 6 - 6 * hsh(i, 8): c = GORE[2]
                J.px(bx + i, by - j, c)
        stamp(J, bx, by - 8, ["............f.f..", "hFF.TTGGTT..L.L..", "hFdFTTGgGTTLLLLL.", "hhFFTTGGTTTLLLLLf"],
              {'h': HAIR, 'F': CORPSE[4], 'd': NIGHT, 'T': CORPSE[4], 'G': GORE[3], 'g': GUTS[3], 'L': CORPSE[3], 'f': CORPSE[2]})
        for j in range(6): J.px(bx - 5, by - 8 + j, CORPSE[3])
    OV(slab)
    for k, (dx, dy) in enumerate(((-19, 25), (-13, 29), (13, 29), (19, 25))): OV(lambda J: candle(J, X + dx, oy + dy, f, k=k, h=4 + k % 2))
    for k, dx in enumerate((-8, 8)): OV(lambda J: skull(J, X + dx, oy + 31, 5))
    for k in range(7):                                                               # sangue subindo para o portal
        ph = ((f + k * 1.15) % FR) / FR
        I.px(X - 1 + math.sin(ph * 5 + k * 2) * (4 - 3 * ph), Y - 4 - ph * 24, GORE[3] if k % 3 else GORE[4])
    blood_pool(I, X, oy + 28, w=6, seed=2)
    sx_, sy_ = I.P(1.02, 1.02)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


TRIBAL = {'centro': (centro, 3), 'casa': (BD.casa_azkhem, 2), 'serraria': (serraria, 2),
          'mineracao': (mineracao, 2), 'moinho': (moinho, 2), 'quartel': (quartel, 3)}
CHEF = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3), 'torre': (torre, 1), 'templo': (templo, 2),
        'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2), 'altar': (altar, 2)}
ALL = dict(TRIBAL, **CHEF)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_azkhem_{k}.png')
        print(k, im.size)
