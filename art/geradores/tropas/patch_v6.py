s = open('troops2.py', encoding='utf8').read()

helper = '''

# ------------------------------------------------------------------ nothing of the body may vanish
BODYC = set(T.SKINS) | set(T.SHIRT) | set(TEAM) | set(T.HAIR) | {(217, 150, 49), (234, 166, 50)}


def restore_lost(O, F, D, kind, legs_from=None, info=None):
    """O: villager frame, F: our frame, D: the villager frame dressed (same recolouring, axe and
    hat still there). Every body pixel of O (skin, shirt, overalls, hair, buttons) that is missing
    in F comes back from D, with the outline around it - except where the axe was, the hat rows
    and (side walks) the legs we redraw."""
    import lost_check as LC
    h, w = O.shape[:2]
    axe = LC.axe_mask(O, info) if info else np.zeros((h, w), bool)
    _, hd = remove_hat(O)
    top = hd['face_top'] + 2 if hd else 0
    out = F.copy(); back = []
    for y in range(top, h):
        if legs_from is not None and y >= legs_from: break
        for x in range(w):
            if O[y, x, 3] and not out[y, x, 3] and not axe[y, x] and rgb(O, y, x) in BODYC and D[y, x, 3]:
                out[y, x] = D[y, x]; back.append((y, x))
    for y, x in back:                                    # their outline
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                Y, X = y + dy, x + dx
                if 0 <= Y < h and 0 <= X < w and not out[Y, X, 3] and O[Y, X, 3] and rgb(O, Y, X) == OUTL and not axe[Y, X]:
                    out[Y, X] = (*OUTL, 255)
    return out
'''
s = s.replace("\n\ndef waist_of(img):", helper + "\n\ndef waist_of(img):", 1)

# walk: restore after the body is built (before the legs/weapons are judged)
old = '''    for k, (f, b0) in enumerate(S):
        b, hd = body(b0, d, kind, f, ft_force=(med if fts[k] < med - 1 else None))'''
assert old in s
s = s.replace(old, '''    for k, (f, b0) in enumerate(S):
        b, hd = body(b0, d, kind, f, ft_force=(med if fts[k] < med - 1 else None))
        Dd, _ = dress(f, d, 'lanceiro', ft_force=(med if fts[k] < med - 1 else None))
        key = (d, k + 1)
        info = None if (key in WALK and WALK[key] is None) else T.find_tool(f, WALK.get(key))
        legs_from = (hd['waist'] + 4) if (hd is not None and d not in ('n', 's')) else None
        b = restore_lost(f, b, Dd, kind, legs_from=legs_from, info=info)''')

# attack bodies: restore too
old = '''    b, hd = body(b0, d, kind, b0)
    b = orphan_outline(T.tools.clean_floating(b, None, maxn=16))
    return b, hd, hand'''
assert old in s
s = s.replace(old, '''    b, hd = body(b0, d, kind, b0)
    b = orphan_outline(T.tools.clean_floating(b, None, maxn=16))
    key = (D, i)
    info = None if (key in ATK and ATK[key] is None) else T.find_tool(load_atk(D, i), ATK.get(key))
    O = a0; Dd, _ = dress(O, d, 'lanceiro')
    if info is not None:                                 # axe mask in padded coordinates
        info = dict(info, head=[(y + oy, x + ox) for y, x in info['head']], H=(info['H'][0] + ox, info['H'][1] + oy),
                    u=info['u'], tip=(info['tip'][0] + ox, info['tip'][1] + oy), grip=(info['grip'][0] + ox, info['grip'][1] + oy))
    b = restore_lost(O, b, Dd, kind, info=info)
    return b, hd, hand''')
s = s.replace("from troops import (load_idle,", "from troops import (load_idle, find_tool,")
open('troops2.py', 'w', encoding='utf8').write(s)
print('ok')
