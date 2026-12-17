"""The written files of the people and their rigs (tools/office-characters.py): Blender's .glb made small and to the
game's scale.  Plain bytes and numpy; Blender is asked only for the .webp pictures (webp()).

A person leaves Blender as a .glb of a dozen parts, one a colour, in metres.  pack_person makes of it one skinned part:
- POSITION shorts (of `reach`, the node's extras: the game multiplies), NORMAL bytes, JOINTS_0, WEIGHTS_0 bytes
- TEXCOORD_0 shorts: where on the person's far picture a vertex of the face or an ear lies (everything else: its blank)
- _PART bytes: the number of its colour in the extras' `palette`, how shut in it is (body.py occlude)
- _LEG bytes: trousers (round the leg, up it), hair (to its strand's end, gloss, raggedness) or thin skin; the fourth
  255 on trousers and hair (body.py)
`palette`: [name, '#rrggbb', kind] a colour; kind 0 cloth, 1 skin, 2 hair, 3 shoes, glasses.
"""
import base64
import json
import math
import os
import struct
import tempfile

import numpy as np

KINDS = {'Skin': 1, 'Hair': 2, 'HairFade': 2, 'HairFade2': 2, 'Bridge': 2, 'Beard': 2, 'Glasses': 3}
SHOES = ('feet', 'Red_Dark', 'Sole', 'Lace', 'Bar')
TYPES = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


class Glb:
    def __init__(self, data):
        n = struct.unpack('<I', data[12:16])[0]
        self.j = json.loads(data[20:20 + n])
        self.bin = data[20 + n + 8:]

    def get(self, i):
        """An accessor as an array (count, width)."""
        a = self.j['accessors'][i]
        v = self.j['bufferViews'][a['bufferView']]
        t, w = np.dtype(TYPES[a['componentType']]), WIDTH[a['type']]
        off, step = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride', 0)
        if step and step != t.itemsize * w:
            raw = np.frombuffer(self.bin, 'u1', step * (a['count'] - 1) + t.itemsize * w, off)
            idx = np.arange(a['count'])[:, None] * step + np.arange(t.itemsize * w)
            return np.frombuffer(raw[idx].tobytes(), t).reshape(a['count'], w)
        return np.frombuffer(self.bin, t, a['count'] * w, off).reshape(a['count'], w)


class Writer:
    def __init__(self):
        self.views, self.accessors, self.blob = [], [], bytearray()

    def add(self, arr, kind, normalized=False, target=None, bounds=False):
        arr = np.ascontiguousarray(arr)
        code = next(k for k, v in TYPES.items() if np.dtype(v) == arr.dtype)
        w = WIDTH[kind]
        size = arr.dtype.itemsize * w
        data, view = arr, {}
        if target == 34962 and size % 4:                   # (vertex attributes start on four bytes)
            pad = 4 - size % 4
            data = np.zeros((len(arr), size + pad), 'u1')
            data[:, :size] = np.frombuffer(arr.tobytes(), 'u1').reshape(len(arr), size)
            view['byteStride'] = size + pad
        self.blob += b'\0' * (-len(self.blob) % 4)
        raw = data.tobytes()
        view.update(buffer=0, byteOffset=len(self.blob), byteLength=len(raw))
        if target:
            view['target'] = target
        self.blob += raw
        self.views.append(view)
        acc = dict(bufferView=len(self.views) - 1, componentType=code, count=len(arr), type=kind)
        if normalized:
            acc['normalized'] = True
        if bounds:
            f = arr.reshape(len(arr), w)
            acc['min'], acc['max'] = [x.item() for x in f.min(0)], [x.item() for x in f.max(0)]
        self.accessors.append(acc)
        return len(self.accessors) - 1

    def done(self, j):
        j = dict(j, accessors=self.accessors, bufferViews=self.views, buffers=[dict(byteLength=len(self.blob))])
        js = json.dumps(j, separators=(',', ':')).encode()
        js += b' ' * (-len(js) % 4)
        blob = bytes(self.blob) + b'\0' * (-len(self.blob) % 4)
        return (struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A)
                + js + struct.pack('<II', len(blob), 0x004E4942) + blob)


def scaled_nodes(j, k):
    nodes = json.loads(json.dumps(j['nodes']))
    for n in nodes:
        if 'translation' in n:
            n['translation'] = [round(v * k, 7) for v in n['translation']]
    return nodes


def hexa(mat):
    out = []
    for c in mat.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3]:
        out.append(round(255 * (c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055)))
    return '#%02x%02x%02x' % tuple(out)


def kind_of(name):
    return KINDS.get(name, 3 if name in SHOES or 'feet' in name else 0)


def pack_person(data, k, extras=None):
    g = Glb(data)
    j = g.j
    if len(j['meshes']) != 1 or len(j['skins']) != 1 or j.get('animations'):
        raise SystemExit(f'{len(j["meshes"])} meshes, {len(j["skins"])} skins, {len(j.get("animations", []))} animations')
    out = {key: [] for key in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0', 'part', 'leg')}
    index, palette, base = [], [], 0
    prims = sorted(j['meshes'][0]['primitives'], key=lambda p: kind_of(j['materials'][p['material']]['name']))
    for p in prims:
        at, m = p['attributes'], j['materials'][p['material']]
        n = j['accessors'][at['POSITION']]['count']
        for key in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'):
            out[key].append(g.get(at[key]).astype(float))
        occ = g.get(at['_OCC']).astype(float) if '_OCC' in at else np.zeros((n, 1))
        out['part'].append(np.concatenate([np.full((n, 1), len(palette)), np.clip(np.round(occ * 255), 0, 255)], 1))
        leg = g.get(at['_LEG']).astype(float) if '_LEG' in at else np.zeros((n, 3))
        q = np.clip(np.round(leg * 255), 0, 255)
        out['leg'].append(np.concatenate([q, np.where(q[:, :2].any(1), 255, 0)[:, None]], 1))
        index.append(g.get(p['indices']).astype(int).ravel() + base)
        palette.append([m['name'], hexa(m), kind_of(m['name'])])
        base += n
    out = {key: np.concatenate(v) for key, v in out.items()}
    index = np.concatenate(index)
    pos = out['POSITION'] * k
    reach = float(np.abs(pos).max()) * 1.0001
    nor = out['NORMAL'] / np.maximum(np.linalg.norm(out['NORMAL'], axis=1, keepdims=True), 1e-9)
    w = out['WEIGHTS_0'] / out['WEIGHTS_0'].sum(1, keepdims=True)
    q = np.floor(w * 255)
    q[np.arange(len(q)), w.argmax(1)] += 255 - q.sum(1)         # (the bytes add up to exactly 255)
    W = Writer()
    V = 34962
    attributes = {
        'POSITION': W.add(np.round(pos / reach * 32767).astype('<i2'), 'VEC3', True, V, True),
        'NORMAL': W.add(np.round(nor * 127).astype('i1'), 'VEC3', True, V),
        'TEXCOORD_0': W.add(np.clip(np.round(out['TEXCOORD_0'] * 65535), 0, 65535).astype('<u2'), 'VEC2', True, V),
        'JOINTS_0': W.add(out['JOINTS_0'].astype('u1'), 'VEC4', False, V),
        'WEIGHTS_0': W.add(q.astype('u1'), 'VEC4', True, V),
        '_PART': W.add(out['part'].astype('u1'), 'VEC2', False, V),
        '_LEG': W.add(out['leg'].astype('u1'), 'VEC4', False, V),
    }
    tri = W.add(index.astype('<u2' if base < 65536 else '<u4')[:, None], 'SCALAR', False, 34963)
    skin = dict(j['skins'][0])
    ibm = g.get(skin['inverseBindMatrices']).copy()
    ibm[:, 12:15] *= k
    skin['inverseBindMatrices'] = W.add(ibm.astype('<f4'), 'MAT4')
    nodes = scaled_nodes(j, k)
    arm = next(n for n in nodes if 'rig' in n.get('extras', {}))
    arm['extras'].update(extras or {}, reach=round(reach, 7), palette=palette)
    f = json.loads(arm['extras']['face'])
    f[6] = round(f[6] * k, 6)                                    # (a cell's width on the face)
    arm['extras']['face'] = f
    mesh = dict(name=j['meshes'][0].get('name'), primitives=[dict(attributes=attributes, indices=tri, material=0)])
    made = dict(asset=j['asset'], scene=0, scenes=j['scenes'], nodes=nodes, meshes=[mesh], skins=[skin],
                materials=[dict(name='Person', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0))])
    return W.done(made), dict(vertices=base, triangles=len(index) // 3)


def pack_rig(data, k, clips):
    """A rig of mocap/ at the game's scale with `clips` of its animations; turns as shorts."""
    g = Glb(data)
    j, W = g.j, Writer()
    nodes = scaled_nodes(j, k)
    for n in nodes:
        x = n.get('extras', {})
        if 'speeds' in x:
            x['speeds'] = {c: round(v * k, 3) for c, v in json.loads(x['speeds']).items() if c in clips}
            x['walk_speed'], x['run_speed'] = x['speeds']['walk'], x['speeds']['sprint']
    times, anims = {}, []
    have = {a['name']: a for a in j['animations']}
    for name in clips:
        a = have[name]
        samplers, channels = [], []
        for c in a['channels']:
            s = a['samplers'][c['sampler']]
            t = g.get(s['input'])
            key = t.tobytes()
            if key not in times:
                times[key] = W.add(t.astype('<f4'), 'SCALAR', bounds=True)
            v = g.get(s['output']).astype(float)
            if c['target']['path'] == 'translation':
                o = W.add((v * k).astype('<f4'), 'VEC3')
            else:
                o = W.add(np.round(np.clip(v, -1, 1) * 32767).astype('<i2'), 'VEC4', True)
            channels.append(dict(sampler=len(samplers), target=c['target']))
            samplers.append(dict(input=times[key], output=o, interpolation=s.get('interpolation', 'LINEAR')))
        anims.append(dict(name=name, channels=channels, samplers=samplers))
    made = {key: v for key, v in j.items() if key in ('asset', 'scene', 'scenes')}
    return W.done(dict(made, nodes=nodes, animations=anims)), [n['extras'] for n in nodes if 'speeds' in n.get('extras', {})][0]


def webp(rgb, quality):
    """An (h, w, 3) picture of bytes as .webp bytes."""
    import bpy
    h, w, _ = rgb.shape
    img = bpy.data.images.new('picture', w, h, alpha=False)
    px = np.ones((h, w, 4), 'f4')
    px[..., :3] = rgb[::-1] / 255.0
    img.pixels.foreach_set(px.ravel())
    img.file_format = 'WEBP'
    fd, path = tempfile.mkstemp('.webp')
    os.close(fd)
    img.save(filepath=path, quality=quality)
    bpy.data.images.remove(img)
    with open(path, 'rb') as fh:
        data = fh.read()
    os.remove(path)
    return data


def write_js(path, pid, data, source, far=None, near=None):
    """office/models/<id>.js: the game runs from file://, so everything is base64 in scripts."""
    b64 = lambda b: base64.b64encode(b).decode('ascii')         # noqa: E731
    with open(path, 'w') as fh:
        fh.write(f'/* Generated by tools/office-characters.py from {source}. Do not edit. */\n'
                 f"(window.SO_MODELS = window.SO_MODELS || {{}})['{pid}'] = '{b64(data)}';\n")
        if far:
            fh.write(f"(window.SO_FACES = window.SO_FACES || {{}})['{pid}'] = {{ far: 'data:image/webp;base64,{b64(far)}', "
                     f"near: 'data:image/webp;base64,{b64(near)}' }};\n")
    return os.path.getsize(path)
