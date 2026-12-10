import troops as T, troops2 as T2, preview as P, pickle, sys
from tools import drop_specks
C = lambda fs: [drop_specks(T2.orphan_outline(f), 2) for f in fs]
D5 = ['n', 'ne', 'e', 'se', 's']; L5 = ['North', 'North-East', 'East', 'South-East', 'South']
D8 = ['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw']
out = {}
out['lanceiro_parado'] = [[C([T2.idle(d, 'lanceiro')])[0]] for d in D8]
out['lanceiro_andar'] = [C(T2.walk(d, 'lanceiro')) for d in D5]
out['lanceiro_atacar'] = [C(T2.lanc_attack(D)) for D in L5]
out['arqueiro_parado'] = [[C([T2.idle(d, 'arqueiro')])[0]] for d in D8]
out['arqueiro_andar'] = [C(T2.walk(d, 'arqueiro')) for d in D5]
out['arqueiro_atacar'] = [C(T2.arq_attack(D)) for D in L5]
out['batedor_parado'] = [C(T.bat_idle_strip(d)) for d in ['ne', 'e', 'se']]
out['batedor_andar'] = [C(T.bat_walk(d)) for d in ['ne', 'e', 'se']]
out['batedor_atacar'] = [C(T.bat_attack(d)) for d in ['ne', 'e', 'se']]
pickle.dump(out, open(sys.argv[1], 'wb'))
if len(sys.argv) > 2:
    for k, rows in out.items():
        cell = 74 if k.startswith('batedor') else (68 if 'atacar' in k else 50)
        P.gif(rows, k + '.gif', cell=cell, S=4, ms=110)
print('built')
