"""Prédios de Vastrak, o Deus da Carnificina: a CIDADE-ARENA (escolhida pelo usuário em 11/12/2026, porque o
visual de ferro negro, latão e chifres ficou parecido demais com o Caos Indivisível).
Arenito vermelho em fiadas sobre um alicerce de ossos e crânios (a cidade erguida sobre as vítimas), muros
curvos, arcos em forma de boca com dentes de osso, arquibancadas com uma plateia de crânios, areia
manchada de sangue, jaulas e grades, toldos de pele esfolada costurada com listra do time, mastros com
flâmulas do time e crânios de cavalo no lugar de chifres (os demônios de Vastrak têm pernas de cavalo).
Nada de chifres, ferro negro ou latão: isso é do Caos Indivisível.
Uso: python bld_demonios_vastrak.py SAIDA [centro casa ...]  -> SAIDA/bld_vastrak_<tipo>.png"""
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from bld_demonios_horda import *
import bld_demonios_horda as HH
import bld_chefatura4 as C4
import bld_v2 as V2
from bld_all import sack

SQ2 = math.sqrt(2)
RS = [(46, 18, 20), (80, 32, 28), (116, 50, 38), (152, 72, 50), (186, 100, 66), (216, 134, 92)]   # arenito vermelho
SANDA = [(128, 96, 66), (160, 126, 88), (190, 156, 110), (216, 186, 138)]                         # areia da arena
HIDEP = [(96, 52, 44), (140, 86, 68), (182, 124, 98), (214, 164, 130)]                            # pele esfolada
DARKIN = (24, 9, 12)
VFIRE = [(90, 10, 14), (150, 20, 24), (210, 40, 32), (245, 110, 70), (255, 200, 150)]            # fogo de sangue
VPAL = [VFIRE[1], VFIRE[2], VFIRE[3], VFIRE[4]]
RED_EYE = (236, 34, 30)
INK = (48, 22, 22)
PAINT = {'S': INK, 'G': BLOOD[2], 'W': INK, 'R': INK, 'T': BLOOD[2], 'B': INK, 'K': BLOOD[2]}
VSMOKE = [(96, 70, 72), (70, 50, 56), (48, 34, 42)]
LEGS = [WOOD[1], WOOD[2], WOOD[3]]


def rtick(f, k=0):
    return [VFIRE[4], VFIRE[3], VFIRE[4], VFIRE[3], VFIRE[3], VFIRE[2], VFIRE[3], VFIRE[4]][(f + k) % FR]


def red_fire(I, x, y, f, w=3, h=9, seed=0):
    old = C4.FIRE
    C4.FIRE = VFIRE
    fire2(I, x, y, f, w=w, h=h, seed=seed)
    C4.FIRE = old


def brazier(I, tx, ty, f, seed=0):
    return iron_bowl_fire(I, tx, ty, f, pal=VPAL, seed=seed, legs=LEGS)


def dark_smoke(I, x, y, f, **kw):
    old = V2.SMOKE
    V2.SMOKE = VSMOKE
    smoke(I, x, y, f, **kw)
    V2.SMOKE = old


# ----------------------------------------------------------------------------- texturas
def lv(s):
    """Índice de luz do arenito: face da esquerda clara, da direita escura."""
    return 4 if s > 0.35 else 3 if s > -0.3 else 2


def stone(u, v, s, seed=0):
    """Arenito vermelho em fiadas: blocos 7x4 desencontrados."""
    base = lv(s)
    row = int(v // 4)
    uu = u + (row % 2) * 3.5
    if int(v) % 4 == 3 or int(uu) % 7 == 0: return RS[base - 1]
    h = hsh(int(uu // 7) + seed * 13, row)
    if h > 0.84: return RS[base - 1]
    if h < 0.1: return RS[min(5, base + 1)]
    return RS[base]


def bone_course(u, v, s):
    """Alicerce de ossos e crânios socados na argamassa (3 fiadas de altura)."""
    k = int(u) % 6
    vi = int(v)
    if k in (1, 2, 3):
        if vi == 2: return BONE[3] if s > -0.3 else BONE[2]
        if vi == 1: return DARKIN if k != 2 else (BONE[2] if s > -0.3 else BONE[1])
        if vi == 0: return BONE[2] if s > -0.3 else BONE[1]
    if hsh(int(u), vi + 5) > 0.45: return BONE[2] if s > 0.3 else BONE[1]
    return RS[1]


def arch_at(u, v, period, ow, oh, v0, u0=0.0):
    """Arco pontudo em forma de boca: devolve (parte, du, dv, k) com parte 'in', 'tooth' ou 'rim'."""
    k = math.floor((u - u0) / period)
    du = u - (u0 + (k + 0.5) * period)
    dv = v - v0
    hw = ow / 2
    if dv < 0: return None
    rh = oh - hw
    top_in = rh + (hw - abs(du))
    if abs(du) < hw and dv < top_in:
        if dv >= top_in - 1.5 and int(math.floor(du + hw)) % 2 == 0: return ('tooth', du, dv, k)
        return ('in', du, dv, k)
    if abs(du) < hw + 1 and dv < rh + (hw + 1 - abs(du)) + 0.2: return ('rim', du, dv, k)
    return None


def arch_fill(kind, du, dv, ow, oh, k, f):
    if kind == 'cage':
        if hsh(k, 3) > 0.4 and (f + k * 3) % FR != 5 and int(dv) == oh - ow // 2 - 3 and 0.4 < abs(du) < 1.6:
            return RED_EYE
        if int(math.floor(du + ow / 2)) % 2 == 1: return IRONG[3]
        return DARKIN
    if kind == 'fire':
        t = dv / oh
        return rtick(f, k) if t < 0.18 else VFIRE[2] if t < 0.4 else VFIRE[1] if t < 0.65 else DARKIN
    if kind == 'door':
        if int(dv) % 4 == 2: return IRONG[3]
        return WOOD[3] if int(math.floor(du)) % 2 else WOOD[2]
    if kind == 'team':
        if dv < 1.5 and int(math.floor(du)) % 2: return DARKIN
        return TEAM[2] if du < 0.3 else TEAM[1]
    if kind == 'throne':
        if abs(du) < 1.6 and 1 <= dv < 8:
            if dv >= 7: return BONE[3]
            return CRIM[3] if du < 0 else CRIM[2]
        if abs(du) < 2.6 and 1 <= dv < 4: return CRIM[2]
        if int(dv) == 5 and 2.0 <= abs(du) < 3.0: return RED_EYE
        return DARKIN
    if kind == 'beast':
        if int(math.floor(du + ow / 2)) % 3 == 1: return IRONG[3]
        if (f + k * 3) % FR != 5 and int(dv) == 5 and (-2.6 < du < -1.6 or -0.9 < du < 0.1): return RED_EYE
        if dv < 4.5 and abs(du + 0.5) < 3.4 and dv < 4.5 - abs(du + 0.5) * 0.4: return CRIM[2] if dv < 2 else CRIM[1]
        return DARKIN
    if kind == 'burnt': return burnt_shelf(du, dv, ow, oh, k, f)
    if kind == 'shelf':
        if int(dv) % 4 == 0: return WOOD[2]
        spine = int(math.floor(du + ow / 2)) + (int(dv) // 4) * 3
        return BOOKC[spine % len(BOOKC)]
    return DARKIN


def arena_face(tiers, period=8, cornices=(), base=3, f=0, seed=0, u0=0.0):
    """Face de muro de arena: alicerce de ossos, fiadas de arenito, cornijas claras com sangue escorrendo
    e fileiras de arcos-boca. tiers = [(v0, oh, ow, tipo)], tipo pode ser função k -> tipo (None = sem arco)."""
    def fn(u, v, s):
        for (v0, oh, ow, kind) in tiers:
            a = arch_at(u, v, period, ow, oh, v0, u0)
            if a:
                part, du, dv, k = a
                kd = kind(k) if callable(kind) else kind
                if kd is None: break
                if part == 'rim': return RS[min(5, lv(s) + 1)]
                if part == 'tooth': return BONE[3] if s > -0.3 else BONE[2]
                return arch_fill(kd, du, dv, ow, oh, k, f)
        vi = int(v)
        for vc in cornices:
            if vi == vc: return RS[min(5, lv(s) + 1)]
            if vi == vc - 1: return RS[lv(s) - 2]
            if vc - 6 < v < vc - 1 and hsh(int(u), vc) > 0.88 and v > vc - 2 - 5 * hsh(int(u), vc + 1):
                return BLOOD[2] if v > vc - 3 else BLOOD[1]
        if v < base: return bone_course(u, v, s)
        return stone(u, v, s, seed)
    return fn


def boxf(face, s):
    return lambda u, v, x, y: face(u, v, s)


def hide_roof(lit, stripe=(0.55, 0.7)):
    """Toldo de pele esfolada costurada, com uma listra do time e manchas de sangue."""
    def fn(x, y, uv):
        u, v = uv
        if v > 0.92: return HIDEP[1]
        if stripe and stripe[0] < v < stripe[1]: return TEAM[2] if lit else TEAM[1]
        if int(u) % 7 == 0: return HIDEP[0] if int(v * 24) % 2 else HIDEP[2 if lit else 1]
        if hsh(int(u / 3), int(v * 9)) > 0.93: return BLOOD[1]
        return HIDEP[3 if lit else 2] if hsh(int(u / 7), int(v * 5)) > 0.25 else HIDEP[2 if lit else 1]
    return fn


# ----------------------------------------------------------------------------- formas curvas
def ell(I, cx, cy, r, z, fn, near_only=False, r_in=0.0):
    """Disco (elipse no chão) de raio r na altura z; fn(ex, ey, d, x, y)."""
    Cx, Cy = I.P(cx, cy, z)
    rx, ry = r * 16 * SQ2, r * 8 * SQ2
    k_in = (r_in / r) ** 2 if r_in else 0
    for y in range(int(Cy - ry) - 1, int(Cy + ry) + 2):
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            ex, ey = (x + 0.5 - Cx) / rx, (y + 0.5 - Cy) / ry
            d = ex * ex + ey * ey
            if d > 1 or d < k_in: continue
            if near_only and ey < 0: continue
            c = fn(ex, ey, d, x, y)
            if c is not None: I.px(x, y, c)


def cyl_wall(I, cx, cy, R, z0, z1, fn, far=False):
    """Muro curvo (cilindro). Metade da frente: face de fora; far=True: face de dentro da metade de trás.
    fn(u, v, s): u = arco em px da esquerda para a direita, v = altura, s = luz."""
    Cx, Cy = I.P(cx, cy, z0)
    rx, ry = R * 16 * SQ2, R * 8 * SQ2
    Lr = R * 16 * 1.118
    for x in range(int(Cx - rx), int(Cx + rx) + 2):
        nx = (x + 0.5 - Cx) / rx
        if abs(nx) >= 1: continue
        sq = math.sqrt(1 - nx * nx)
        u = (math.pi - math.acos(nx)) * Lr
        if far: yb, s = Cy - ry * sq, -0.45 + 0.35 * nx
        else: yb, s = Cy + ry * sq, -nx
        for v in range(int(round(z1 - z0))):
            c = fn(u, v, s)
            if c is not None: I.px(x, int(round(yb)) - v, c)


def cyl_point(I, cx, cy, R, u, z, far=False):
    """Ponto da face curva para a coordenada de arco u."""
    Lr = R * 16 * 1.118
    ph = math.pi - u / Lr
    Cx, Cy = I.P(cx, cy, z)
    return Cx + math.cos(ph) * R * 16 * SQ2, Cy + (-1 if far else 1) * math.sin(ph) * R * 8 * SQ2


def rim_point(I, cx, cy, R, th, z):
    return I.P(cx + R * math.cos(th), cy + R * math.sin(th), z)


def cone(I, cx, cy, R, z0, z1, fn):
    """Cone (telhado de pele): fn(u, h, nx)."""
    steps = int((z1 - z0) * 3)
    for st in range(steps + 1):
        h = st / steps
        rr = R * (1 - h)
        Cx, Cy = I.P(cx, cy, z0 + (z1 - z0) * h)
        rx, ry = rr * 16 * SQ2, rr * 8 * SQ2
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            nx = (x + 0.5 - Cx) / max(rx, 0.5)
            if abs(nx) > 1: continue
            yb = Cy + ry * math.sqrt(1 - nx * nx)
            u = (math.pi - math.acos(nx)) * R * 16 * 1.118
            c = fn(u, h, nx)
            if c is not None:
                I.px(x, yb, c); I.px(x, yb - 1, c)
    return I.P(cx, cy, z1)


def skin_cone_fn(f=0):
    def fn(u, h, nx):
        lit = 3 if nx < -0.25 else 2 if nx < 0.4 else 1
        if h < 0.07: return HIDEP[0] if int(u) % 3 == 0 else HIDEP[1]                    # bainha amarrada
        if 0.14 < h < 0.26: return TEAM[2] if nx < 0.4 else TEAM[1]
        if int(u) % 6 == 0 and h < 0.9: return HIDEP[0] if int(h * 30) % 2 else HIDEP[lit - 1]
        if hsh(int(u / 2), int(h * 10)) > 0.94: return BLOOD[1]
        return HIDEP[lit]
    return fn


def cavea(I, cx, cy, rings, rim_h, f, crowd=True):
    """Arquibancada em degraus (de fora/alto para dentro/baixo) com a plateia de crânios.
    rings = [(r, h)]. Desenha só o que a metade de trás mostra; a da frente fica atrás do muro."""
    prev = rim_h
    for k, (r, h) in enumerate(rings):
        def rfn(u, v, s, k=k, hh=prev - h):
            if hsh(int(u), 40 + k) > 0.92: return BLOOD[1] if v < 2 else BLOOD[2]
            if int(u) % 13 == 6 and v < hh - 1 and k % 2 == 0: return DARKIN                 # vomitório
            return RS[2] if s > -0.4 else RS[1]
        cyl_wall(I, cx, cy, r, h, prev, rfn, far=True)
        ell(I, cx, cy, r, h, lambda ex, ey, d, x, y, k=k: (RS[5] if d > 0.9 else RS[4]) if k % 2 == 0 else (RS[4] if d > 0.9 else RS[3]))
        prev = h
    if not crowd: return
    for k, (r, h) in enumerate(rings):
        Cx, Cy = I.P(cx, cy, h)
        rx, ry = r * 16 * SQ2, r * 8 * SQ2
        x = Cx - rx * 0.92 + (k % 2) * 2.5
        while x < Cx + rx * 0.92:
            nx = (x - Cx) / rx
            if hsh(int(x), k) > 0.2:
                y = int(round(Cy - ry * math.sqrt(1 - nx * nx))) + 1
                X = int(round(x))
                I.px(X - 1, y - 2, BONE[3]); I.px(X, y - 2, BONE[3]); I.px(X + 1, y - 2, BONE[2])
                I.px(X - 1, y - 1, DARKIN); I.px(X, y - 1, BONE[2]); I.px(X + 1, y - 1, DARKIN)
                I.px(X, y, BONE[1])
            x += 5


def sand_fn(seed=0, blood=0.8):
    def fn(ex, ey, d, x, y):
        if d > 0.93: return SANDA[0]
        h = hsh(x + seed, y)
        if hsh(x // 3 + seed, y // 2 + 7) > blood and h > 0.3: return BLOOD[1] if h > 0.6 else BLOOD[2]
        return SANDA[2] if h > 0.35 else SANDA[1] if h > 0.08 else SANDA[3]
    return fn


def rim_stakes(I, cx, cy, R, z, far=False, every=4, seed=0):
    """Estacas afiadas de madeira em volta da borda do muro."""
    Cx, Cy = I.P(cx, cy, z)
    rx, ry = R * 16 * SQ2, R * 8 * SQ2
    x = Cx - rx + 1.5
    while x < Cx + rx - 1:
        nx = (x - Cx) / rx
        y = Cy + (-1 if far else 1) * ry * math.sqrt(1 - nx * nx)
        L = 3 + int(hsh(int(x), seed) * 2)
        for j in range(L): I.px(x, y - j, WOOD[4] if j < L - 1 else WOOD[5])
        x += every


# ----------------------------------------------------------------------------- enfeites de Vastrak
HORSE = [
    ".BBB....",
    "BBdBBBBb",
    "BBBBBBBB",
    ".bb.tbtb",
]


def horse_skull(I, x, y, flip=False):
    """Crânio de cavalo de perfil (a marca de Vastrak no lugar dos chifres)."""
    stamp(I, x, y, HORSE, {'B': BONE[3], 'b': BONE[2], 'd': DARKIN, 't': BONE[1]}, flip)


def pennant_mast(I, x, y, f, h=18, k=0, horse=False):
    """Mastro de lança com flâmula comprida do time ondulando ao vento."""
    for j in range(h): I.px(x, y - j, WOOD[3] if j % 4 else WOOD[2])
    top = y - h
    I.px(x, top, IRONG[4]); I.px(x, top - 1, IRONG[4]); I.px(x, top - 2, IRONG[3])
    L = 10
    for i in range(L):
        wy = int(round(math.sin((i * 0.8 - f * 0.9 + k)) * 1.2 * (i / L)))
        hgt = max(1, int(round(3.4 * (1 - i / L))))
        for j in range(hgt):
            I.px(x + 1 + i, top + 1 + j + wy, TEAM[1] if j == hgt - 1 and hgt > 1 else TEAM[2])
    if horse: horse_skull(I, x - 3, top + 7)


def skull_stake(I, x, y, h=10):
    for j in range(h): I.px(x, y - j, WOOD[3] if j % 3 else WOOD[2])
    skull(I, x, y - h + 2, 4)


def hide_sign(I, tx, ty, icon, z=13, f=0):
    """Placa de pele esfolada esticada entre duas lanças, desenho pintado com sangue."""
    x, y = I.P(tx, ty, 0)
    for dx in (0, 12):
        for j in range(z + 5): I.px(x + dx, y - j, WOOD[3] if j % 5 else WOOD[2])
        I.px(x + dx, y - z - 5, IRONG[4]); I.px(x + dx, y - z - 6, IRONG[4])
    bx, by = x + 1, y - z + 1
    for j in range(11):
        for i in range(11):
            edge = i in (0, 10) or j in (0, 10)
            c = HIDEP[1] if edge else (HIDEP[3] if (i * 3 + j) % 11 else HIDEP[2])
            if edge and (i + j) % 2 == 0: c = HIDEP[0]                                 # costura
            I.px(bx + i, by + j, c)
    for j, row in enumerate(V2.ICONS[icon]):
        for i, ch in enumerate(row):
            if ch != '.': I.px(bx + 2 + i, by + 2 + j, PAINT[ch])
    I.px(bx + 3, by + 11, BLOOD[1]); I.px(bx + 7, by + 11, BLOOD[1]); I.px(bx + 7, by + 12, BLOOD[0])


PRIS = ["..h..", ".hFh.", "..f..", ".aTa.", "a.T.a", ".LtL.", ".L.L."]


def cage(I, tx, ty, f, k=0):
    """Jaula de ferro com um prisioneiro encolhido."""
    x, y = I.P(tx, ty, 0)
    for i in range(-5, 6):
        for j in range(2): I.px(x + i, y - j, RS[2] if j == 0 else RS[3])
    stamp(I, x, y - 2, PRIS, {'h': HAIR, 'F': CORPSE[3], 'f': CORPSE[2], 'a': CORPSE[2], 'T': CORPSE[3],
                              't': GORE[2], 'L': CORPSE[2]}, k % 2 == 1)
    for i in range(-5, 6, 2):
        for j in range(2, 13): I.px(x + i, y - j, IRONG[4] if i < 0 else IRONG[3])
    for i in range(-5, 6):
        I.px(x + i, y - 13, IRONG[4]); I.px(x + i, y - 2, IRONG[3])
    for j in range(4): I.px(x, y - 14 - j, IRONG[3] if j % 2 else IRONG[4])           # corrente


def spear_rack(I, tx, ty, n=5):
    """Suporte de lanças e machados de gladiador."""
    x, y = I.P(tx, ty, 0)
    w = n * 3
    for dx in (-w // 2 - 1, w // 2 + 1):
        for j in range(9): I.px(x + dx, y - j + dx * 0.5, WOOD[3] if dx < 0 else WOOD[2])
    I.line((x - w // 2 - 1, y - 7 - (w // 2 + 1) * 0.5), (x + w // 2 + 1, y - 7 + (w // 2 + 1) * 0.5), WOOD[4])
    for k in range(n):
        dx = -w // 2 + 1 + k * 3
        bx, by = x + dx, y + dx * 0.5
        for j in range(15): I.px(bx, by - j, WOOD[4] if j % 2 else WOOD[3])
        if k % 2:
            for j in range(13, 17):
                for i in range(1, 3 - abs(j - 15) // 2): I.px(bx + i, by - j, IRONG[4])
        else:
            I.px(bx, by - 15, IRONG[4]); I.px(bx, by - 16, IRONG[4]); I.px(bx, by - 17, IRONG[3])
        if k == 2: I.px(bx, by - 14, BLOOD[2])


def pell(I, x, y, f, k=0):
    """Poste de treino: tronco cravado na areia com um corpo amarrado, retalhado de golpes."""
    for j in range(14): I.px(x, y - j, WOOD[3]); I.px(x + 1, y - j, WOOD[2])
    for i in range(-4, 6): I.px(x + i, y - 11, WOOD[4] if i < 1 else WOOD[3])
    stamp(I, x, y - 3, ["..h..", ".hFh.", "a.F.a", "aTTTa", ".TBT.", ".tTt.", ".L.L."],
          {'h': HAIR, 'F': CORPSE[3], 'a': CORPSE[2], 'T': CORPSE[3], 'B': GORE[2], 't': GORE[3], 'L': CORPSE[2]},
          k % 2 == 1)
    falling_drop(I, x + 1, y - 5, y, f, k)


# ----------------------------------------------------------------------------- centro
def centro(f):
    """A Grande Arena: anfiteatro oval de arenito vermelho sobre um alicerce de crânios, arcos-boca com jaulas
    e fogo, arquibancadas com a plateia de crânios, areia ensanguentada com um empalado, camarote do
    Senhor da Guerra no fundo (trono carmim, toldo de pele, crânio de cavalo), portão com grade levadiça
    na frente, mastros com flâmulas do time, braseiros de fogo de sangue."""
    I = Iso(3, 104)
    cx, cy, R, H = 1.5, 1.5, 1.3, 18
    rings = [(1.19, 15.5), (1.08, 13), (0.97, 10.5), (0.86, 8)]
    rp, zf = 0.78, 4
    # borda de cima do muro (passarela)
    ell(I, cx, cy, R, H, lambda ex, ey, d, x, y: RS[4] if d > 0.93 else RS[3])
    rim_stakes(I, cx, cy, R, H, far=True, seed=1)
    # camarote do Senhor da Guerra, no fundo
    lx0, ly0, lx1, ly1 = 0.44, 0.44, 0.9, 0.9
    Ll = (lx1 - lx0) * 16 * 1.118
    lface = arena_face([(4, 11, 7, 'throne')], period=Ll, cornices=(16,), base=0, f=f, seed=3)
    rface = arena_face([(4, 9, 5, 'team')], period=Ll, cornices=(16,), base=0, f=f, seed=4)
    I.box(lx0, ly0, lx1, ly1, H - 6, H + 17, lambda u, v, x, y: lface(u, v - 6, 0.7),
          lambda u, v, x, y: rface(u, v - 6, -0.7))
    apex = pyramid_roof(I, lx0, ly0, lx1, ly1, H + 17, H + 29, over=0.08, lit_fn=hide_roof(True, None),
                        shade_fn=hide_roof(False, None))
    I.outline()
    horse_skull(I, apex[0] - 9, apex[1] + 6)
    horse_skull(I, apex[0] + 3, apex[1] + 6, flip=True)
    # arquibancadas, pódio e areia
    cavea(I, cx, cy, rings, H, f)
    def podium(u, v, s):
        a = arch_at(u, v, 7, 3, 4, 0)
        if a and a[0] != 'rim': return IRONG[3] if a[0] == 'in' and int(math.floor(a[1] + 1.5)) % 2 else DARKIN
        return RS[2] if v < 3 else RS[3]
    cyl_wall(I, cx, cy, rp, zf, rings[-1][1], podium, far=True)
    ell(I, cx, cy, rp, zf, sand_fn())
    X, Y = I.P(cx - 0.32, cy - 0.32, zf)
    blood_pool(I, X, Y + 1, w=4, seed=1)
    impaled(I, X, Y)
    bone_pile(I, *I.P(cx + 0.1, cy - 0.45, zf), n=4, seed=3)
    X, Y = I.P(cx - 0.5, cy + 0.05, zf)
    head(I, X, Y)
    # borda da frente e muro da frente (cobre a metade da frente de dentro)
    ell(I, cx, cy, R, H, lambda ex, ey, d, x, y: RS[4] if d > 0.93 else RS[3], near_only=True, r_in=rings[0][0])
    def lower(k):
        return ('cage', 'dark', 'fire', 'cage', 'dark', 'cage', 'fire', 'dark', 'cage', 'dark')[k % 10]
    face = arena_face([(3, 10, 5, lower)], period=8, cornices=(14, 17), f=f, u0=1.0)
    cyl_wall(I, cx, cy, R, 0, H, face)
    rim_stakes(I, cx, cy, R, H, seed=2)
    # portão principal (frente-esquerda) com grade levadiça
    gx0, gy0, gx1, gy1 = 1.16, 2.6, 1.84, 2.92
    Lg = (gx1 - gx0) * 16 * 1.118
    gate_l = arena_face([(3, 15, 7, 'cage')], period=Lg, cornices=(20, 27), f=f, seed=5)
    gate_r = arena_face([], cornices=(20, 27), f=f, seed=6)
    I.box(gx0, gy0, gx1, gy1, 0, 28, lambda u, v, x, y: gate_l(u, v, 0.7), lambda u, v, x, y: gate_r(u, v, -0.7),
          top=lambda x, y: RS[3])
    box = (gx0, gy0, gx1, gy1, 0, 28)
    def banner(u, v, w, h):
        if v < 1.5 and int(u) % 2 == 0: return None
        return TEAM[2] if u < w / 2 else TEAM[1]
    I.wall_paint(*box, 'right', 1, 4.5, 9, 22, banner)
    I.outline()
    X, Y = I.P((gx0 + gx1) / 2, gy1, 22)
    horse_skull(I, X - 4, Y)
    for (qx, qy) in ((gx0, gy1), (gx1, gy1), (gx1, gy0)):
        X, Y = I.P(qx, qy, 28)
        for j in range(5): I.px(X, Y - j, WOOD[4] if j < 4 else WOOD[5])
    gX, gY = I.P((gx0 + gx1) / 2, (gy0 + gy1) / 2, 28)
    horse_skull(I, gX - 4, gY - 2)
    b1 = brazier(I, 0.95, 2.95, f, seed=1)
    b2 = brazier(I, 2.15, 2.8, f, seed=4)
    bone_pile(I, *I.P(2.75, 2.25, 0), n=7, seed=2)
    bone_pile(I, *I.P(0.25, 2.45, 0), n=6, seed=5)
    skull_stake(I, *I.P(2.55, 2.75, 0), h=12)
    skull_stake(I, *I.P(0.55, 2.95, 0), h=10)
    I.outline()
    for th, k in ((2.9, 0), (5.0, 3)):                                            # mastros (sem contorno)
        X, Y = rim_point(I, cx, cy, R - 0.02, th, H)
        pennant_mast(I, X, Y, f, h=17, k=k)
    pennant_mast(I, apex[0], apex[1] + 1, f, h=12, k=4)
    pennant_mast(I, gX, gY - 4, f, h=12, k=1)
    for k, b in enumerate((b1, b2)):
        dark_smoke(I, b[0], b[1] - 9, (f + k * 4) % FR, n=2, rise=12, drift=4, size=1.6)
    X, Y = I.P((gx0 + gx1) / 2, gy1 + 0.25, 0)
    blood_pool(I, X, Y, w=4, seed=2)
    sx_, sy_ = I.P(cx, cy)
    I.shadow(sx_, sy_ + 2, 46, 20, 0.4)
    return I


# ----------------------------------------------------------------------------- casa
def casa(f):
    """Casa de Vastrak: torre-casa redonda de arenito (um pedaço de arena) sobre crânios, porta de madeira num
    arco-boca, cela com prisioneiro, telhado cônico de pele costurada com listra do time, mastro com
    flâmula e crânio de cavalo; jaula ao lado, estaca com crânio, braseiro."""
    I = Iso(2, 76)
    cx, cy, R, H = 0.98, 0.95, 0.62, 21
    def kinds(k):
        return ('dark', 'door', 'cage', 'dark')[k] if 0 <= k < 4 else 'dark'
    face = arena_face([(3, 10, 5, kinds), (15, 5, 3, lambda k: 'fire' if k == 1 else 'dark')], period=9,
                      cornices=(14, 21), f=f)
    ell(I, cx, cy, R, H, lambda ex, ey, d, x, y: RS[3])
    cyl_wall(I, cx, cy, R, 0, H, face)
    ap = cone(I, cx, cy, R + 0.09, H, H + 15, skin_cone_fn(f))
    I.outline()
    pennant_mast(I, ap[0], ap[1] + 2, f, h=8, k=2)
    horse_skull(I, ap[0] - 4, ap[1] + 3)
    X, Y = cyl_point(I, cx, cy, R, 13.5, 14)
    horse_skull(I, X - 4, Y - 1)
    cage(I, 1.82, 1.18, f, k=1)
    skull_stake(I, *I.P(0.42, 1.78, 0), h=11)
    bone_pile(I, *I.P(1.3, 1.85, 0), n=6, seed=4)
    b = brazier(I, 0.22, 1.3, f, seed=3)
    I.outline()
    X, Y = cyl_point(I, cx, cy, R, 13.5, 0)
    blood_pool(I, X + 1, Y + 3, w=3, seed=2)
    dark_smoke(I, b[0], b[1] - 9, f, n=2, rise=10, drift=3, size=1.5)
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- quartel
def quartel(f):
    """Escola de Gladiadores: bloco de arenito de dois andares com celas gradeadas (olhos vermelhos lá dentro)
    e galerias com panos do time, toldo de pele na cobertura, e na frente um ringue de treino oval de areia
    com postes de treino com corpos retalhados, suporte de lanças, mastros, braseiro e a placa."""
    I = Iso(3, 84)
    x0, y0, x1, y1 = 0.25, 0.22, 2.75, 0.98
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    def lower(k): return 'door' if k == 2 else 'cage'
    def upper(k): return 'team' if k in (1, 3) else 'dark'
    fl = arena_face([(3, 9, 5, lower), (15, 7, 5, upper)], period=L / 5, cornices=(13, 24), f=f, u0=0)
    fr = arena_face([(3, 9, 5, 'cage'), (15, 7, 5, 'dark')], period=Lr / 2, cornices=(13, 24), f=f, seed=2)
    I.box(x0, y0, x1, y1, 0, 25, boxf(fl, 0.7), boxf(fr, -0.7), top=lambda x, y: RS[3])
    # toldo de pele sobre o terraço, em mastros
    ze, zr = 31, 36
    I.gable_roof_x(x0 + 0.1, y0 + 0.08, x1 - 0.1, y1 - 0.08, ze, zr, over=0.0,
                   front_fn=hide_roof(True), back_fn=hide_roof(False), gable_fn=lambda x, y: HIDEP[1])
    for tx in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
        A = I.P(tx, y1 - 0.08, 25); B = I.P(tx, y1 - 0.08, ze)
        I.line(A, B, WOOD[3])
    I.outline()
    for k, tx in enumerate((x0 + 0.05, x1 - 0.05)):
        X, Y = I.P(tx, y1, 25)
        pennant_mast(I, X, Y, f, h=20, k=k * 3, horse=(k == 0))
    # ringue de treino
    cx, cy, R, Hw = 1.65, 2.0, 0.78, 7
    ell(I, cx, cy, R, Hw, lambda ex, ey, d, x, y: RS[4])
    rim_stakes(I, cx, cy, R, Hw, far=True, every=5, seed=3)
    cyl_wall(I, cx, cy, R - 0.07, 1, Hw, lambda u, v, s: RS[2] if v > 1 else RS[1], far=True)
    ell(I, cx, cy, R - 0.07, 1, sand_fn(3))
    pell(I, *I.P(cx - 0.3, cy - 0.25, 1), f, k=0)
    pell(I, *I.P(cx + 0.28, cy - 0.3, 1), f, k=1)
    X, Y = I.P(cx + 0.05, cy + 0.1, 1)
    head(I, X, Y)
    bone_pile(I, X - 6, Y + 2, n=3, seed=6)
    ell(I, cx, cy, R, Hw, lambda ex, ey, d, x, y: RS[4], near_only=True, r_in=R - 0.07)
    ring = arena_face([], cornices=(Hw,), base=3, f=f)
    cyl_wall(I, cx, cy, R, 0, Hw, ring)
    rim_stakes(I, cx, cy, R, Hw, every=5, seed=4)
    spear_rack(I, 0.45, 1.45)
    b = brazier(I, 2.75, 1.4, f, seed=2)
    skull_stake(I, *I.P(2.85, 2.2, 0), h=12)
    hide_sign(I, 0.35, 2.55, 'war', z=13, f=f)
    I.outline()
    dark_smoke(I, b[0], b[1] - 9, f, n=2, rise=12, drift=4, size=1.6)
    sx_, sy_ = I.P(1.5, 1.2)
    I.shadow(sx_, sy_, 44, 17, 0.4)
    return I


# ============================================================================= peças extras
import bld_demonios_horda_chef as CH

BOOKC = [CRIM[3], (70, 84, 56), HIDEP[2], (120, 88, 44), BONE[2], (58, 50, 70)]


def ell_far(I, cx, cy, r, z, fn, r_in=0.0):
    """Só a metade de trás de um disco (borda de muro em meia-lua)."""
    Cx, Cy = I.P(cx, cy, z)
    rx, ry = r * 16 * SQ2, r * 8 * SQ2
    k_in = (r_in / r) ** 2 if r_in else 0
    for y in range(int(Cy - ry) - 1, int(Cy) + 1):
        for x in range(int(Cx - rx) - 1, int(Cx + rx) + 2):
            ex, ey = (x + 0.5 - Cx) / rx, (y + 0.5 - Cy) / ry
            d = ex * ex + ey * ey
            if d > 1 or d < k_in or ey > 0: continue
            c = fn(ex, ey, d, x, y)
            if c is not None: I.px(x, y, c)


def stone_top(ex, ey, d, x, y):
    return RS[4] if d > 0.9 else RS[3]


def drum(I, cx, cy, R, z0, z1, face, top=stone_top):
    """Tambor de arenito: face curva da frente e tampo."""
    ell(I, cx, cy, R, z1, top)
    cyl_wall(I, cx, cy, R, z0, z1, face)


def circ(R):
    """Comprimento visível (px) da face curva de raio R."""
    return math.pi * R * 16 * 1.118


def lean_hide(I, x0, y0, x1, y1, z_hi, z_lo, over=0.12):
    """Toldo de pele em uma água, caindo para a frente, com a listra do time perto da beira."""
    xa, xb, ya, yb = x0 - over, x1 + over, y0 - over, y1 + over
    A, B = I.P(xa, ya, z_hi), I.P(xb, ya, z_hi)
    C, D = I.P(xb, yb, z_lo), I.P(xa, yb, z_lo)
    fn = hide_roof(True, (0.74, 0.88))
    I.fill(I.poly([A, B, C, D]), lambda x, y: fn(x, y, I._roof_uv(x, y, A, B, D)))
    I.fill(I.poly([B, I.P(xb, ya, z_lo - 2), C]), lambda x, y: HIDEP[1] if x % 3 else HIDEP[0])


def skin_sheet(I, pts, edge=None):
    """Toldo de pele esticado num polígono de tela; edge = (A, B) beira com a listra do time."""
    def fn(x, y):
        if edge is not None:
            (ax, ay), (bx, by) = edge
            L = math.hypot(bx - ax, by - ay)
            d = abs((bx - ax) * (ay - y - 0.5) - (ax - x - 0.5) * (by - ay)) / L
            if d < 1.2: return HIDEP[1]
            if d < 3.4: return TEAM[2] if d < 2.6 else TEAM[1]
        if (x + y // 2) % 7 == 0: return HIDEP[0] if y % 2 else HIDEP[1]
        if hsh(x // 3, y // 3) > 0.94: return BLOOD[1]
        return HIDEP[3] if hsh(x // 6, y // 4) > 0.25 else HIDEP[2]
    I.fill(I.poly(pts), fn)


def tiny_skull(I, X, y):
    X = int(round(X)); y = int(round(y))
    I.px(X - 1, y - 2, BONE[3]); I.px(X, y - 2, BONE[3]); I.px(X + 1, y - 2, BONE[2])
    I.px(X - 1, y - 1, DARKIN); I.px(X, y - 1, BONE[2]); I.px(X + 1, y - 1, DARKIN)
    I.px(X, y, BONE[1])


def skull_pile(I, x, y, rows=(4, 3, 2, 1)):
    for j, n in enumerate(rows):
        for k in range(n):
            skull(I, x - (n - 1) * 2.5 + k * 5, y - j * 4, 4, lit=(k < n - 1))


def log_pile(I, bx, by, rows=((4, 0), (3, 1), (2, 2))):
    """Pilha de toras (pontas de madeira) com sangue escorrendo."""
    r = 3
    ends = []
    for k, (n, off) in enumerate(rows):
        for i in range(n):
            cx = bx - 12 + i * 7 + off * 3.5
            cy = by - 3 - k * 6
            for t in range(1, 9):
                I.px(cx + t, cy - t * 0.5 - r, WOOD[3]); I.px(cx + t, cy - t * 0.5 - r + 1, WOOD[2])
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d = dx * dx + dy * dy
                    if d <= r * r + 1:
                        c = WOOD[1] if d > (r - 0.5) ** 2 else (WOOD[5] if d > 2 else WOOD[4])
                        if d in (4, 5): c = WOOD[4]
                        I.px(cx + dx, cy + dy, c)
            ends.append((cx, cy))
    for (ex_, ey_), L_ in zip(ends[::3], (6, 9, 5)):
        for j in range(L_): I.px(ex_ + 1, ey_ - 2 + j, BLOOD[2] if j < L_ - 1 else GORE[3])


def saw_horse(I, x, y, f, w=11, cut=None, saw=True):
    """Cavalete com tora sendo serrada; a serra vai e vem."""
    leg = max(4, w - 4)
    for dx in (-leg, leg - 1):
        I.line((x + dx - 2, y), (x + dx + 2, y - 7), WOOD[3]); I.line((x + dx + 2, y), (x + dx - 2, y - 7), WOOD[2])
    for i in range(-w, w + 1):
        for j, c in enumerate((WOOD[1], WOOD[2], WOOD[3]) if cut else (WOOD[2], WOOD[3], WOOD[4])):
            I.px(x + i, y - 7 - j, c)
    for j in range(3):
        I.px(x - w - 1, y - 7 - j, (cut or WOOD)[2 if cut else 5]); I.px(x + w + 1, y - 7 - j, (cut or WOOD)[1 if cut else 4])
    if not saw: return
    off = [0, 1, 2, 3, 2, 1, 0, -1][f % FR]
    sx = x + 2 + off
    for j in range(5): I.px(sx, y - 6 - j, IRONG[4]); I.px(sx - 1, y - 7 - j, IRONG[3])
    I.px(sx, y - 12, WOOD[3]); I.px(sx + 1, y - 12, WOOD[3]); I.px(sx - 1, y - 12, WOOD[4])
    for k in range(3):
        I.px(x + k * 2, y - (k + f) % 2, WOOD[5])


def javelin(I, x, y, ang, L=11, lit=True, f=0):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    for t in range(L): I.px(x + ux * t, y + uy * t, WOOD[4] if t % 2 else WOOD[3])
    tx, ty = x + ux * L, y + uy * L
    I.px(tx, ty, IRONG[4]); I.px(tx + ux, ty + uy, IRONG[3])
    if lit:
        I.px(tx - uy, ty + ux, rtick(f)); I.px(tx + uy, ty - ux, VFIRE[2]); I.px(tx, ty - 1, VFIRE[3])


def hound(I, x, y, f, k=0, lying=False, flip=False):
    """Cão de guerra de Vastrak: carne vermelha esfolada, coleira de ossos espetados."""
    blink = (f + k * 3) % FR == 5
    wag = (f + k) % 4 < 2
    col = {'h': BONE[2], 'H': CRIM[3], 'e': CRIM[3] if blink else RED_EYE, 'B': CRIM[2], 'c': BONE[3],
           's': BONE[2], 't': CRIM[2], 'M': CRIM[2], 'm': GORE[0], 'T': BONE[3], 'L': CRIM[1], 'b': BONE[3]}
    rows = CH.HOUND_LIE if lying else CH.HOUND
    if not lying and not wag: rows = [r[:-2] + r[-1] + r[-2] for r in rows]
    stamp(I, x, y, rows, col, flip)
    if not lying:
        ph = ((f + k) % 4) / 4
        sx = x + (6 if flip else -7)
        I.px(sx, y - 3 + ph * 3, BLOOD[2])


def stake_fence(I, a, b, z=(2, 5), k0=0):
    """Cerca de estacas afiadas com travessas de madeira e crânios espetados."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    n = max(2, int(L / 0.3) + 1)
    for zz in z:
        p, q = I.P(ax, ay, zz), I.P(bx, by, zz)
        I.line(p, q, WOOD[4]); I.line((p[0], p[1] + 1), (q[0], q[1] + 1), WOOD[2])
    for k in range(n):
        t = k / (n - 1)
        X, Y = I.P(ax + (bx - ax) * t, ay + (by - ay) * t, 0)
        for j in range(z[-1] + 3): I.px(X, Y - j, WOOD[3] if j % 3 else WOOD[2])
        I.px(X, Y - z[-1] - 3, WOOD[5])
        if (k + k0) % 3 == 0: skull(I, X, Y - z[-1] - 4, 4)


def gibbet(I, tx, ty, f, h=24):
    gx, gy = I.P(tx, ty, 0)
    for j in range(h): I.px(gx, gy - j, WOOD[3] if j % 4 else WOOD[2]); I.px(gx + 1, gy - j, WOOD[2])
    for i in range(8): I.px(gx - i, gy - h, WOOD[4])
    I.line((gx, gy - h + 5), (gx - 4, gy - h), WOOD[3])
    hanging_body(I, gx - 7, gy - h + 1, f, k=1, chain_len=2)
    return gx, gy


def stone_trough(I, tx, ty, f, w=0.17):
    """Cocho de pedra cheio de sangue."""
    I.box(tx - w, ty - 0.08, tx + w, ty + 0.08, 0, 4, lambda u, v, x, y: RS[3] if v < 3 else RS[4],
          lambda u, v, x, y: RS[2], top=lambda x, y: GORE[3] if (x + f) % 6 == 0 else BLOOD[2] if (x + y) % 3 else BLOOD[1])


def stump_anvil(I, x, y, f):
    """Bigorna num toco, com uma lâmina em brasa vermelha e o martelo."""
    for j in range(5):
        for i in range(-4, 5): I.px(x + i, y - j, WOOD[3] if i < 0 else WOOD[2])
    for i in range(-4, 5): I.px(x + i, y - 5, WOOD[4])
    rows = ["..LLLLLLLL..", "HMMMMMMMMMM.", ".HMMMMMMMM..", "....DDDD...."]
    col = {'L': IRONG[4], 'M': IRONG[3], 'H': IRONG[3], 'D': IRONG[2]}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.': I.px(x - 6 + i, y - 9 + j, col[ch])
    hot = [VFIRE[4], VFIRE[3], VFIRE[3], VFIRE[2], VFIRE[1]] if f % 4 < 2 else [VFIRE[3], VFIRE[2], VFIRE[2], VFIRE[1], VFIRE[0]]
    for i, c in enumerate(hot): I.px(x - 3 + i, y - 10, c)
    I.line((x + 4, y + 1), (x + 7, y - 6), WOOD[3])
    for i in range(-1, 3): I.px(x + 6 + i, y - 7, IRONG[4] if i < 1 else IRONG[3])
    if f % 4 == 1:
        for k in range(3): I.px(x - 2 + k * 2, y - 12 - k % 2, VFIRE[4])


# ----------------------------------------------------------------------------- serraria
CUT = [(168, 128, 80), (212, 176, 116), (236, 210, 154)]                         # madeira recém-serrada


def log_stack(I, xa, yf, z0, rows=(4, 3, 2), step=0.45, dz=7, depth=12, seed=0, gore=0.6):
    """Toras empilhadas dentro do galpão, pontas serradas viradas para a frente, casca escura indo
    para o fundo; sangue escorrendo por algumas pontas."""
    r = 3
    ends = []
    for k, n in enumerate(rows):
        for i in range(n):
            tx = xa + (i + k * 0.5) * step
            cx, cy = I.P(tx, yf, z0 + r + 1 + k * dz)
            cx, cy = int(round(cx)), int(round(cy))
            for t in range(1, depth + 1):                                          # casca
                for dy in range(-r, r + 1):
                    c = WOOD[2] if dy < 0 else WOOD[1] if dy < 3 else WOOD[0]
                    if dy == -r: c = WOOD[3] if (t + i) % 5 else WOOD[2]
                    I.px(cx + t, cy + dy - (t + 1) // 2, c)
            for dy in range(-r, r + 1):                                            # ponta serrada
                for dx in range(-r, r + 1):
                    d = dx * dx + dy * dy
                    if d > r * r + 1: continue
                    c = WOOD[0] if d > (r - 0.5) ** 2 else CUT[2] if d > 2 else CUT[1]
                    if d in (4, 5): c = CUT[1]
                    if d == 0: c = CUT[0]
                    if dx + dy > 2 and d > 3 and c != WOOD[0]: c = CUT[0]
                    I.px(cx + dx, cy + dy, c)
            ends.append((cx, cy))
    for j, (ex_, ey_) in enumerate(ends):
        if hsh(j, seed + 3) > gore:
            L_ = 3 + int(hsh(j, seed + 4) * 4)
            bx = ex_ + (-2, 1, 2, 0)[j % 4]
            by = ey_ + (0, -3, 1, 2)[j % 4]
            for q in range(L_): I.px(bx, by + q, GORE[2] if q < L_ - 1 else GORE[3])
            if j % 2: I.px(bx + 1, by, GORE[2]); I.px(bx - 1, by + 1, GORE[1])
    return ends


STEEL = (146, 138, 148)
SAWN = [".......TTT..........",
        ".....aTTTTTB.BLLL.Lf",
        ".FFF.aTTTtTG.GLLLLLf",
        "FFFFFTTtTttG.GlLlLLf",
        "hFdFd..ttt....ll.ll.",
        "hhFFm...............",
        "h.hh................"]
SAWN_COL = {'h': HAIR, 'F': CORPSE[4], 'd': (18, 8, 10), 'a': CORPSE[2], 'T': CORPSE[4], 't': CORPSE[2],
            'L': CORPSE[3], 'l': CORPSE[2], 'f': CORPSE[4], 'm': GORE[2], 'B': GORE[3], 'G': GORE[2]}


def sawn_body(I, x, y, f):
    """Condenado deitado sobre a tora do cavalete, sendo serrado ao meio: a serra sobe e desce no corte,
    tripas penduradas, braço caído pingando e sangue espirrando."""
    stamp(I, x - 1, y - 7, SAWN, SAWN_COL)
    for j in range(6): I.px(x - 3, y - 9 + j, CORPSE[3] if j < 5 else CORPSE[4])     # braço caído
    I.px(x - 2, y - 8, CORPSE[2]); I.px(x - 3, y - 3, GORE[3])
    sw = [0, 0, 1, 1, 1, 0, 0, 0][f % FR]
    for j in range(7):                                                              # tripas
        gx = x + 3 + (sw if j > 3 else 0) + (1 if j % 4 in (1, 2) else 0)
        I.px(gx, y - 9 + j, GUTS[2]); I.px(gx + 1, y - 9 + j, GUTS[1])
    cut = x + 1
    up = [0, 1, 2, 3, 3, 2, 1, 0][f % FR]
    for j in range(13):                                                             # lâmina
        yy = y - 6 - j - up
        bloody = yy > y - 13
        I.px(cut, yy, GORE[3] if bloody and j % 3 else STEEL)
        I.px(cut + 1, yy, GORE[1] if bloody else IRONG[4])
    for i in range(-2, 4): I.px(cut + i, y - 19 - up, WOOD[4] if i < 1 else WOOD[3])  # cabo


def saw_spray(I, x, y, f):
    """Sangue espirrando do corte (depois do contorno)."""
    for k in range(6):
        ph = ((f + k * 1.4) % FR) / FR
        d = -1 if k % 2 else 1
        px = x + 1 + d * (2 + ph * (4 + k))
        py = y - 14 - math.sin(ph * math.pi) * (4 + k % 3) + ph * 6
        I.px(px, py, GORE[3] if ph < 0.6 else GORE[2])


def arm_out(I, x, y, L=6, flip=False):
    """Braço morto pendurado para fora da pilha, mão aberta, pingando."""
    d = -1 if flip else 1
    for j in range(L): I.px(x, y + j, CORPSE[3]); I.px(x + d, y + j, CORPSE[2])
    I.px(x - d, y + L, CORPSE[3]); I.px(x, y + L, CORPSE[4]); I.px(x + d, y + L, CORPSE[3])
    I.px(x - d, y + L + 1, CORPSE[2]); I.px(x + d, y + L + 1, CORPSE[2]); I.px(x, y + L + 1, GORE[3])


LIMBS = ["f.f........",
         ".fff.....f.",
         "..lL....ff.",
         "...lL..LL..",
         "GG..lLLl...",
         "BGLLLLLLLf.",
         "GGlllllllff"]


def limb_heap(I, x, y):
    """Monte de braços e pernas decepados."""
    stamp(I, x, y, LIMBS, {'L': CORPSE[3], 'l': CORPSE[2], 'f': CORPSE[4], 'G': GORE[2], 'B': BONE[3]})


FACE = [".SSSSS.", "SSSSSSS", "SddSddS", "SddSddS", ".SSSSS.", ".SmmmS.", "..mmm..", "..SmS.."]


def gore_roof(lit):
    """Toldo de pele com rostos esfolados costurados e sangue escorrendo da cumeeira."""
    base = hide_roof(lit)
    def fn(x, y, uv):
        u, v = uv
        c = base(x, y, uv)
        if 0.55 < v < 0.7 or v > 0.92: return c
        j = int(v * 15) - 0
        for u0 in (5, 21):
            i = int(u) - u0
            if 0 <= i < 7 and 0 <= j < 8 and FACE[j][i] != '.':
                ch = FACE[j][i]
                return GORE[0] if ch in 'dm' else HIDEP[3] if i < 4 else HIDEP[2]
        k = int(u / 2)
        if hsh(k, 41) > 0.6:
            end = 0.2 + 0.85 * hsh(k, 42)
            if v < end: return BLOOD[2] if int(u) % 2 else BLOOD[1]
        return c
    return fn


def serraria(f):
    """Serraria: galpão aberto sob toldo de pele costurada com rostos esfolados (duas águas, listra do time),
    em postes de lança, sobre um estrado de arenito com fiada de crânios encharcada de sangue; lá dentro a
    pilha de toras com as pontas serradas para a frente e um morto empilhado junto. Na frente: cavalete com um
    condenado sendo serrado ao meio, serragem ensanguentada, toco de carrasco com membros decepados; corpo
    pendurado pelos pés na beira, empalado do lado, mastro com flâmula e a placa do machado."""
    I = Iso(2, 64)
    x0, y0, x1, y1 = 0.12, 0.16, 1.72, 0.84
    ze, zr, zp = 26, 36, 3
    L = (x1 - x0) * 16 * 1.118
    stone_base = arena_face([], base=3, seed=4)
    def plinth(u, v, s):
        if hsh(int(u / 2), 51) > 0.55 and v > 3.5 - 3.5 * hsh(int(u / 2), 52): return GORE[2] if int(u) % 2 else GORE[1]
        return stone_base(u, v, s)
    def floor(x, y):
        h = hsh(x, y + 9)
        return GORE[1] if h > 0.72 else GORE[2] if h > 0.5 else RS[3] if h > 0.2 else RS[4]
    I.box(x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.06, 0, zp, boxf(plinth, 0.7), boxf(plinth, -0.7), top=floor)
    back = arena_face([(3, 11, 5, 'dark')], period=L / 4, cornices=(17,), base=0, f=f, seed=6, u0=L / 8)
    I.box(x0, y0, x1, y0 + 0.1, zp, ze - 1, boxf(back, 0.7), boxf(back, -0.7), top=lambda x, y: RS[4])
    ends = log_stack(I, x0 + 0.2, y1 - 0.08, zp, rows=(4, 3, 2), step=0.42, seed=1, gore=0.35)
    X, Y = ends[5]                                                                 # morto empilhado com as toras
    arm_out(I, X + 1, Y + 3, L=5)
    head(I, X, Y + 3)
    posts = [(x0, y1), (x1, y1), (x1, y0 + 0.05)]
    for (tx, ty) in posts:
        A, B = I.P(tx, ty, zp), I.P(tx, ty, ze + 1)
        I.line(A, B, WOOD[3]); I.line((A[0] + 1, A[1]), (B[0] + 1, B[1]), WOOD[2])
    I.gable_roof_x(x0, y0, x1, y1, ze, zr, over=0.1, front_fn=gore_roof(True), back_fn=hide_roof(False),
                   gable_fn=lambda x, y: HIDEP[0] if (x + y) % 5 == 0 else HIDEP[2] if x % 3 else HIDEP[1])
    I.outline()
    X, Y = I.P(x0 + 0.3, y1 + 0.1, ze)                                              # pendurado na beira
    hx, hy = hanging_body(I, X, int(Y), f, k=0, chain_len=1)
    ym = (y0 + y1) / 2
    X, Y = I.P(x1 + 0.1, ym, zr)
    pennant_mast(I, X, Y + 1, f, h=12, k=2, horse=True)
    impaled(I, *I.P(1.92, 0.42, 0))
    def dust(ex, ey, d, x, y):
        h = hsh(x + 5, y)
        if d > 0.6 and h < 0.55: return None
        if d < 0.45 + 0.3 * hsh(x, y + 2): return GORE[2] if h > 0.6 else GORE[1] if h > 0.2 else GORE[3]
        return CUT[2] if h > 0.7 else CUT[1] if h > 0.3 else CUT[0]
    ell(I, 1.42, 1.86, 0.4, 0, dust)
    sx, sy = I.P(1.42, 1.86, 0)
    def victim(J):
        saw_horse(J, sx, sy, f, w=9, cut=CUT, saw=False)
        sawn_body(J, sx, sy, f)
    HH.overlay(I, victim)
    cx_, cy_ = I.P(2.02, 1.22, 0)
    chopping_block(I, cx_, cy_, f)
    limb_heap(I, cx_ - 6, cy_ + 4)
    hide_sign(I, -0.12, 1.78, 'axe', z=13, f=f)
    I.outline()
    falling_drop(I, hx, hy, I.P(x0 + 0.3, y1 + 0.1, 0)[1], f)
    saw_spray(I, sx, sy, f)
    blood_pool(I, cx_, cy_ + 2, w=4, seed=1)
    blood_pool(I, cx_ - 6, cy_ + 4, w=6, seed=2)
    blood_pool(I, *I.P(x0 + 0.25, y1 + 0.2, 0), w=3, seed=3)
    X, Y = I.P(1.92, 0.42, 0)
    blood_pool(I, X, Y + 1, w=3, seed=4)
    sx_, sy_ = I.P(1.05, 1.05)
    I.shadow(sx_, sy_, 32, 13, 0.4)
    return I


# ----------------------------------------------------------------------------- mineracao
def _stone_box(seed=0):
    face = arena_face([], base=3, seed=seed)
    return boxf(face, 0.7), boxf(face, -0.7)


VASTRAK_MINE = {
    'collar': _stone_box(1),
    'rim': (RS[4], RS[3]), 'wall': (RS[2], RS[1]),
    'glow': [VFIRE[0], VFIRE[1], VFIRE[2], VFIRE[3]],
    'leg': (WOOD[4], WOOD[2], BONE[2]), 'brace': WOOD[3], 'iron': IRONG[4],
    'plat': (lambda u, v, x, y: WOOD[3], lambda u, v, x, y: WOOD[2], WOOD[4]),
    'wheel': (BONE[3], BONE[1], WOOD[2]), 'rope': (110, 80, 70),
    'bucket': (WOOD[3], WOOD[2]), 'ore': (VFIRE[3], VFIRE[4]), 'tie': WOOD[2],
    'slag': (RS[1], RS[2], RS[4]),
}


def mineracao(f):
    """Mina de Vastrak: o poço com guindaste em arenito sobre crânios, torre de vigas de madeira com roda
    de osso, brilho de sangue lá do fundo, crânios de cavalo e flâmula no alto, carrinho, escória,
    estaca com crânio e a placa de pele."""
    I = Iso(2, 76)
    M = VASTRAK_MINE
    pts = HH.shaft_mine(I, f, M, behind=lambda L: skull_stake(L, *L.P(1.3, 0.15, 0), h=14))
    tx, ty = pts['top']
    HH.overlay(I, lambda L: horse_skull(L, tx - 7, ty - 3))
    def front(L):
        HH.rails_cart(L, f, M)
        HH.slag_heap(L, *L.P(1.4, 1.72, 0), M, seed=3)
        skull_stake(L, *L.P(0.2, 1.3, 0), h=14)
        bone_pile(L, *L.P(1.0, 1.95, 0), n=5, seed=7)
        hide_sign(L, 2.0, 1.3, 'pick', z=12, f=f)
    HH.overlay(I, front)
    px, py = pts['pit']
    for k in range(3):
        ph = ((f + k * 3) % FR) / FR
        I.px(px - 3 + k * 3 + int(ph * 2), py - 2 - ph * 18, VFIRE[4] if ph < 0.5 else VFIRE[3])
    pennant_mast(I, tx + 3, ty - 1, f, h=10, k=2)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 12, 0.4)
    return I


# ----------------------------------------------------------------------------- moinho
def moinho(f):
    """Moinho de Vastrak: torre redonda de arenito sobre crânios, telhado cônico de pele com flâmula, velas de
    pele esfolada esticadas em armações de madeira, cubo de osso; ossos e sacos para moer."""
    I = Iso(2, 84)
    cx, cy, R, H = 1.0, 0.95, 0.44, 34
    face = arena_face([(3, 8, 5, lambda k: 'door' if k == 1 else None), (14, 6, 3, lambda k: 'dark' if k == 2 else None),
                       (24, 6, 3, lambda k: 'fire' if k == 1 else None)], period=circ(R) / 3, cornices=(12, 22, 33), f=f)
    drum(I, cx, cy, R, 0, H, face)
    ap = cone(I, cx, cy, R + 0.08, H, H + 12, skin_cone_fn(f))
    I.outline()
    pennant_mast(I, ap[0], ap[1] + 2, f, h=7, k=1)
    bone_pile(I, *I.P(1.75, 1.15, 0), n=8, seed=2)
    sack(I, 1.6, 0.45)
    hide_sign(I, 2.0, 1.0, 'wheat', z=12, f=f)
    I.outline()
    hx, hy = I.P(cx, cy + R + 0.1, 30)
    rot = f * (90 / FR)
    for k in range(4):
        a = math.radians(45 + rot + k * 90); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        for t in range(2, 23):
            I.px(hx + ux * t, hy + uy * t, WOOD[4] if t % 2 else WOOD[3])
            if t > 5:
                for s in range(1, 6):
                    c = HIDEP[3] if s < 3 else HIDEP[2]
                    if t % 5 == 0 or s == 5: c = WOOD[3]
                    elif (t + s) % 6 == 0: c = HIDEP[0]
                    elif hsh(t + k * 31, s) > 0.88: c = BLOOD[1]
                    I.px(hx + ux * t + px * s, hy + uy * t + py * s, c)
        I.px(hx + ux * 23, hy + uy * 23, BONE[3])
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = dx * dx + dy * dy
            if d <= 9: I.px(hx + dx, hy + dy, BONE[2] if d > 4 else (BONE[3] if d > 1 else DARKIN))
    I.outline()
    sx_, sy_ = I.P(1.1, 1.1)
    I.shadow(sx_, sy_, 28, 12, 0.4)
    return I


# ============================================================================= Chefatura
def arquearia(f):
    """Campo dos Lançadores: arquibancada reta de arenito em degraus com a plateia de crânios e toldo de pele,
    pista de areia com alvos (corpos em X) queimando, dardos em brasa voando, suporte de lanças, braseiro."""
    I = Iso(3, 70)
    x0, x1 = 0.25, 2.75
    sand = sand_fn(5, blood=0.94)
    I.fill(I.poly([I.P(0.6, 1.42, 0), I.P(2.95, 1.42, 0), I.P(2.95, 2.95, 0), I.P(0.6, 2.95, 0)]),
           lambda x, y: sand(0, 0, 0.5, x, y))
    steps = [(0.22, 0.48, 17), (0.48, 0.74, 13), (0.74, 1.0, 9), (1.0, 1.24, 5)]
    Lx = (x1 - x0) * 16 * 1.118
    for k, (ya, yb, z) in enumerate(steps):
        last = k == len(steps) - 1
        fl = arena_face([(0, 4, 3, lambda kk: 'dark' if kk % 3 == 1 else None)] if not last else [],
                        period=Lx / 7, cornices=(z - 1,), base=3 if last else 0, f=f, seed=k)
        fr = arena_face([], cornices=(z - 1,), base=3 if last else 0, f=f, seed=k + 4)
        I.box(x0, ya, x1, yb, 0, z, boxf(fl, 0.7), boxf(fr, -0.7), top=lambda x, y, k=k: RS[4] if k % 2 else RS[3])
    for k, (ya, yb, z) in enumerate(steps[:-1]):
        n = 11
        for i in range(n):
            if hsh(i, k + 9) < 0.15: continue
            X, Y = I.P(x0 + 0.12 + (x1 - x0 - 0.24) * i / (n - 1), yb - 0.07, z)
            tiny_skull(I, X, Y)
    for tx in (x0 + 0.04, (x0 + x1) / 2, x1 - 0.04):
        A, B = I.P(tx, 0.22, 17), I.P(tx, 0.22, 27)
        I.line(A, B, WOOD[3])
        A, B = I.P(tx, 0.62, 13), I.P(tx, 0.62, 22)
        I.line(A, B, WOOD[3])
    lean_hide(I, x0, 0.2, x1, 0.62, 27, 22, over=0.05)
    I.outline()
    for k, tx in enumerate((x0 + 0.04, x1 - 0.04)):
        X, Y = I.P(tx, 0.2, 27)
        pennant_mast(I, X, Y, f, h=9, k=k * 3, horse=(k == 1))
    spear_rack(I, 0.45, 1.75)
    bx, by = brazier(I, 2.85, 1.55, f, seed=3)
    targets = [(1.15, 2.65), (1.95, 2.65), (2.75, 2.65)]
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        corpse_x(I, X, Y, f)
        red_fire(I, X, Y - 6, f, w=2, h=7, seed=k * 5)
        javelin(I, X + 6, Y - 6, 205, L=7, lit=False)
        javelin(I, X - 7, Y - 10, -15, L=6, lit=False)
    hide_sign(I, 0.25, 2.6, 'flame', z=13, f=f)
    I.outline()
    sX, sY = I.P(0.75, 1.75, 14)
    tX, tY = I.P(1.15, 2.65, 10)
    t = f / FR
    def at(tt):
        return sX + (tX - sX) * tt, sY + (tY - sY) * tt - 12 * 4 * tt * (1 - tt)
    for k in range(6, -1, -1):
        tt = t - k * 0.035
        if tt < 0: continue
        qx, qy = at(tt)
        c = VFIRE[4] if k == 0 else VFIRE[3] if k < 2 else VFIRE[2] if k < 4 else VFIRE[1]
        I.px(qx, qy, c)
        if k < 2: I.px(qx, qy - 1, VFIRE[2]); I.px(qx + 1, qy, VFIRE[2])
    for (tx, ty) in targets:
        X, Y = I.P(tx, ty, 0)
        blood_pool(I, X, Y + 1, w=4, seed=int(tx * 10))
    for k, (tx, ty) in enumerate(targets):
        X, Y = I.P(tx, ty, 0)
        dark_smoke(I, X, Y - 15, (f + k * 3) % FR, n=2, rise=12, drift=4, size=1.8)
    dark_smoke(I, bx, by - 9, f, n=2, rise=10, drift=3, size=1.5)
    sx_, sy_ = I.P(1.5, 1.2)
    I.shadow(sx_, sy_, 42, 16, 0.4)
    return I


def estabulo(f):
    """Jaulário das Feras: muro baixo e comprido de arenito com grandes arcos-boca gradeados (cães de guerra
    lá dentro, olhos vermelhos), toldo de pele em uma água, pátio cercado de estacas com crânios,
    cães de guerra esfolados, cocho de sangue, carcaça no gancho."""
    I = Iso(3, 64)
    x0, y0, x1, y1 = 0.3, 0.3, 2.65, 1.02
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    fl = arena_face([(3, 11, 9, 'beast')], period=L / 4, cornices=(16,), f=f)
    fr = arena_face([(3, 11, 9, 'beast')], period=Lr, cornices=(16,), f=f, seed=2)
    I.box(x0, y0, x1, y1, 0, 17, boxf(fl, 0.7), boxf(fr, -0.7), top=lambda x, y: RS[3])
    lean_hide(I, x0, y0, x1, y1, 26, 17, over=0.14)
    I.outline()
    X, Y = I.P(x0 - 0.1, y0 - 0.14, 26)
    pennant_mast(I, X, Y + 1, f, h=12, k=2, horse=True)
    gibbet(I, 2.9, 0.75, f)
    stake_fence(I, (2.82, 1.35), (2.82, 2.8))
    stone_trough(I, 2.25, 1.5, f)
    hound(I, *I.P(1.05, 1.85, 0), f, k=0)
    hound(I, *I.P(1.95, 2.2, 0), f, k=3, lying=True, flip=True)
    stake_fence(I, (0.3, 1.35), (0.3, 2.8))
    stake_fence(I, (0.3, 2.8), (2.82, 2.8), k0=1)
    hide_sign(I, 0.12, 2.98, 'paw', z=13, f=f)
    I.outline()
    for (tx, ty, s) in ((1.55, 2.45, 1), (2.45, 2.5, 4)):
        bone_pile(I, *I.P(tx, ty, 0), n=3, seed=s)
    X, Y = I.P(2.9, 0.75, 0)
    blood_pool(I, X - 6, Y + 2, w=3, seed=5)
    sx_, sy_ = I.P(1.5, 0.9)
    I.shadow(sx_, sy_, 42, 13, 0.4)
    return I


def torre(f):
    """Torre de vigia: cilindro alto de arenito sobre crânios, arcos-boca em três andares, coroa mais larga com
    estacas, braseiro de fogo de sangue no topo, mastro com flâmula e crânio de cavalo, cabeças penduradas."""
    I = Iso(1, 100)
    cx, cy, R, H = 0.5, 0.5, 0.33, 44
    face = arena_face([(3, 8, 5, lambda k: 'door' if k == 1 else None), (15, 6, 3, lambda k: 'dark' if k == 1 else None),
                       (27, 6, 3, lambda k: 'fire' if k == 1 else None)], period=circ(R) / 3, cornices=(13, 25, 37), f=f)
    drum(I, cx, cy, R, 0, H, face)
    crown = arena_face([], cornices=(4,), base=0, f=f, seed=3)
    drum(I, cx, cy, 0.43, H, H + 5, crown)
    I.outline()
    X, Y = rim_point(I, cx, cy, 0.38, -1.3, H + 5)
    pennant_mast(I, X, Y, f, h=14, k=1, horse=True)
    rim_stakes(I, cx, cy, 0.42, H + 5, far=True, every=3, seed=1)
    bx, by = iron_bowl_fire(I, cx, cy, f, z=H + 5, pal=VPAL, seed=2, legs=LEGS)
    rim_stakes(I, cx, cy, 0.42, H + 5, every=3, seed=2)
    hx1, hy1 = rim_point(I, cx, cy, 0.43, 2.0, H)
    hanging_head(I, hx1, hy1 + 1, f, k=1, chain_len=5)
    hx2, hy2 = rim_point(I, cx, cy, 0.43, 0.2, H)
    hanging_head(I, hx2, hy2 + 1, f, k=2, chain_len=3)
    I.outline()
    falling_drop(I, hx1, hy1 + 13, I.P(0.1, 1.0, 0)[1], f, 3)
    dark_smoke(I, bx, by - 9, f, n=3, rise=14, drift=4, size=2.0)
    X, Y = I.P(0.2, 1.0, 0)
    blood_pool(I, X, Y - 1, w=2, seed=4)
    sx_, sy_ = I.P(0.55, 0.55)
    I.shadow(sx_, sy_, 15, 7, 0.4)
    return I


def templo(f):
    """Templo de Sangue: três tambores de arenito em degraus (jaulas embaixo, nichos de fogo no meio), escadaria
    na frente com sangue descendo pelo meio, fogueira de sangue no topo, dois mastros com flâmulas e
    crânios de cavalo, pilhas de crânios e braseiros ao pé da escada."""
    I = Iso(2, 104)
    cx, cy = 1.0, 0.95
    tiers = [(0.84, 0, 13), (0.64, 13, 24), (0.45, 24, 34)]
    for k, (R, z0, z1) in enumerate(tiers):
        if k == 0: face = arena_face([(3, 8, 5, 'cage')], period=circ(R) / 5, cornices=(12,), f=f, seed=k)
        elif k == 1: face = arena_face([(1, 8, 5, 'fire')], period=circ(R) / 4, cornices=(10,), base=0, f=f, seed=k)
        else: face = arena_face([(1, 7, 3, 'dark')], period=circ(R) / 3, cornices=(9,), base=0, f=f, seed=k)
        drum(I, cx, cy, R, z0, z1, face)
    I.outline()
    for th, k in ((3.35, 0), (5.45, 3)):
        X, Y = rim_point(I, cx, cy, 0.38, th, 34)
        pennant_mast(I, X, Y, f, h=20, k=k, horse=True)
    def Rz(z):
        return 0.84 if z < 13 else 0.64 if z < 24 else 0.45
    n = 17
    for i in range(n):
        z = 2 * i
        yo = cy + 1.1 - 0.6 * (z / 34)
        yi = cy + Rz(z) - 0.04
        xa, xb = cx - 0.12, cx + 0.12
        xc = I.P(cx, (yi + yo) / 2, z + 2)[0]
        I.box(xa, yi, xb, yo, z, z + 2,
              lambda u, v, x, y: BLOOD[2] if abs(u - 2.15) < 0.9 else RS[2],
              lambda u, v, x, y: RS[1],
              top=lambda x, y, xc=xc: BLOOD[2] if abs(x + 0.5 - xc) < 1.1 else RS[4])
    I.outline()
    Fx, Fy = I.P(cx, cy, 34)
    ell(I, cx, cy, 0.2, 34, lambda ex, ey, d, x, y: IRONG[3] if d > 0.55 else VFIRE[1])
    red_fire(I, Fx, Fy, f, w=5, h=15, seed=2)
    skull_pile(I, *I.P(0.25, 1.75, 0), rows=(3, 2, 1))
    skull_pile(I, *I.P(1.75, 0.3, 0), rows=(3, 2, 1))
    b1 = brazier(I, 0.55, 2.0, f, seed=1)
    b2 = brazier(I, 1.45, 2.0, f, seed=5)
    I.outline()
    X, Y = I.P(cx, cy + 1.15, 0)
    blood_pool(I, X, Y + 1, w=4, seed=3)
    dark_smoke(I, Fx, Fy - 15, f, n=4, rise=18, drift=5, size=2.4)
    for k in range(3):
        ph = ((f + k * 3) % FR) / FR
        I.px(Fx - 2 + k * 2 + int(ph * 3), Fy - 14 - ph * 14, VFIRE[4] if ph < 0.5 else VFIRE[3])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


def ferraria(f):
    """Forja de Guerra: oficina de arenito com a fornalha num grande arco-boca em brasa, chaminé redonda de
    arenito cuspindo fumaça e faíscas, bigorna num toco com a lâmina em brasa, cocho de sangue para
    temperar, suporte de lanças, crânio de cavalo sobre a fornalha, placa de pele."""
    I = Iso(2, 84)
    ccx, ccy, cr = 1.12, 0.42, 0.24
    chim = arena_face([(30, 5, 3, lambda k: 'fire' if k == 1 else None)], period=circ(cr) / 3, cornices=(12, 24, 41), f=f)
    def chim_top(ex, ey, d, x, y):
        return rtick(f) if d < 0.25 else VFIRE[2] if d < 0.5 else VFIRE[1] if d < 0.7 else RS[4]
    drum(I, ccx, ccy, cr, 0, 42, chim, top=chim_top)
    x0, y0, x1, y1 = 0.22, 0.62, 1.45, 1.5
    L = (x1 - x0) * 16 * 1.118
    Lr = (y1 - y0) * 16 * 1.118
    fl = arena_face([(3, 13, 9, 'fire')], period=L, cornices=(19,), f=f)
    fr = arena_face([(6, 6, 3, 'fire')], period=Lr, cornices=(19,), f=f, seed=3)
    I.box(x0, y0, x1, y1, 0, 20, boxf(fl, 0.7), boxf(fr, -0.7), top=lambda x, y: RS[3])
    I.outline()
    for (a, b) in (((x0, y1), (x1, y1)), ((x1, y1), (x1, y0))):
        n = 7
        for i in range(n + 1):
            X, Y = I.P(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, 20)
            for j in range(3 + i % 2): I.px(X, Y - j, WOOD[4] if j < 2 + i % 2 else WOOD[5])
    X, Y = I.P((x0 + x1) / 2, y1, 18)
    horse_skull(I, X - 4, Y)
    Cx, Cy = I.P(ccx, ccy, 42)
    stump_anvil(I, *I.P(0.55, 1.95, 0), f)
    stone_trough(I, 1.55, 1.85, f, w=0.15)
    spear_rack(I, 1.9, 0.6)
    hide_sign(I, 1.98, 1.05, 'anvil', z=13, f=f)
    I.outline()
    dark_smoke(I, Cx, Cy - 3, f, n=5, rise=22, drift=6, size=3.0)
    for k in range(4):
        ph = ((f + k * 2) % FR) / FR
        I.px(Cx - 2 + k + int(ph * 4), Cy - 3 - ph * 18, VFIRE[4] if ph < 0.5 else VFIRE[3])
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 30, 13, 0.4)
    return I


PAPER = [(190, 170, 130), (226, 214, 180)]
SOOT = [(34, 22, 24), (54, 36, 34)]
ROBE = [(44, 38, 62), (70, 60, 96), (96, 86, 128)]


def jag_top(H, seed, breach=None, amp=4):
    """Topo quebrado de um muro em ruína; breach = (u0, u1, altura mínima) abre um rombo em V."""
    def t(u):
        h = H - amp * hsh(int(u / 3), seed) - 2 * hsh(int(u), seed + 1)
        if breach:
            b0, b1, low = breach
            if b0 < u < b1:
                m, w = (b0 + b1) / 2, (b1 - b0) / 2
                h = min(h, low + (H - low) * (abs(u - m) / w) ** 1.6 + 2 * hsh(int(u), seed + 2))
        return h
    return t


def ruin(face, top, seed=0):
    """Muro em ruína: corta o topo pelo contorno quebrado, aresta clara na quebra, fuligem de incêndio."""
    def fn(u, v, s):
        t = top(u)
        if v > t: return None
        if v > t - 1: return RS[5] if s > -0.3 else RS[4]
        c = face(u, v, s)
        if c is not None and v > 4 and hsh(int(u / 2) + seed, int(v / 3)) > 0.62 and (v > t - 7 or hsh(int(u), seed) > 0.7):
            return SOOT[0] if hsh(int(u), int(v) + seed) > 0.5 else SOOT[1]
        return c
    return fn


def burnt_shelf(du, dv, ow, oh, k, f):
    """Estante queimada: prateleiras carbonizadas, poucos livros sobrando, brasa no pé."""
    if dv < 1.5: return VFIRE[2] if (int(du * 2) + f + k) % 3 == 0 else VFIRE[1]
    if int(dv) % 4 == 0: return WOOD[1]
    spine = int(math.floor(du + ow / 2)) + (int(dv) // 4) * 3
    if hsh(spine, k + 11) > 0.55: return SOOT[0]
    return BOOKC[spine % len(BOOKC)]


def book_pyre(I, X, Y, f):
    """Fogueira de livros e pergaminhos no chão, ardendo em fogo de sangue, com páginas voando."""
    for j in range(7):
        w = 10 - j * 1.4
        for i in range(int(-w), int(w) + 1):
            h = hsh(i + 20, j)
            c = BOOKC[int(h * len(BOOKC))] if h < 0.75 else PAPER[1] if h < 0.88 else SOOT[0]
            I.px(X + i, Y - j, c)
    red_fire(I, X, Y - 4, f, w=5, h=17, seed=3)
    red_fire(I, X - 6, Y - 1, (f + 3) % FR, w=3, h=9, seed=7)
    red_fire(I, X + 6, Y - 1, (f + 5) % FR, w=3, h=10, seed=9)


def flying_pages(I, X, Y, f, n=5):
    for k in range(n):
        ph = ((f + k * 1.6) % FR) / FR
        x = X + (k - 2) * 4 + math.sin(k * 2 + ph * 6) * 3
        y = Y - 8 - ph * 34
        I.px(x, y, PAPER[1]); I.px(x + 1, y, PAPER[0] if ph < 0.6 else VFIRE[3])
        if ph > 0.5: I.px(x + 1, y + 1, VFIRE[2])


MAGE = ["...h.", "..hh.", ".hhh.", "hhhhh", ".fFf.", "rRRRr", "rRBRr", ".RRR.", ".RtR.", ".RRR."]


def impaled_mage(I, x, y, f, k=0):
    """Feiticeiro capturado (manto azulado, chapéu pontudo) empalado numa estaca, cajado quebrado no chão."""
    for j in range(18): I.px(x, y - j, WOOD[3] if j % 3 else WOOD[2])
    stamp(I, x, y - 9, MAGE, {'h': ROBE[0], 'f': CORPSE[2], 'F': CORPSE[3], 'R': ROBE[1], 'r': ROBE[0],
                              'B': GORE[2], 't': GORE[3]})
    I.px(x, y - 20, WOOD[2]); I.px(x, y - 21, GORE[2])
    falling_drop(I, x, y - 9, y, f, k)
    I.line((x + 3, y + 1), (x + 8, y - 1), WOOD[3]); I.line((x + 10, y - 2), (x + 13, y - 3), WOOD[3])
    I.px(x + 14, y - 4, CYAN[1]); I.px(x + 14, y - 3, CYAN[0]); I.px(x + 9, y - 1, CYAN[2])


def biblioteca(f):
    """Biblioteca Destruída (Vastrak odeia magia): rotunda de arenito em ruínas, sem teto, topo quebrado e
    um rombo na frente, fuligem do incêndio, estantes queimadas por dentro; lá no meio uma fogueira de
    livros e pergaminhos em fogo de sangue com páginas voando nas brasas; entulho e livros espalhados,
    um feiticeiro empalado com o cajado quebrado, e a placa do livro riscada com sangue."""
    I = Iso(2, 104)
    cx, cy, R, H = 1.0, 0.95, 0.8, 28
    C = circ(R)
    inner = arena_face([(3, 10, 5, 'burnt'), (16, 9, 5, 'burnt')], period=C / 5, cornices=(14,), f=f, seed=5)
    def far_top(u):                                                                # entalhes fundos no fundo
        h = H - 3 * hsh(int(u / 3), 7) - 2 * hsh(int(u), 8)
        for (m, w, d) in ((C * 0.3, 5, 11), (C * 0.62, 4, 8), (C * 0.85, 3, 6)):
            if abs(u - m) < w: h = min(h, H - d + 1.5 * abs(u - m))
        return h
    cyl_wall(I, cx, cy, R, 0, H, ruin(inner, far_top, 1), far=True)
    for (th, z1) in ((3.55, H + 9), (5.2, H + 6)):                                    # pedaços de pilar de pé
        tx, ty = cx + R * math.cos(th), cy + R * math.sin(th)
        col = arena_face([], base=3, seed=int(th * 10))
        def ctop(u, v, s, z1=z1, col=col):
            if v > z1 - 1 - (2 if u > 2 else 0): return None
            return col(u, v, s)
        I.box(tx - 0.07, ty - 0.07, tx + 0.07, ty + 0.07, 0, z1, boxf(ctop, 0.7), boxf(ctop, -0.7),
              top=lambda x, y: RS[5])
    def ash(ex, ey, d, x, y):
        h = hsh(x, y + 3)
        if h > 0.93: return VFIRE[2] if (x + y + f) % 3 else VFIRE[3]
        return SOOT[1] if h > 0.45 else (78, 60, 56) if h > 0.15 else PAPER[0]
    ell(I, cx, cy, R - 0.03, 0, ash)
    X, Y = I.P(cx - 0.05, cy - 0.05, 0)
    book_pyre(I, X, Y, f)
    red_fire(I, X + 1, Y - 8, (f + 2) % FR, w=4, h=20, seed=5)
    face = arena_face([(3, 10, 5, lambda k: 'dark' if k == 1 else 'burnt'), (16, 9, 5, 'burnt')], period=C / 5,
                      cornices=(14,), f=f)
    b0, b1 = C * 0.4, C * 0.76
    cyl_wall(I, cx, cy, R, 0, H, ruin(face, jag_top(18, 3, (b0, b1, 3), amp=7), 2))
    for k in range(26):                                                              # entulho do rombo
        u = b0 + (b1 - b0) * hsh(k, 1)
        X, Y = cyl_point(I, cx, cy, R, u, 0)
        X += (hsh(k, 2) - 0.3) * 6; Y += 1 + hsh(k, 3) * 6
        c = RS[3 + int(hsh(k, 4) * 3) % 3]
        I.px(X, Y, c); I.px(X + 1, Y, RS[2]); I.px(X, Y - 1, RS[min(5, 4 + int(hsh(k, 5) * 2))])
    for k in range(7):                                                               # livros espalhados
        X, Y = I.P(0.4 + hsh(k, 6) * 1.5, 1.75 + hsh(k, 7) * 0.25, 0)
        c = BOOKC[k % len(BOOKC)]
        I.px(X, Y, c); I.px(X + 1, Y, c); I.px(X, Y - 1, PAPER[1])
    I.outline()
    impaled_mage(I, *I.P(1.85, 1.6, 0), f)
    skull_pile(I, *I.P(1.95, 0.7, 0), rows=(3, 2, 1))
    hide_sign(I, 0.15, 1.9, 'book', z=13, f=f)
    sx, sy = I.P(0.15, 1.9, 0)
    bx, by = sx + 1, sy - 13 + 1
    I.line((bx + 1, by + 1), (bx + 9, by + 9), BLOOD[2]); I.line((bx + 9, by + 1), (bx + 1, by + 9), BLOOD[2])
    I.outline()
    X, Y = I.P(cx - 0.05, cy - 0.05, 0)
    flying_pages(I, X, Y - 10, f)
    dark_smoke(I, X, Y - 22, f, n=5, rise=26, drift=6, size=3.0)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


def skull_throne(I, cx, cy, z, f):
    """O Trono de Crânios, virado para a frente-esquerda: degrau de crânios, encosto alto com moldura de ossos e
    painel de pele carmim costurada, coroa de crânios e crânios de cavalo, assento carmim, braços de osso."""
    tx0, tx1, ty0, ty1 = cx - 0.3, cx + 0.26, cy - 0.22, cy + 0.2
    I.box(tx0 - 0.05, ty0 - 0.03, tx1 + 0.05, ty1 + 0.1, z, z + 3, lambda u, v, x, y: bone_course(u, v, 0.7),
          lambda u, v, x, y: bone_course(u, v, -0.7), top=lambda x, y: RS[3])
    zb = z + 3
    def panel(lit):
        def fn(u, v, x, y):
            if int(u) % 5 == 0: return CRIM[1] if int(v) % 2 else CRIM[2 if lit else 1]
            return CRIM[3 if lit else 2] if hsh(int(u / 5), int(v / 4)) > 0.2 else CRIM[2]
        return fn
    bb = (tx0, ty0, tx1, ty0 + 0.12, zb, zb + 28)
    I.box(*bb, panel(True), lambda u, v, x, y: BONE[1] if int(v) % 3 else BONE[0], top=lambda x, y: BONE[2])
    Lb = (tx1 - tx0) * 16 * 1.118
    def frame(u, v, w, h):
        if u < 2 or u >= w - 2 or v >= h - 2: return BONE[3] if (int(v) + int(u)) % 3 else BONE[2]
        return None
    I.wall_paint(*bb, 'left', 0, Lb, 0, 28, frame)
    I.box(tx0, ty0 + 0.12, tx1, ty1, zb, zb + 6, lambda u, v, x, y: bone_course(u, min(v, 2.9), 0.7) if v < 3 else CRIM[3],
          lambda u, v, x, y: CRIM[1], top=lambda x, y: CRIM[4] if (x + y) % 5 == 0 else CRIM[3])
    for ax0, ax1 in ((tx0, tx0 + 0.07), (tx1 - 0.07, tx1)):
        I.box(ax0, ty0 + 0.12, ax1, ty1, zb + 6, zb + 11, lambda u, v, x, y: BONE[3] if v > 3 else BONE[2],
              lambda u, v, x, y: BONE[1], top=lambda x, y: BONE[3])
        X, Y = I.P((ax0 + ax1) / 2, ty1, zb + 11)
        skull(I, X, Y + 1, 4)
    for k, t in enumerate((0.18, 0.5, 0.82)):
        X, Y = I.P(tx0 + (tx1 - tx0) * t, ty0 + 0.06, zb + 28)
        skull(I, X, Y - (2 if k == 1 else 0), 5 if k == 1 else 4)
    X, Y = I.P((tx0 + tx1) / 2, ty0 + 0.12, zb + 17)
    for j in range(5): I.px(X, Y + j, BONE[3] if j % 2 else BONE[2])
    for i in (-2, 2): I.px(X + i, Y + 2, BONE[2])
    return I.P((tx0 + tx1) / 2, ty1 + 0.1, z)


def altar(f):
    """Altar de Vastrak: o Trono de Crânios num estrado redondo de arenito em dois degraus sobre crânios, com
    canaletas de sangue descendo, montes de crânios aos pés do trono, mastros com flâmulas e crânios de
    cavalo atrás, braseiros de fogo de sangue e cabeças em estacas na frente."""
    I = Iso(2, 96)
    cx, cy = 1.0, 0.98
    drum(I, cx, cy, 0.86, 0, 4, arena_face([], base=4, f=f))
    R2 = 0.64
    up = arena_face([], cornices=(5,), base=0, f=f, seed=2)
    mid = circ(R2) / 2
    def dais(u, v, s):
        if abs(u - mid) < 1.2: return BLOOD[2] if v < 5 else BLOOD[1]
        return up(u, v, s)
    drum(I, cx, cy, R2, 4, 10, dais)
    X, Y = cyl_point(I, cx, cy, 0.86, circ(0.86) / 2, 4)
    for j in range(5): I.px(X, Y + j - 1, BLOOD[2]); I.px(X + 1, Y + j - 1, BLOOD[1])
    I.outline()
    for th, k in ((3.5, 0), (5.3, 3)):
        X, Y = rim_point(I, cx, cy, 0.56, th, 10)
        pennant_mast(I, X, Y, f, h=30, k=k, horse=True)
    feet = skull_throne(I, cx, cy, 10, f)
    I.outline()
    skull_pile(I, *I.P(cx - 0.5, cy + 0.3, 10), rows=(2, 1))
    skull_pile(I, *I.P(cx + 0.38, cy - 0.45, 10), rows=(2, 1))
    b1 = brazier(I, 0.15, 1.75, f, seed=1)
    b2 = brazier(I, 1.8, 0.2, f, seed=5)
    skull_stake(I, *I.P(0.75, 1.95, 0), h=12)
    skull_stake(I, *I.P(1.8, 1.55, 0), h=12)
    I.outline()
    for j in range(3): I.px(feet[0] - 1, feet[1] + j, BLOOD[2])
    X, Y = I.P(cx + 0.62, cy + 0.62, 0)
    blood_pool(I, X, Y + 2, w=4, seed=2)
    for k, b in enumerate((b1, b2)):
        dark_smoke(I, b[0], b[1] - 9, (f + k * 4) % FR, n=2, rise=10, drift=3, size=1.5)
    sx_, sy_ = I.P(1.0, 1.0)
    I.shadow(sx_, sy_, 32, 14, 0.4)
    return I


TRIBAL = {'centro': (centro, 3), 'casa': (casa, 2), 'serraria': (serraria, 2), 'mineracao': (mineracao, 2),
          'moinho': (moinho, 2), 'quartel': (quartel, 3)}
CHEF = {'arquearia': (arquearia, 3), 'estabulo': (estabulo, 3), 'torre': (torre, 1), 'templo': (templo, 2),
        'ferraria': (ferraria, 2), 'biblioteca': (biblioteca, 2), 'altar': (altar, 2)}
ALL = dict(TRIBAL, **CHEF)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k in (sys.argv[2:] or list(ALL)):
        fn, n = ALL[k]
        im = V2.strip(fn, n)
        im.save(f'{out}/bld_vastrak_{k}.png')
        print(k, im.size)
