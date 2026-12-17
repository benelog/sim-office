"""Build the people of Sim Office (office/) from Quaternius' CC0 character packs.

    blender -b --python tools/office-characters.py                           # every person and both rigs (about 2 minutes)
    blender -b --python tools/office-characters.py -- man-suit woman-bun     # only these (a rig id builds that rig)
    blender -b --python tools/office-characters.py -- men | women | rigs
    blender -b --python tools/office-characters.py -- --list                 # ids, who they are and what they wear

Who they are is tools/characters/people.py.  How a person is made is tools/characters/body.py (the pack's parts, cut and
shaped, with a head of their own) and faces.py (the two pictures of the face); glb.py writes the files.  Sources:
- quaternius/ultimate-modular-characters/<Outfit>.gltf, quaternius/ultimate-modular-women/<Outfit>.glb: Quaternius'
  "Ultimate Modular Men" and "Ultimate Modular Women" (CC0): the same 62-bone armature, clothes in four parts.
- mocap/rig-umc.glb, mocap/rig-women.glb: the two armatures with motion-captured clips (credits: mocap/README.md).

Output: office/models/<id>.js, one .glb as base64 per file (the game runs from file://).
- A person (man-*, woman-*): the armature (node <id>; extras: rig, hair, tall, broad, face, reach, palette: see glb.py
  and office/engine/person.js) and one skinned mesh, no animations; and the two pictures of the face (SO_FACES).  Feet at
  y = 0, facing +Z; a man of 1.765 m is 0.96 high, everybody else to that scale (`tall` is applied by the game).
- A rig (rig-umc, rig-women): the same armature with no mesh and the animations (CLIPS).  Extras: walk_speed, run_speed,
  speeds (how fast the feet of each cycle go over the ground, units per second), seat.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'characters'))
sys.dont_write_bytecode = True
import bpy  # noqa: E402
import body  # noqa: E402
import faces  # noqa: E402
import glb  # noqa: E402
from people import PEOPLE  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'office', 'models')
SCALE = 0.96 / body.HEIGHT['umc']                       # the game's units to a metre
RIGS = ('rig-umc', 'rig-women')
CLIPS = ('idle', 'idle-shift', 'idle-look', 'idle-fold', 'talk', 'phone', 'walk-slow', 'walk', 'walk-fast', 'walk-brisk', 'sprint', 'run',
         'sit', 'sit-talk', 'emote-yes', 'emote-no', 'interact-right')
LIMIT = 600 * 1024                                      # bytes of a written file
JOBS = 4                                                # so many Blenders side by side when everybody is built


def make_person(pid, spec):
    body.reset()
    objs = body.build_person(pid, spec)
    path = os.path.join(tempfile.mkdtemp(), pid + '.glb')
    body.export_glb(path, objs, False)
    with open(path, 'rb') as fh:
        data, size = glb.pack_person(fh.read(), SCALE)
    col = spec['colors']
    far, near = faces.pictures(spec['rig'], spec.get('face', {}), col['Skin'], col.get('Brow', body.hex_mix(col['Hair'], col['Skin'], .10)),
                               seed=sum(map(ord, pid)))
    src = {'umc': 'Ultimate Modular Men', 'women': 'Ultimate Modular Women'}[spec['rig']]
    n = glb.write_js(os.path.join(OUT, pid + '.js'), pid, data, f'Quaternius\' {src} (CC0, quaternius.com)', glb.webp(far, 92), glb.webp(near, 88))
    print(f'{pid}: {size["vertices"]} vertices, {size["triangles"]} triangles, js {n // 1024} KB' + ('  PROBLEM: too large' if n > LIMIT else ''))
    return n <= LIMIT


def make_rig(rid):
    with open(os.path.join(ROOT, 'mocap', rid + '.glb'), 'rb') as fh:
        data, extras = glb.pack_rig(fh.read(), SCALE, CLIPS)
    n = glb.write_js(os.path.join(OUT, rid + '.js'), rid, data, 'mocap/ (credits: mocap/README.md)')
    print(f'{rid}: {len(CLIPS)} clips, js {n // 1024} KB, {extras}')
    return True


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if '--list' in argv:
        for pid, sp in PEOPLE.items():
            print(f'{pid:20} {sp["who"]:34} {sp["note"]}')
        return
    todo = []
    for a in argv:
        todo += [p for p in PEOPLE if p.startswith('man-')] if a == 'men' else [p for p in PEOPLE if p.startswith('woman-')] if a == 'women' \
            else list(RIGS) if a == 'rigs' else [a]
    unknown = [p for p in todo if p not in PEOPLE and p not in RIGS]
    if unknown:
        raise SystemExit('unknown id(s): ' + ', '.join(unknown))
    todo = todo or list(RIGS) + list(PEOPLE)
    os.makedirs(OUT, exist_ok=True)
    if len(todo) > JOBS:
        runs = [subprocess.Popen([bpy.app.binary_path, '-b', '--factory-startup', '--python', os.path.abspath(__file__), '--'] + todo[i::JOBS],
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for i in range(JOBS)]
        bad = 0
        for r in runs:
            text = r.communicate()[0]
            lines = [s for s in text.splitlines() if s.split(':')[0] in todo and ' KB' in s]
            print('\n'.join(lines))
            if r.returncode or 'PROBLEM' in text:
                bad += 1
                print(text[-3000:])
        missing = [p for p in todo if not os.path.exists(os.path.join(OUT, p + '.js'))]
        if bad or missing:
            raise SystemExit(f'failed ({", ".join(missing) or "see above"})')
        return
    bad = [p for p in todo if not (make_rig(p) if p in RIGS else make_person(p, PEOPLE[p]))]
    if bad:
        raise SystemExit('failed: ' + ', '.join(bad))


try:
    main()
except BaseException:                                   # (Blender goes on after an error in a script: not this one)
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(1)
