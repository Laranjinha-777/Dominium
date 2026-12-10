"""Tiras finais aprovadas do Lanceiro (romano) e do Arqueiro, nas 5 direções base."""
import pickle, sys
import numpy as np
import roman_hold2 as RH, roman_attack2 as RA, death as DT
import archer as AR, archer_atk2 as AA, archer_atk_s as AS, archer_death as AD
D = ['s', 'se', 'e', 'ne', 'n']
out = {
    'lanceiro': {'parado': {d: [RH.idle(d)] for d in D}, 'andar': {d: RH.walk(d) for d in D},
                 'atacar': {d: RA.attack(d) for d in D}, 'morrer': {d: DT.with_weapons(d) for d in D}},
    'arqueiro': {'parado': {d: [AR.idle(d)] for d in D}, 'andar': {d: AR.walk(d) for d in D},
                 'atacar': {d: (AS.attack() if d == 's' else AA.attack(d)) for d in D}, 'morrer': {d: AD.death(d) for d in D}},
}
pickle.dump(out, open(sys.argv[1], 'wb'))
for t, an in out.items():
    for a, dd in an.items():
        print(t, a, {d: (len(v), v[0].shape[:2]) for d, v in dd.items()})
