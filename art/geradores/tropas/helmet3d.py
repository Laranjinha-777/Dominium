"""Capacete do Batedor em qualquer direção, tirado do capacete de perfil aprovado (batedor_r3.helmet).

O desenho de perfil vira volumes: cúpula (meio elipsoide), aba dourada em anel com a pala na
frente, guarda-nuca atrás, jugulares dos dois lados e a crista como uma placa fina com o MESMO
contorno e as mesmas cerdas do perfil.  Cada ponto é projetado com a câmera das diagonais
(horse3d: giro YAW, elevação PHI, altura sem achatar) e o mais perto da câmera fica no pixel.

Coordenadas locais: x para a frente (para onde o rosto olha), y para cima, z para o lado que
aparece no perfil.  Origem: meio da cabeça na altura da aba (no perfil: coluna 35.5, linha 25)."""
import math
import numpy as np
import roman as R
import batedor_r3 as B
import horse3d as H3D
from warrior import rgb, TEAM

SC = B.SC
OUTL = B.OUTL
PX0, PY0 = 35.5, 25.0                                   # origem no quadro de perfil

# crista de perfil (coluna: linhas de cima a baixo), igual ao batedor_r3.helmet
COLS = {39: (15, 16), 38: (13, 17), 37: (12, 17), 36: (11, 17), 35: (11, 17), 34: (11, 17), 33: (12, 17),
        32: (12, 19), 31: (13, 20), 30: (14, 21), 29: (15, 23), 28: (17, 24), 27: (20, 24)}


def crest_tone(x, y):
    a, b = COLS[x]
    if y == a: return 0 if x <= 37 else 1
    if y == a + 1 and x <= 35: return 0 if x % 2 else 1
    if x >= 33 and y == b: return 2
    if x <= 29 and y >= b - 1: return 2 if x % 2 else 3
    return 1 if x % 2 == 0 else 2


def points():
    """Nuvem de pontos do capacete: (x, y, z, cor, normal) em coordenadas locais."""
    P = []
    # cúpula: meio elipsoide (frente/trás 5, altura 6, lado 4.6), apoiada na aba
    RX, RY, RZ = 5.0, 5.8, 4.6
    for i in range(0, 61):
        th = math.pi * i / 60                                # 0 = frente .. pi = trás
        for j in range(0, 31):
            ph = (math.pi / 2) * j / 30                      # 0 = na aba .. pi/2 = no alto
            for sgn in (1, -1):
                cp = math.cos(ph) ** 0.55
                x = RX * math.cos(th) * cp; z = sgn * RZ * math.sin(th) * cp; y = 0.6 + RY * math.sin(ph)
                n = np.array([x / RX ** 2, (y - 0.6) / RY ** 2, z / RZ ** 2]); n /= np.linalg.norm(n)
                P.append((x, y, z, 'dome', n))
    # friso gravado: uma faixa mais escura 2 px acima da aba
    # aba dourada: anel um pouco maior que a cúpula, com a pala na frente
    for i in range(0, 121):
        th = 2 * math.pi * i / 120
        for rr in (1.0, 1.06):
            x = (RX + 0.35) * rr * math.cos(th); z = (RZ + 0.35) * rr * math.sin(th)
            for y in (0.0, 0.5):
                P.append((x, y, z, 'brim', np.array([math.cos(th), 0.2, math.sin(th)])))
    for z in np.arange(-2.0, 2.01, 0.25):                   # pala na testa
        for y in (-0.5, 0.0):
            P.append((RX + 0.9, y, z, 'visor', np.array([1.0, 0.0, 0.0])))
    # guarda-nuca: aba larga atrás, caindo para trás e para baixo
    for th in np.linspace(math.pi * 0.62, math.pi * 1.38, 40):
        for k in np.linspace(0, 1, 9):
            r = 1.0 + 0.25 * k
            x = (RX + 0.2) * r * math.cos(th); z = (RZ + 0.2) * r * math.sin(th); y = -0.2 - 3.0 * k
            P.append((x, y, z, 'nape', np.array([math.cos(th), -0.3, math.sin(th)]) * (1 - 0.3 * k)))
    # jugulares: placas na bochecha, dos dois lados
    for sgn in (1, -1):
        for x in np.arange(0.2, 2.81, 0.25):
            for y in np.arange(-4.5, -0.2, 0.25):
                if y < -3.0 and x > 2.0: continue
                P.append((x, y, sgn * (RZ - 0.3), 'cheek', np.array([0.2, 0.0, sgn * 1.0])))
    # crista: placa fina (meia largura 0.7) com o contorno do perfil; suporte de bronze embaixo
    for X, (a, b) in COLS.items():
        for Y in range(a, b + 1):
            for fx in (0.25, 0.75):
                for fy in (0.25, 0.75):
                    x = X + fx - PX0; y = PY0 - (Y + fy) + 0.0
                    for z in np.linspace(-0.7, 0.7, 7):
                        P.append((x, y, z, ('crest', crest_tone(X, Y)), np.array([0, 0, 1.0 if z >= 0 else -1.0])))
    for X in range(33, 38):
        for fx in (0.25, 0.75):
            x = X + fx - PX0; y = PY0 - 18.5
            for z in (-0.6, 0.0, 0.6):
                P.append((x, y, z, ('holder', X), np.array([0, 1.0, 0])))
    return P


PTS = None


def render(dirn, anchor, yaw=None, kv=0.25, skip=('cheek',), crest_k=1.0, crest_w=1.0, taper=False):
    """Desenha o capacete; anchor = (coluna, linha) da origem (meio da cabeça na aba).

    kv: quanto a profundidade sobe na tela.  Menor que a do cavalo: a aba fica uma faixa estreita,
    como o chapéu do aldeão nas diagonais, e não desce por cima dos olhos.
    yaw: giro da cabeça (graus a partir do perfil); None = o mesmo do corpo.
    crest_k: altura da crista (1 = a do perfil)."""
    global PTS
    if PTS is None: PTS = points()
    if yaw is None: (fu, fv), (zu, zv) = H3D.basis(dirn)
    else:
        fu, fv = math.cos(math.radians(yaw)), -math.sin(math.radians(yaw)); zu, zv = fv, -fu
    KV = kv
    view = np.array([0.0, -math.sin(H3D.PHI), math.cos(H3D.PHI)])
    up = np.array([0.0, math.cos(H3D.PHI), math.sin(H3D.PHI)])
    Lw = -0.62 * np.array([1.0, 0, 0]) + 0.78 * up
    zb = {}
    ax, ay = anchor
    for x, y, z, kind, n in PTS:
        k0 = kind if isinstance(kind, str) else kind[0]
        if k0 in skip: continue
        if k0 == 'crest': y = 7.0 + (y - 7.0) * crest_k
        if k0 in ('crest', 'holder'):
            # taper: de frente/costas a crista abre em leque (fina no suporte, larga em cima)
            z = z * crest_w * ((0.35 + 0.65 * min(1.0, max(0.0, (y - 5.5) / 7.0))) if taper else 1.0)
        u = x * fu + z * zu; v = x * fv + z * zv
        X, Y = ax + u, ay - y - v * KV
        dep = v * math.cos(H3D.PHI) - y * math.sin(H3D.PHI)
        key = (int(math.floor(X)), int(math.floor(Y)))
        if key not in zb or dep < zb[key][0]:
            nw = np.array([n[0] * fu + n[2] * zu, n[1], n[0] * fv + n[2] * zv])
            zb[key] = (dep, kind, nw, y, x)
    px = {}
    ccols = {}
    for (X, Y), v in zb.items():
        if not isinstance(v[1], str) and v[1][0] == 'crest': ccols.setdefault(X, []).append(Y)
    for X in ccols: ccols[X].sort()
    for (X, Y), (dep, kind, nw, y, xl) in zb.items():
        lit = float(nw @ Lw) + 0.2 * max(0.0, float(-(nw @ view)))
        if kind == 'dome':
            t = 4 if lit > 0.75 else 3 if lit > 0.3 else 2 if lit > -0.15 else 1
            if 1.4 < y < 2.4: t = max(1, t - 1)                 # friso gravado
            col = SC[t]
        elif kind == 'brim': col = R.BRASS[2] if lit > 0.2 else R.BRASS[1]
        elif kind == 'visor': col = R.BRASS[1] if lit > -0.2 else R.BRASS[0]
        elif kind == 'nape':                                     # guarda-nuca: alto na luz, borda de baixo na sombra
            t = 3 if y > -1.3 else 2 if y > -2.5 else 1
            if lit < -0.45: t = max(1, t - 1)
            col = SC[t]
        elif kind == 'cheek': col = SC[3] if lit > 0.2 else SC[2] if lit > -0.3 else SC[1]
        elif kind[0] == 'crest':
            # cerdas como no perfil, mas contadas na tela (a crista encurtada não vira listra borrada)
            ys = ccols[X]; i = ys.index(Y); n = len(ys)
            if xl < -6.0: t = 1 if i == 0 else 2 if X % 2 else 3          # cauda caindo atrás
            elif i == 0: t = 0
            elif i == 1: t = 0 if X % 2 else 1
            elif i == n - 1 and xl > -2.0: t = 2                          # sombra junto do suporte
            else: t = 1 if X % 2 == 0 else 2
            col = TEAM[t]
        else: col = R.BRASS[2] if kind[1] in (34, 36) else R.BRASS[1]
        px[(X, Y)] = col
    return px


def paint(f, px):
    """Pinta o capacete com contorno (o rosto encosta sem contorno, como no perfil)."""
    h, w = f.shape[:2]
    for (x, y), c in px.items():
        if 0 <= x < w and 0 <= y < h: f[y, x] = (*c, 255)
    for (x, y) in px:
        for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Y = x + ex, y + ey
            if (X, Y) in px or not (0 <= X < w and 0 <= Y < h): continue
            if f[Y, X, 3] and rgb(f, Y, X) in B.SKINSET: continue
            f[Y, X] = (*OUTL, 255)
