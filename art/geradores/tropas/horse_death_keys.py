"""Poses-chave da morte do cavalo B (relativas ao chão)."""
import horse_death as HD

KEYS = [
    # 0 de pé
    dict(head=0.05),
    # 1 se assusta: a frente sobe, as patas da frente saem do chão, a cabeça vai para cima
    dict(df=-2.5, dh=0.3, head=-0.35, ear=1, tail=0.6,
         legs=dict(fore_near=[(8.0, -18.0), (10.0, -10.5), (10.8, -5.2), (10.2, -2.6)],
                   fore_far=[(8.0, -18.0), (9.2, -10.0), (8.6, -5.0), (7.6, -2.8)])),
    # 2 as patas da frente dobram
    dict(df=3.0, dh=0.6, head=0.55, tail=0.3,
         legs=dict(fore_near=[(8.0, -12.5), (10.6, -6.5), (9.6, -2.2), (9.4, 0.0)],
                   fore_far=[(8.0, -12.5), (9.8, -6.2), (8.0, -2.0), (7.2, 0.0)])),
    # 3 ajoelha na frente
    dict(df=8.0, dh=1.5, head=1.15, tail=0.0,
         legs=dict(fore_near=[(8.0, -7.5), (9.6, -1.2), (6.2, -0.9), (4.0, -0.6)],
                   fore_far=[(8.0, -7.5), (8.8, -1.2), (5.4, -0.9), (3.2, -0.6)],
                   hind_near=[(-8.0, -15.0), (-6.0, -9.6), (-8.6, -2.8), (-8.6, 0.0)],
                   hind_far=[(-8.0, -15.0), (-6.4, -9.4), (-8.0, -2.6), (-7.6, 0.0)])),
    # 4 a traseira cai
    dict(df=9.5, dh=6.5, head=1.2, tail=-0.4,
         legs=dict(fore_near=[(8.0, -6.0), (9.8, -1.2), (6.4, -0.9), (4.2, -0.6)],
                   fore_far=[(8.0, -6.0), (9.0, -1.2), (5.6, -0.9), (3.4, -0.6)],
                   hind_near=[(-8.0, -10.0), (-11.0, -4.2), (-9.2, -1.2), (-6.6, -0.6)],
                   hind_far=[(-8.0, -10.0), (-10.4, -4.0), (-8.4, -1.2), (-5.8, -0.6)])),
    # 5 deitado de peito, pescoço caindo
    dict(df=11.0, dh=11.0, head=1.3, tail_pts=[(-12.2, -19.0), (-15.0, -16.0), (-17.5, -13.0), (-20.0, -11.2)],
         legs=dict(fore_near=[(8.0, -4.5), (10.2, -1.0), (6.8, -0.8), (4.4, -0.6)],
                   fore_far=[(8.0, -4.5), (9.4, -1.0), (6.0, -0.8), (3.6, -0.6)],
                   hind_near=[(-8.0, -5.5), (-11.8, -1.2), (-8.2, -0.8), (-5.0, -0.6)],
                   hind_far=[(-8.0, -5.5), (-11.0, -1.2), (-7.4, -0.8), (-4.2, -0.6)])),
]
# deitado de lado: desenhado de perfil com as patas esticadas e quase paralelas (apontam para a câmera),
# as de trás do corpo um pouco mais para cima (mais longe da câmera); depois achatado
SIDE = dict(head=0.0, poll=(20.0, -17.5), ctrl=(15.0, -20.5), hv=(5.6, 1.8), eye='fechado',
            tail_pts=[(-12.2, -19.0), (-15.5, -17.5), (-18.5, -15.5), (-21.0, -14.0)],
            legs=dict(fore_near=[(8.0, -15.5), (9.6, -8.0), (10.6, -3.0), (11.2, -0.6)],
                      fore_far=[(8.0, -15.5), (7.8, -9.5), (8.6, -4.8), (9.2, -2.6)],
                      hind_near=[(-8.0, -16.5), (-9.0, -10.0), (-10.6, -4.0), (-11.2, -0.8)],
                      hind_far=[(-8.0, -16.5), (-7.4, -11.0), (-8.8, -5.6), (-9.4, -3.0)]))
# rolando: as patas ainda dobradas, saindo de baixo do corpo
ROLL = dict(SIDE, eye=None, poll=(19.5, -19.0), ctrl=(14.5, -21.5), hv=(5.2, 2.8),
            legs=dict(fore_near=[(8.0, -15.5), (11.0, -10.0), (9.0, -6.0), (11.0, -3.8)],
                      fore_far=[(8.0, -15.5), (10.0, -10.5), (8.0, -6.8), (9.6, -4.8)],
                      hind_near=[(-8.0, -16.5), (-11.5, -11.5), (-8.5, -7.0), (-10.8, -4.0)],
                      hind_far=[(-8.0, -16.5), (-10.5, -12.0), (-7.6, -7.8), (-9.6, -5.2)]))
SQ = 0.62

# morto: deitado de peito, pescoço esticado e a cabeça no chão, olho fechado, rabo largado
FOLD = dict(fore_near=[(8.0, -4.0), (10.4, -1.0), (7.0, -0.8), (4.6, -0.6)],
            fore_far=[(8.0, -4.0), (9.6, -1.0), (6.2, -0.8), (3.8, -0.6)],
            hind_near=[(-8.0, -5.0), (-12.0, -1.2), (-8.4, -0.8), (-5.2, -0.6)],
            hind_far=[(-8.0, -5.0), (-11.2, -1.2), (-7.6, -0.8), (-4.4, -0.6)])
SLUMP = dict(df=12.0, dh=11.5, poll=(17.0, -7.5), ctrl=(13.5, -11.5), hv=(5.4, 2.6), eye=None, legs=FOLD,
             tail_pts=[(-12.2, -19.0), (-15.0, -16.0), (-17.5, -13.0), (-20.0, -11.2)])
DEAD = dict(SLUMP, df=12.5, dh=12.0, poll=(18.5, -5.0), ctrl=(14.0, -9.0), hv=(5.8, 1.4), eye='fechado',
            tail_pts=[(-12.2, -19.0), (-15.5, -16.5), (-18.5, -14.0), (-21.5, -12.5)])
