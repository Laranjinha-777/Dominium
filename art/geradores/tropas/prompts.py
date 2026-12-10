STYLE = ("Pixel art RTS unit, isometric 3/4 top-down view, transparent background. Cute chibi style: ~28px tall, "
"big head (~40% of height), compact torso, short stubby legs, 2x2px hands. 1px near-black outline #202020 around every "
"shape, also between overlapping parts. Light from top-left, 3-4 flat tones per material, no gradients, no anti-aliasing, "
"no dithering, no blur. Face: 1 dark pupil #142A1A + 1 white pixel per eye, dark brows, small mouth #854147, rosy cheek. "
"Palette: skin #F2BD9B #EEAC8A #E89978 #C57366; leather #7E4A30 #5A3427 #432924; linen #F2DC9F #C0946F; bronze #EAA632 "
"#C0823A #975836. TEAM COLOR only in #FF80FF #FF00FF #B000B0 #600060 (never use magenta elsewhere). Early bronze-age "
"chiefdom humans: bronze, leather, linen, wood; no religious symbols, no turbans or face hoods. Same design in every "
"frame; no part may vanish or detach; weapon always in a visible hand. Directions: N, NE, E, SE, S. ")
UNITS = {
"Lanceiro": ("Unit: human spearman. Bronze helmet framing the face (cheek guards, nose guard) with a tall narrow TEAM COLOR "
"horsehair crest; quilted linen cuirass with bronze studs; leather belt; short TEAM COLOR strip skirt; leg wraps, brown "
"boots; round wooden shield with bronze rim and TEAM COLOR ring on left arm; wooden spear 1.3x his height with leaf bronze "
"blade in right hand. Animations: idle 1 frame 32x32; walk 6 frames 48x48 (spear upright, steady); attack 9 frames 40x40 "
"(ready, pull back, forward thrust, recover, spear points to facing); death 30 frames 64x64 (realistic fall forward, "
"spear and shield drop)."),
"Arqueiro": ("Unit: human archer. Short dark hair under a pointed green felt cap pushed back with a TEAM COLOR feather, face "
"fully visible; TEAM COLOR tunic, linen sleeves, leather chest strap and belt; leather quiver on back with cream "
"fletchings over the right shoulder; leg wraps, brown boots; vertical wooden self-bow with pale string in left hand. "
"Animations: idle 1 frame 32x32; walk 6 frames 48x48 (bow held steady); attack 9 frames 40x40 (raise bow, nock, draw "
"to cheek, release, string vibrates, lower; both hands visible); death 30 frames 64x64; plus arrow sprite 12x12 "
"pointing right."),
"Batedor": ("Unit: human light-cavalry scout on a horse. Rider same chibi size as villager upper body: tousled dark hair, "
"TEAM COLOR tunic, leather vest, light trousers, dark boots, short bronze-tipped javelin in right hand. Sturdy bay horse: "
"brown body, black mane, tail and lower legs, arched neck, long head, round rump, same outline and shading. TEAM COLOR "
"saddle blanket on its side. Animations 64x64: idle 10 frames (breathing, tail swish); walk 8 frames (4-beat gait, rider "
"bobs 1px); attack 9 frames (lean and thrust javelin over the horse's head, never crossing it); death 24 frames (horse "
"falls on its side, rider falls forward)."),
}
for k, v in UNITS.items():
    p = STYLE + v
    print('=====', k, len(p))
    print(p)
