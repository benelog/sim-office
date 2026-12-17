"""Who the people of Sim Office are: how each looks and what they wear (body.py builds them, faces.py draws the faces).

Fairview is a small city on the American west coast, and the people are its people: the cast's looks follow their names,
ages and work in db/world/people.mjs and heroes.mjs (Jun Kim is from Seoul, Derek Alvarez's family is Mexican American,
Priya Nair's from Kerala, Omar Haddad's from Lebanon ...).  A person is a person first: a face of their own, not a type.

A person: man(...) or woman(...): the hair (body.py HAIR_STYLES), the outfits the body, the legs and the shoes are taken
from (Quaternius' packs), `colors` (sRGB; 'Mat' recolours that material everywhere, 'feet:Mat' only on that part), then
  who, note   who it is and what they wear (--list)
  paint       parts of an outfit in colours of their own: boxes in the source's T pose (body.py paint), necklines
  fit, cut    how a top hangs (FIT, or False: the pack's own), how trousers are cut (CUTS); sleeves: long ones
  tall        height, of the model's (a man 1.765 m to the top of the hair, a woman 1.60); broad: width, of that
  stout       a heavier build (1: a big belly); neck, shoulders, trunk, bust: body.py
  face        the skull: jaw, chin, cheek, taper, gonial, chin_out, malar, hollow, plump, apple, the nose (nose: how far
              it stands out, bridge: between the eyes, nose_w, wing, tip_up, tip_round, nose_curve) and what is drawn:
              lid (mono, inner, double), slant, eye, iris_rgb, brow..., mouth, lip, lip_up, lip_tint, smile, cheer,
              socket, age (mid, old), freckles, stubble, beard (faces.py beard_cover), glasses, lash, flush ...
"""

HEAD_BASE = {'umc': 'Worker', 'women': 'Adventurer'}      # the packs' heads with a whole skull: everybody's is made of these

# skin, from pale to deep; undertones differ (the second letter)
SKIN = {'pale': '#efd1bf', 'rosy': '#ebc3ad', 'fair': '#ebc7ab', 'ivory': '#eecdb0', 'sand': '#e0b896', 'honey': '#cfa481', 'olive': '#d3ae8d',
        'tan': '#c29878', 'bronze': '#ad8165', 'brown': '#986f57', 'umber': '#84604c', 'deep': '#735344', 'ebony': '#604539'}
HAIR = {'black': '#1b1716', 'soft': '#2a211d', 'dark': '#3a2c24', 'brown': '#54371f', 'chestnut': '#6b4023', 'auburn': '#7d3a1e', 'copper': '#a35f3c',
        'sandy': '#9c7746', 'blond': '#c8a263', 'ash': '#8b8276', 'grey': '#8f8c88', 'silver': '#b9b6b1', 'white': '#d8d5cf'}
EYES = {'blue': '#5d86a6', 'grey': '#6f808a', 'green': '#637a52', 'hazel': '#7a5c30', 'amber': '#7d4f22'}         # (none: dark brown)
JEANS = {'mid': '#44628f', 'dark': '#1e2b4a', 'light': '#8fabcc', 'black': '#26272b'}


def man(hair, body, legs, feet, colors, who, note, **more):
    more.setdefault('shoulders', dict(square=.7, broad=-.008))
    return dict({'rig': 'umc', 'hair': hair, 'parts': {'head': HEAD_BASE['umc'], 'body': body, 'legs': legs, 'feet': feet},
                 'colors': colors, 'who': who, 'note': note}, **more)


def woman(hair, body, legs, feet, colors, who, note, **more):
    return dict({'rig': 'women', 'hair': hair, 'parts': {'head': HEAD_BASE['women'], 'body': body, 'legs': legs, 'feet': feet},
                 'colors': colors, 'who': who, 'note': note}, **more)


def face(*bases, **own):
    """A face: what several have in common, then a person's own."""
    out = {}
    for b in bases:
        out.update(b)
    out.update(own)
    return out


def neckline(of, drop=.014, half=.044, side=.090, lean=0.0, vee=0.0, to='Skin', ring=.012, lobe=2.0):
    """A paint rule (see `paint`): the top's neckline, `drop` under the neck's joint in the middle of the front
    (the top's rim stands 1 - 2 cm over the joint there: that much more skin shows).  The men's is cut out instead,
    by `drop`, `ring` and `lobe` alone (neck_bib); where the top's front lies is LIE's (lay_collar)."""
    return dict(of=of, to=to, neck=dict(drop=drop, half=half, side=side, lean=lean, vee=vee, ring=ring, lobe=lobe))


def bands(to, of, zs, **box):
    """Stripes for `paint` (see '1997 wardrobe' below): one box a band (z from, to)."""
    return [dict(of=of, to=to, z=z, **box) for z in zs]


def trainers(rig, upper):
    """`paint` for a pair of trainers of 1997 on the packs' plain shoes (material `upper`): two bars down the outer
    side and a tab at the heel in the colour 'feet:Bar', the laces over the instep ('feet:Lace'); the women's shoes,
    which come without one, a sole ('feet:Sole').  Boxes in the source's T pose: the toes at y -0.29 (women -0.27),
    a foot's middle at x 0.134 (women 0.090)."""
    if rig == 'umc':
        return [dict(of=(upper,), to='Bar', x=(.134, None), y=(-.188, -.166), z=(.032, .072)),
                dict(of=(upper,), to='Bar', x=(.134, None), y=(-.150, -.128), z=(.032, .078)),
                dict(of=(upper,), to='Bar', y=(-.034, None), z=(.052, .118)),
                dict(of=(upper,), to='Lace', x=(.112, .155), y=(-.218, -.122), z=(.062, None))]
    return [dict(of=(upper,), to='Sole', z=(None, .020)),
            dict(of=(upper,), to='Bar', x=(.090, None), y=(-.176, -.157), z=(.024, .050)),
            dict(of=(upper,), to='Bar', x=(.090, None), y=(-.142, -.123), z=(.024, .056)),
            dict(of=(upper,), to='Bar', y=(-.022, None), z=(.040, .090)),
            dict(of=(upper,), to='Lace', x=(.070, .112), y=(-.205, -.112), z=(.050, None))]


def canvas(upper, rubber):
    """`paint` for the men's canvas shoes: a rubber toe cap and the laces in the sole's material `rubber`."""
    return [dict(of=(upper,), to=rubber, y=(None, -.246)),
            dict(of=(upper,), to=rubber, x=(.114, .153), y=(-.222, -.130), z=(.058, None))]

def apron(col, men, bib=True, low=.70):
    """An apron (body.py apron_panel): a bib and a skirt, or the skirt alone from the waist."""
    return dict(col=col, bib=(1.385 if men else 1.325) if bib else None, low=low, wide=(.092, .150, .168) if men else (.078, .128, .150))


ROUND_M = [neckline(('LightBrown',))]                                             # a man's round-necked tee
ROUND_W = [neckline(('White',), drop=.030, half=.085, side=.06)]
BLOUSE = [neckline(('White',), drop=.045, half=.058, side=.07)]                   # (under a woman's jacket)
HOOD = [neckline(('Purple',), drop=.024, ring=.006, lobe=1.5)]
LONG = [dict(of=('Skin',), to='LimeGreen', x=(0, .585))]                          # the women's sleeveless top with sleeves
SHIRT = [dict(of=('Skin',), to='LightBrown', x=(0, .592))]                        # the men's tee with sleeves

# Faces.  Where a line of descent shows in the bones it does so by degrees and with exceptions: these are starting
# points that people share some of, not kinds of people.
DEEP_SET = dict(lid='double', crease=.75, socket=1.9, deep=1.35, eye=.96, slant=.0, bridge=.46, nose=1.16, nose_w=.94, wing=.85, tip_round=.8, tip_up=1.0,
                brow_up=-.0026, lip=1.0, chin_out=1.15, hollow=1.1, malar=.95)
DEEP_W = dict(DEEP_SET, bridge=.31, nose=.95, tip_round=.98, wing=.92, socket=1.5, deep=1.15)
SEOUL = dict(lid='inner', slant=.08, eye=.98, bridge=.24, nose=.96, nose_w=1.02, tip_round=1.05, socket=.8, hollow=.7, plump=.5, mouth=1.1, lip=1.35, lip_up=.7, brow_soft=1.9)
SOUTH = dict(lid='double', crease=.9, slant=.05, eye=1.06, bridge=.36, nose=1.08, nose_w=1.08, tip_round=1.05, socket=1.5, brow=1.35, lip=1.5, lip_up=.75, lash=1.3)
BROAD = dict(lid='double', crease=.8, slant=.05, eye=1.03, bridge=.22, nose=1.0, nose_w=1.34, wing=1.35, tip_round=1.45, tip_up=1.05, socket=1.1, mouth=1.24, lip=1.95, lip_up=.92,
             malar=1.15, brow_soft=2.2)
LATIN = dict(lid='double', crease=.8, slant=.04, eye=1.0, bridge=.32, nose=1.04, nose_w=1.12, tip_round=1.15, socket=1.3, mouth=1.12, lip=1.4, lip_up=.72, brow=1.3)
LEVANT = dict(lid='double', crease=.8, slant=.02, eye=1.02, bridge=.50, nose=1.26, nose_w=1.05, tip_up=.75, tip_round=1.05, socket=1.8, deep=1.2, brow=1.65, brow_up=-.002,
              lip=1.2, lash=1.3)
W_FACE = dict(nose_foot=.0040, hollow=.2, plump=.8, apple=.7, cheer=.45, eye_smile=1.0, taper=.12, gonial=.6, smile=.0026)      # the women's pack's head eased

PEOPLE = {
    # ---------------------------------------------------------------- the three you can be
    'man-casual-3': man('two-block', 'Adventurer', 'Casual_2', 'Casual_2',
        {'Check': '#86a5cf', 'LightGreen': '#f3f1ea', 'LightBlue': JEANS['dark'], 'Red_Dark': '#f0efe9', 'feet:Bar': '#2b3d63', 'feet:Lace': '#d6d3cc',
         'Skin': SKIN['ivory'], 'Hair': HAIR['black']},
        'Jun Kim, 27, from Seoul', 'blue checked shirt over a white tee, dark jeans, white trainers; a two-block cut',
        paint={'body': [dict(of=('Green',), to='Check'), dict(of=('LightGreen',), to='Check', x=(.12, None), z=(1.2, None)),
                        dict(of=('Skin',), to='Check', x=(.25, .592), group='sleeve'), neckline(('LightGreen',))],
               'feet': trainers('umc', 'Red_Dark')},
        sleeves=dict(r0=.066, r1=.044), tall=1.0,
        face=face(SEOUL, cheer=.5, jaw=.95, chin=1.04, taper=.12, gonial=.6, brow=1.3, arch=.5, smile=.0026, mouth=1.15)),
    'man-hoodie': man('curly', 'Casual_Hoodie', 'Casual_2', 'Casual_2',
        {'Purple': '#4f6b54', 'LightBlue': JEANS['mid'], 'Red_Dark': '#8d8a84', 'Skin': SKIN['honey'], 'Hair': HAIR['soft']},
        'Derek Alvarez, 38, Mexican American', 'green hoodie, jeans, grey trainers; short curls, a trimmed beard',
        paint={'body': HOOD}, fit=dict(start=.16), tall=1.015, stout=.30, sole=.025,
        face=face(LATIN, cheer=.55, jaw=1.05, chin=1.02, chin_out=1.2, hollow=.6, plump=.6, brow=1.5, arch=.6, smile=.003,
                  beard=dict(kind='full', len=.0055, col='#2b211c', ink=.82, top=.006))),
    'woman-casual-2': woman('wavy', 'Formal', 'Casual', 'Suit',
        {'LimeGreen': '#23767c', 'Orange': '#454955', 'feet:Black': '#2a211c', 'Skin': SKIN['bronze'], 'Hair': HAIR['black']},
        'Priya Nair, 32, Indian American', 'teal knit, charcoal trousers, flats; long wavy black hair',
        paint={'body': LONG + [dict(of=('Gold',), to='LimeGreen'), neckline(('LimeGreen',), drop=.036, half=.085, side=.06)]}, cut='straight', fit='knit', tall=1.03,
        face=face(W_FACE, SOUTH, eye=1.08, jaw=.97, chin=1.06, cheer=.6, smile=.0032, mouth=1.28, lip_tint=(.74, .36, .36), lip_ink=1.2, brow=1.15, arch=1.2)),

    # ---------------------------------------------------------------- Seaside Labs and its client
    'woman-suit': woman('tuck', 'Suit', 'Suit', 'Suit',
        {'Black': '#3a4768', 'White': '#eef0f2', 'feet:Black': '#1c1c1f', 'Skin': SKIN['ivory'], 'Hair': HAIR['black']},
        'Maya Chen, 43, Chinese American', 'navy pantsuit, white blouse; a black bob, one side behind the ear',
        paint={'body': BLOUSE}, tall=1.02,
        face=face(W_FACE, SEOUL, lid='double', crease=.6, slant=.06, malar=1.15, plump=.3, jaw=.97, chin=1.08, age='mid', cheer=.35, brow=1.0, arch=1.2, mouth=1.2, lip_tint=(.78, .34, .36))),
    'man-casual': man('thin', 'Casual_2', 'Casual_2', 'Suit',
        {'LightBrown': '#3f6fa8', 'LightBlue': '#b8a27a', 'Black': '#5a3b26', 'Grey': '#4a3222', 'DarkBrown': '#4a3222', 'Skin': SKIN['rosy'], 'Hair': HAIR['sandy'], 'Brow': '#7a5c38'},
        'Tom Becker, 49, German American', 'blue polo shirt, khakis, brown shoes; thinning sandy hair, glasses',
        paint={'body': [neckline(('LightBrown',), drop=.034, vee=1.3, lobe=4.0)]},
        tall=1.02, stout=.85, sole=.030,
        face=face(DEEP_SET, iris_rgb=EYES['blue'], jaw=1.10, chin=1.0, hollow=0.0, plump=1.5, apple=.8, flush=1.9, age='mid', cheer=.65, smile=.0034, mouth=1.15, lip=.8, brow=1.0,
                  nose=1.14, tip_round=1.3, nose_w=1.08, glasses=True)),
    'man-casual-2': man('curtain', 'Casual_2', 'Casual_2', 'Casual_Hoodie',
        {'LightBrown': '#53575f', 'LightBlue': JEANS['black'], 'feet:Purple': '#3c5a52', 'feet:White': '#e8e6e0', 'Skin': SKIN['tan'], 'Hair': HAIR['black']},
        'Sam Reyes, 30, Filipino American', 'charcoal tee, black jeans, canvas shoes; a long fringe parted in the middle, a wisp of a beard',
        paint={'body': ROUND_M, 'feet': canvas('Purple', 'White')}, tall=.975, cut='wide',
        face=face(SEOUL, lid='double', crease=.55, slant=.05, bridge=.2, nose=.94, nose_w=1.22, wing=1.15, tip_round=1.3, lip=1.6, jaw=1.0, chin=.98, plump=.7, cheer=.35, brow=1.3,
                  beard=dict(kind='goatee', len=.0022, col='#1d1816', ink=.5))),
    'woman-formal-2': woman('set', 'Suit', 'Suit', 'Suit',
        {'Black': '#2c5f5b', 'White': '#f2ecdf', 'feet:Black': '#2a211c', 'legs:Black': '#3a3f45', 'Skin': SKIN['ivory'], 'Hair': HAIR['dark']},
        'Linda Park, 54, Korean American', 'dark teal jacket, cream blouse, black trousers; short set hair, glasses',
        paint={'body': BLOUSE}, tall=.985, stout=.35,
        face=face(W_FACE, SEOUL, lid='inner', slant=.02, malar=1.1, plump=1.0, jaw=1.04, chin=1.04, age='mid', cheer=.65, smile=.0032, brow=.9, arch=1.2, glasses=True, lip_tint=(.80, .34, .34))),
    'man-suit': man('part-side', 'Suit', 'Suit', 'Suit',
        {'Suit': '#3a4660', 'Tie': '#7a2330', 'White': '#eef0f2', 'Skin': SKIN['fair'], 'Hair': HAIR['silver'], 'Brow': '#77726c'},
        'Greg Whitfield, 57, the client', 'navy suit, red tie; silver hair parted at the side', tall=1.045, stout=.25, sole=.030,
        face=face(DEEP_SET, iris_rgb=EYES['grey'], jaw=1.06, chin=1.07, gonial=1.2, hollow=1.5, age='old', cheer=.2, smile=.001, lip=.7, brow=1.25, brow_drop=1.2, nose=1.24, bridge=.52)),

    # ---------------------------------------------------------------- the market, the pharmacy and the clinic
    'woman-casual': woman('afro', 'Suit', 'Casual', 'Casual',
        {'Black': '#4f7a55', 'White': '#f1ede1', 'Orange': '#4a505c', 'Grey': '#e8e6e0', 'feet:Bar': '#4f7a55', 'feet:Lace': '#cfccc4', 'feet:Sole': '#c9c6be',
         'Skin': SKIN['umber'], 'Hair': HAIR['grey'], 'Brow': '#3b332e'},
        'Gloria, 64, day cashier', 'green market cardigan over a cream tee, grey trousers, white trainers; a short grey afro, glasses',
        paint={'body': BLOUSE, 'feet': trainers('women', 'Grey')}, tall=.99, stout=.75,
        face=face(W_FACE, BROAD, plump=1.4, jaw=1.05, age='old', cheer=.75, smile=.0036, glasses=True, brow=.9, lip_tint=(.72, .36, .38))),
    'man-worker': man('fringe', 'Worker', 'Casual_2', 'Casual_2',
        {'Worker_Vest': '#3f8058', 'Worker_Yellow': '#3f8058', 'LightBrown': '#e9e4d8', 'LightBlue': JEANS['mid'], 'Red_Dark': '#2d2d2d', 'Skin': SKIN['pale'], 'Hair': HAIR['copper'], 'Brow': '#9a5a34'},
        'Mike, 20, Irish American', 'green market vest over a white shirt, jeans; ginger hair, freckles',
        paint={'body': [neckline(('LightBrown',), ring=.006)]}, tall=1.03, broad=.97,
        face=face(DEEP_SET, iris_rgb=EYES['green'], freckles=150, socket=1.2, deep=1.0, jaw=.94, chin=1.02, hollow=.7, plump=.5, nose=1.04, tip_up=1.2, flush=1.8, cheer=.7, smile=.0036,
                  mouth=1.2, lip=1.1, brow=1.0, brow_ink=.85)),
    'man-hoodie-2': man('fade', 'Casual_Hoodie', 'Casual_2', 'Casual_2',
        {'Purple': '#3a4c74', 'LightBlue': JEANS['black'], 'Red_Dark': '#f0efe9', 'feet:Bar': '#b3262e', 'feet:Lace': '#d6d3cc', 'Skin': SKIN['deep'], 'Hair': HAIR['black']},
        'Tyler, 17, weekend cashier', 'navy hoodie, black jeans, white trainers; a high fade',
        paint={'body': HOOD, 'feet': trainers('umc', 'Red_Dark')}, cut='wide', tall=1.02, broad=.96,
        face=face(BROAD, jaw=.94, chin=.98, hollow=.5, plump=.6, cheer=.45, brow=1.1, eye=1.06)),
    'man-suit-2': man('part-side', 'Suit', 'Suit', 'Suit',
        {'Suit': '#f0f0ec', 'Tie': '#2f4f7a', 'White': '#a9c4e0', 'legs:Suit': '#4a4f57', 'Skin': SKIN['olive'], 'Hair': '#2c2724', 'Brow': '#1f1a17'},
        'Omar Haddad, 48, Lebanese American', "a pharmacist's white coat over a blue shirt and tie, grey trousers; a full beard going grey, glasses",
        fit=dict(hem=-.150, ease=(.010, .050), side=.8), tall=1.0, stout=.45, sole=.030,
        face=face(LEVANT, age='mid', jaw=1.03, hollow=.7, plump=.5, cheer=.5, smile=.0026, glasses=True, iris_rgb=EYES['hazel'], beard=dict(kind='full', len=.0085, col='#3d3833', ink=.92))),
    'woman-formal': woman('ponytail', 'Casual', 'Casual', 'Casual',
        {'White': '#3f7fa0', 'Orange': '#3f7fa0', 'Trim': '#2f6684', 'Grey': '#f0eee8', 'feet:Sole': '#cfccc4', 'feet:Bar': '#3f7fa0', 'feet:Lace': '#cfccc4', 'Band': '#2f6684', 'Skin': SKIN['sand'], 'Hair': HAIR['soft']},
        'Grace Liu, 37, nurse practitioner', 'blue scrubs with a V neck, white trainers; a ponytail',
        paint={'body': [neckline(('White',), to='Trim', drop=.068, half=.10, side=.02, vee=.85), neckline(('Trim',), drop=.052, half=.085, side=.02, vee=.85)], 'feet': trainers('women', 'Grey')},
        tall=1.0, cut='straight', fit='knit',
        face=face(W_FACE, SEOUL, lid='mono', slant=.07, malar=1.2, jaw=.98, chin=1.04, cheer=.6, brow=1.1, arch=.8, mouth=1.2)),

    # ---------------------------------------------------------------- the diner, the grill and the coffee cart
    'woman-casual-3': woman('bun', 'Casual', 'Casual', 'Casual',
        {'White': '#e58f9a', 'Orange': '#34343a', 'Grey': '#1f1f24', 'Skin': SKIN['honey'], 'Hair': '#6a5f58', 'Brow': '#3a2a1f'},
        'Rosa, 59, morning server', 'pink diner tee with a white apron, black trousers; greying hair in a bun',
        paint={'body': [neckline(('White',), drop=.034, half=.085, side=.06)]}, apron=apron('#f3f0e8', False), fit='knit', tall=.965, stout=.6,
        face=face(W_FACE, LATIN, plump=1.3, jaw=1.04, age='old', cheer=.8, smile=.0036, lip_tint=(.80, .28, .30), lip_ink=1.2, brow=.85, arch=1.4, flush=1.4)),
    'woman-punk': woman('shoulder', 'Casual', 'Casual', 'Suit',
        {'White': '#e58f9a', 'Orange': '#34343a', 'feet:Black': '#17171a', 'Skin': SKIN['tan'], 'Hair': HAIR['black'], 'Bridge': '#2f9c97'},
        'Marisol, 23, evening server', 'pink diner tee with a black apron, black trousers; black hair to the shoulders, a teal streak',
        paint={'body': ROUND_W}, apron=apron('#3a3a42', False, bib=False, low=.74), fit='knit', bridge=[(-40, 4.5), (60, 4)], tall=1.0,
        face=face(W_FACE, LATIN, eye=1.08, jaw=.96, chin=1.02, cheer=.45, lash=1.5, lip_tint=(.62, .18, .24), lip_ink=1.3, brow=1.25, arch=1.1, nose=.96)),
    'man-adventurer': man('up', 'Casual_2', 'Casual_2', 'Suit',
        {'LightBrown': '#f0ede5', 'LightBlue': '#34363e', 'Black': '#1c1c1f', 'Skin': SKIN['tan'], 'Hair': HAIR['black']},
        'Hector, 35, weekend server', 'white tee with a red apron, black trousers; hair swept up, a moustache',
        paint={'body': ROUND_M}, apron=apron('#a8474a', True), tall=.985, stout=.3, sole=.030,
        face=face(LATIN, jaw=1.05, plump=.8, cheer=.7, smile=.0034, brow=1.5, nose_w=1.2, beard=dict(kind='moustache', len=.0050, col='#1d1816', ink=.95))),
    'woman-suit-3': woman('topknot', 'Suit', 'Suit', 'Suit',
        {'Black': '#35353c', 'White': '#b5893f', 'feet:Black': '#17171a', 'Skin': SKIN['deep'], 'Hair': HAIR['black']},
        'Naomi, 41, host at the Harbor Grill', 'black suit over a gold blouse; braids wound up into a knot',
        paint={'body': BLOUSE}, tall=1.055,
        face=face(W_FACE, BROAD, malar=1.35, hollow=.5, plump=.4, jaw=.95, chin=1.06, cheer=.55, lash=1.4, brow=.95, arch=1.4, lip_tint=(.62, .22, .24), lip_ink=1.2)),
    'man-suit-3': man('curly', 'Worker', 'Suit', 'Suit',
        {'Worker_Vest': '#34343b', 'Worker_Yellow': '#34343b', 'LightBrown': '#f0ede5', 'Suit': '#33343a', 'Skin': SKIN['olive'], 'Hair': HAIR['dark']},
        'Theo, 36, server and bartender, Greek American', "black waistcoat over a white shirt, a long black apron; dark curls, a short beard",
        paint={'body': [neckline(('LightBrown',), ring=.006)]}, apron=apron('#2b2b31', True, bib=False, low=.56), tall=1.02, sole=.030,
        face=face(LEVANT, jaw=1.03, cheer=.5, hollow=.9, brow=1.5, nose=1.2, beard=dict(kind='full', len=.0032, col='#33241b', ink=.72, top=.004))),
    'woman-adventurer-2': woman('curls', 'Casual', 'Casual', 'Casual',
        {'White': '#d9a441', 'Orange': JEANS['mid'], 'Grey': '#f0eee8', 'Skin': SKIN['bronze'], 'Hair': HAIR['dark']},
        'Nina, 28, barista', 'mustard tee with a brown apron, jeans; big brown curls',
        paint={'body': ROUND_W}, apron=apron('#6f5340', False), fit='knit', tall=1.01,
        face=face(W_FACE, BROAD, nose_w=1.16, wing=1.1, tip_round=1.15, bridge=.27, lip=1.65, iris_rgb=EYES['amber'], freckles=60, cheer=.85, smile=.0040, apple=1.0, jaw=.96, eye=1.08, lip_tint=(.80, .42, .40))),
    'woman-adventurer': woman('bang', 'Suit', 'Casual', 'Suit',
        {'Black': '#7d8a5c', 'White': '#efe9dc', 'Orange': JEANS['light'], 'feet:Black': '#6a4630', 'Skin': SKIN['pale'], 'Hair': HAIR['auburn'], 'Brow': '#7d4a2c'},
        'Jess, 26, weekend barista', 'olive shirt worn open over a cream tee, light jeans, brown shoes; red hair with a straight fringe', paint={'body': BLOUSE}, tall=1.03, broad=.98,
        face=face(W_FACE, DEEP_W, tip_up=1.25, iris_rgb=EYES['blue'], freckles=130, eye=1.06, cheer=.55, jaw=.96, mouth=1.15, lip_tint=(.86, .44, .42), glasses=False)),

    # ---------------------------------------------------------------- the bus stop, the airport and the hotel
    'man-farmer': man('thin', 'Farmer', 'Farmer', 'Farmer',
        {'LightBlue': '#4d6a8a', 'body:Brown': '#a8473a', 'Beige': '#d8cbb0', 'Skin': SKIN['rosy'], 'Hair': HAIR['white'], 'Brow': '#b3aea6'},
        'Carl, 72, retired bus mechanic', 'overalls over a red shirt, boots; white hair and beard', paint={'body': [dict(of=('Brown',), to='Skin', x=(.59, None))]}, tall=1.0, stout=.9, fit=False,
        face=face(DEEP_SET, iris_rgb=EYES['blue'], age='old', jaw=1.08, hollow=.6, plump=.9, flush=2.0, nose=1.2, tip_round=1.5, nose_w=1.12, cheer=.4, brow=1.4, brow_soft=2.6, lip=.8,
                  beard=dict(kind='full', len=.0125, col='#cfccc5', ink=.92))),
    'woman-formal-3': woman('bun', 'Suit', 'Suit', 'Suit',
        {'Black': '#27406e', 'White': '#f2efe6', 'Scarf': '#c0392f', 'feet:Black': '#17171a', 'Skin': SKIN['sand'], 'Hair': HAIR['black']},
        'Amy, 33, Vietnamese American', "an airline's navy uniform, a red neckerchief; a low bun",
        paint={'body': BLOUSE + [dict(of=('White',), to='Scarf', z=(1.40, None))]}, tall=.975, broad=.97,
        face=face(W_FACE, SEOUL, lid='double', crease=.5, slant=.07, bridge=.2, nose=.86, nose_w=1.08, lip=1.5, jaw=.97, chin=1.0, cheer=.55, lash=1.3, lip_tint=(.80, .26, .30), lip_ink=1.2, brow=1.0)),
    'woman-suit-2': woman('long', 'Suit', 'Suit', 'Suit',
        {'Black': '#6b2232', 'White': '#f0ece4', 'feet:Black': '#1c1c1f', 'Skin': SKIN['rosy'], 'Hair': HAIR['blond'], 'Brow': '#8e6f42'},
        'Kelly, 31, hotel front desk', "a hotel's burgundy suit; long blond hair behind one ear",
        paint={'body': BLOUSE}, tall=1.05,
        face=face(W_FACE, DEEP_W, iris_rgb=EYES['blue'], tip_up=1.1, eye=1.04, jaw=.97, chin=1.06, cheer=.8, smile=.0040, flush=1.6, lash=1.3, lip_tint=(.84, .36, .38), lip_ink=1.1, arch=1.2, brow_ink=.9)),
    'man-worker-2': man('buzz', 'Casual_2', 'Suit', 'Suit',
        {'LightBrown': '#5674a8', 'Suit': '#2c3550', 'Black': '#17171a', 'Skin': SKIN['umber'], 'Hair': HAIR['black']},
        'Officer Lee, 46, airport security', 'blue uniform shirt with a badge, navy trousers; clipped hair, a moustache',
        paint={'body': [neckline(('LightBrown',), drop=.030, vee=1.3, lobe=4.0)]}, badge='#d1a93e', tall=1.04, stout=.35, broad=1.03, sole=.030, shoulders=dict(square=.8, broad=.0),
        face=face(BROAD, age='mid', jaw=1.08, chin=1.04, gonial=1.2, hollow=.8, cheer=.15, smile=.0008, brow=1.4, beard=dict(kind='moustache', len=.0036, col='#1d1816', ink=.9))),

    # ---------------------------------------------------------------- passers-by: the rest of the town
    'man-street-1': man('turban', 'Suit', 'Casual_2', 'Suit',
        {'Suit': '#5d6b73', 'White': '#eceae4', 'Tie': '#eceae4', 'LightBlue': '#2f3542', 'Black': '#3a2a1f', 'Scarf': '#27457a', 'Skin': SKIN['bronze'], 'Hair': HAIR['black']},
        'a Sikh neighbour, 40s', 'grey-blue jacket, navy trousers, a blue turban; a full beard', tall=1.03, stout=.3, sole=.030,
        face=face(SOUTH, jaw=1.02, cheer=.45, nose=1.16, bridge=.44, beard=dict(kind='full', len=.0140, col='#1d1816', ink=.95))),
    'man-street-2': man('crop', 'Casual_2', 'Casual_2', 'Suit',
        {'LightBrown': '#8c7a5c', 'LightBlue': '#5b6069', 'Black': '#3a2a1f', 'Skin': SKIN['sand'], 'Hair': HAIR['silver'], 'Brow': '#8f8c88'},
        'a Japanese American grandfather, 70s', 'fawn sweater, grey trousers; cropped silver hair, glasses',
        paint={'body': SHIRT + ROUND_M}, sleeves=None, tall=.955, fit=dict(sleeve=(.008, .014)), sole=.030,
        face=face(SEOUL, lid='mono', slant=.0, age='old', malar=1.2, hollow=1.3, plump=.1, jaw=1.0, cheer=.5, glasses=True, brow=1.1, brow_soft=2.6, lip=1.0)),
    'man-street-3': man('braids', 'Suit', 'Suit', 'Suit',
        {'Suit': '#4a505a', 'White': '#b5c7d6', 'Tie': '#b5c7d6', 'Black': '#1c1c1f', 'Skin': SKIN['brown'], 'Hair': HAIR['soft']},
        'a man on his way to work, 30s', 'charcoal suit, open-necked blue shirt; long locs, a short beard', tall=1.03, sole=.030, fit=False,
        face=face(BROAD, nose_w=1.2, jaw=1.0, hollow=.8, cheer=.4, beard=dict(kind='full', len=.0030, col='#2b211c', ink=.7, top=.006))),
    'man-street-4': man('short', 'Casual_2', 'Casual_2', 'Casual_2',
        {'LightBrown': '#c9713f', 'LightBlue': '#3f434c', 'Red_Dark': '#e8e6e0', 'feet:Bar': '#3f6fa8', 'feet:Lace': '#cfccc4', 'Skin': SKIN['fair'], 'Hair': HAIR['sandy'], 'Brow': '#7a5c38'},
        'a runner, 40s', 'orange running tee, dark track trousers, trainers; sandy hair, a short beard',
        paint={'body': ROUND_M, 'feet': trainers('umc', 'Red_Dark')}, tall=1.03, broad=.98, fit=dict(sleeve=(.004, .012)),
        face=face(DEEP_SET, iris_rgb=EYES['green'], hollow=1.0, cheer=.5, beard=dict(kind='full', len=.0035, col='#7d5c38', ink=.6, top=.004))),
    'woman-street-1': woman('scarf', 'Formal', 'Casual', 'Suit',
        {'LimeGreen': '#7c8f6c', 'Gold': '#7c8f6c', 'Orange': '#4a4038', 'Scarf': '#c9b69a', 'feet:Black': '#3a2a1f', 'Skin': SKIN['olive'], 'Hair': HAIR['black']},
        'a student, 20s', 'sage tunic, brown trousers, a sand-coloured headscarf',
        paint={'body': LONG + [neckline(('LimeGreen',), drop=.030, half=.085, side=.06)]}, cut='tong', tall=1.02,
        face=face(W_FACE, LEVANT, brow=1.2, nose=.98, bridge=.33, tip_up=.9, eye=1.08, jaw=.97, cheer=.5, lash=1.5, lip_tint=(.80, .40, .40))),
    'woman-street-2': woman('set', 'Suit', 'Suit', 'Casual',
        {'Black': '#a58fb5', 'White': '#f3efe6', 'legs:Black': '#8a7f74', 'Grey': '#efece4', 'feet:Sole': '#cfccc4', 'Skin': SKIN['pale'], 'Hair': HAIR['white'], 'Brow': '#a39d94'},
        'a retired teacher, 70s', 'lilac cardigan, taupe trousers, white shoes; short white hair, glasses',
        paint={'body': BLOUSE}, tall=.96, stout=.5,
        face=face(W_FACE, DEEP_W, iris_rgb=EYES['grey'], age='old', plump=.9, jaw=1.03, cheer=.7, smile=.0034, glasses=True, lip=.9, flush=1.7, brow=.8)),
    'woman-street-3': woman('braids', 'Casual', 'Casual', 'Casual',
        {'White': '#4a6cb0', 'Orange': '#3a3a42', 'Grey': '#e58f3a', 'feet:Sole': '#f0eee8', 'feet:Bar': '#f0eee8', 'feet:Lace': '#f0eee8', 'Skin': SKIN['brown'], 'Hair': HAIR['black']},
        'a runner, 20s', 'blue running top, black tights, orange trainers; long box braids',
        paint={'body': ROUND_W, 'feet': trainers('women', 'Grey')}, tall=1.05, cut='slacks', fit='knit',
        face=face(W_FACE, BROAD, jaw=.95, cheer=.5, nose_w=1.2, lip=1.8)),
}
