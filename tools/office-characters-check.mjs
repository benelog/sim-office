// Check the people of Sim Office (office/models/man-*.js, woman-*.js and their rigs rig-*.js, made by
// tools/office-characters.py) without a browser: decode the base64 .glb and read it.
//
//   node tools/office-characters-check.mjs              # every person and rig
//   node tools/office-characters-check.mjs man-suit     # only these
//   node tools/office-characters-check.mjs --anims      # also list each rig's clips (length, tracks)
//
// A person fails when: it is not one skinned mesh of one part with no animations; a vertex attribute or an extra the game
// reads is missing (engine/person.js); its height at the model's size is out of HEIGHT or with `tall` out of TALL; its
// feet are not at y = 0 (± 0.015) or its toes do not point to +Z; its extras.rig names no rig file; one of its bones is
// missing from the rig (but the joints' own: JOINTS) or has another rest transform there; it has no pictures of the face
// (SO_FACES); the file is over LIMIT.
// A rig fails when: it has a mesh, its clips are not exactly CLIPS, a track names a node it lacks, or the speed of a
// cycle or the seat is missing from the armature's extras.
// Also: everybody of the cast and the heroes (office/data/db.js) has a file, and everybody has a look of their own.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = path.join(ROOT, 'office', 'models');
const CYCLES = ['walk-slow', 'walk', 'walk-fast', 'walk-brisk', 'sprint', 'run'];
const CLIPS = ['idle', 'idle-shift', 'idle-look', 'idle-fold', 'talk', 'phone', ...CYCLES, 'sit', 'sit-talk', 'emote-yes', 'emote-no', 'interact-right'];
const HEIGHT = { 'rig-umc': [0.93, 1.0], 'rig-women': [0.84, 0.93] }, TALL = [0.82, 1.04], LIMIT = 600 * 1024;
const JOINTS = /^(Cap|Elbow|Knee)\.[LR]$/, ATTRIBUTES = ['POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0', '_PART', '_LEG'];
const EXTRAS = ['rig', 'hair', 'tall', 'broad', 'face', 'reach', 'palette'];

const args = process.argv.slice(2);
const listAnims = args.includes('--anims');
const only = args.filter(a => !a.startsWith('--'));

function read(id) {
  const src = fs.readFileSync(path.join(DIR, id + '.js'), 'utf8');
  const m = src.match(/\(window\.SO_MODELS = window\.SO_MODELS \|\| \{\}\)\['([^']+)'\] = '([A-Za-z0-9+/=]+)';/);
  if (!m) throw new Error('not a SO_MODELS file');
  const bin = Buffer.from(m[2], 'base64');
  if (bin.readUInt32LE(0) !== 0x46546c67) throw new Error('not a .glb');
  const len = bin.readUInt32LE(12);
  const json = JSON.parse(bin.subarray(20, 20 + len).toString('utf8'));
  const data = bin.subarray(20 + len + 8);
  return { key: m[1], size: src.length, faces: (src.match(/data:image\/webp;base64,[A-Za-z0-9+/=]{1000,}/g) || []).length, json, data };
}
function shorts(g, ai, by) {    // the positions: normalized shorts times `by`
  const a = g.json.accessors[ai], v = g.json.bufferViews[a.bufferView];
  if (a.componentType !== 5122 || a.type !== 'VEC3') throw new Error('positions are not shorts');
  const off = v.byteOffset || 0, stride = v.byteStride || 6, out = [];
  for (let i = 0; i < a.count; i++) out.push([0, 1, 2].map(k => g.data.readInt16LE(off + i * stride + k * 2) / 32767 * by));
  return out;
}
const near = (a, b, e) => a.length === b.length && a.every((v, i) => Math.abs(v - b[i]) < e);
const trs = (n) => [...(n.translation || [0, 0, 0]), ...(n.rotation || [0, 0, 0, 1]), ...(n.scale || [1, 1, 1])];
const r3 = (v) => Math.round(v * 1000) / 1000;

const all = fs.readdirSync(DIR).filter(f => /^(man|woman|rig)-.*\.js$/.test(f)).map(f => f.slice(0, -3)).sort();
const ids = only.length ? only : all;
const rigs = {};
let failed = 0;
for (const id of all.filter(i => i.startsWith('rig-'))) {
  try { rigs[id] = read(id); } catch (e) { /* reported below */ }
}
for (const id of ids.slice().sort((a, b) => (b.startsWith('rig-') - a.startsWith('rig-')) || a.localeCompare(b))) {
  const problems = [];
  let g;
  try { g = read(id); } catch (e) { console.log(`${id}: ${e.message}`); failed++; continue; }
  const j = g.json, nodes = j.nodes || [];
  const anims = (j.animations || []).map(a => a.name);
  if (g.key !== id) problems.push(`key '${g.key}' is not the file name`);
  if ((j.images || []).length || (j.buffers || []).some(b => b.uri)) problems.push('images or external buffers');
  if (g.size > LIMIT) problems.push(`${Math.round(g.size / 1024)} KB is over ${LIMIT / 1024} KB`);
  let line;
  if (id.startsWith('rig-')) {
    const arm = nodes.find(n => n.name === id);
    if ((j.meshes || []).length) problems.push('a rig has a mesh');
    if ([...anims].sort().join() !== [...CLIPS].sort().join()) problems.push(`clips ${anims.join(' ')}`);
    for (const a of j.animations || []) for (const c of a.channels) if (!nodes[c.target.node]) problems.push(`${a.name}: a track without its node`);
    const ex = (arm && arm.extras) || {};
    if (typeof ex.seat !== 'number') problems.push('extras.seat missing');
    for (const k of CYCLES) if (!(ex.speeds && ex.speeds[k] > 0)) problems.push(`no speed for ${k}`);
    line = `${id}: js ${Math.round(g.size / 1024)} KB, ${nodes.length - 1} bones, clips ${anims.length}, speeds ${JSON.stringify(ex.speeds)}, seat ${ex.seat}`;
    if (listAnims) for (const a of j.animations || []) {
      const t = Math.max(...a.samplers.map(s => j.accessors[s.input].max[0]));
      line += `\n    ${a.name.padEnd(15)} ${t.toFixed(2)} s, ${a.channels.length} tracks`;
    }
  } else {
    if ((j.meshes || []).length !== 1 || (j.skins || []).length !== 1) problems.push(`${(j.meshes || []).length} meshes, ${(j.skins || []).length} skins`);
    if (anims.length) problems.push(`animations in a person: ${anims.join(' ')}`);
    const arm = nodes.find(n => n.name === id);
    const rigId = arm && arm.extras && arm.extras.rig;
    const rig = rigs[rigId];
    if (!arm) problems.push(`no node ${id}`);
    if (!rig) problems.push(`rig '${rigId}' not found`);
    const ex = (arm && arm.extras) || {};
    for (const k of EXTRAS) if (ex[k] == null) problems.push(`extras.${k} missing`);
    const prims = (j.meshes[0] || { primitives: [] }).primitives;
    if (prims.length !== 1) problems.push(`${prims.length} parts`);
    for (const k of ATTRIBUTES) if (prims[0].attributes[k] == null) problems.push(`no ${k}`);
    if (g.faces !== 2) problems.push(`${g.faces} pictures of the face`);
    // rest-pose mesh bounds (a skinned mesh is drawn in its bind space) and the feet
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity], pos = shorts(g, prims[0].attributes.POSITION, ex.reach), verts = pos.length;
    pos.forEach(q => q.forEach((x, k) => { min[k] = Math.min(min[k], x); max[k] = Math.max(max[k], x); }));
    const H = HEIGHT[rigId] || [0, 9], real = max[1] * ex.tall;
    if (max[1] < H[0] || max[1] > H[1]) problems.push(`height ${r3(max[1])} at the model's size`);
    if (real < TALL[0] || real > TALL[1]) problems.push(`height ${r3(real)}`);
    if (Math.abs(min[1]) > 0.015) problems.push(`feet at y ${r3(min[1])}`);
    const feet = pos.filter(q => q[1] < 0.05);
    const toes = Math.max(...feet.map(q => q[2])), heels = -Math.min(...feet.map(q => q[2]));
    if (!(toes > heels)) problems.push(`toes point to -Z (feet z ${r3(-heels)}..${r3(toes)})`);
    // the bones must be the rig's bones, with the same rest transforms
    if (rig) {
      const rn = Object.fromEntries(rig.json.nodes.map(n => [n.name, n]));
      const joints = j.skins[0].joints.map(i => nodes[i]);
      const bad = joints.filter(n => !JOINTS.test(n.name)).filter(n => !rn[n.name] || !near(trs(n), trs(rn[n.name]), 2e-3)).map(n => n.name);
      if (bad.length) problems.push(`bones unlike ${rigId}: ${bad.slice(0, 6).join(' ')}${bad.length > 6 ? ' …' : ''}`);
    }
    line = `${id}: js ${Math.round(g.size / 1024)} KB, ${rigId}, height ${r3(real)}, ${verts} vertices, ${j.accessors[prims[0].indices].count / 3} triangles, hair ${ex.hair}, skin ${((ex.palette || []).find(p => p[0] === 'Skin') || [])[1]}`;
  }
  const hard = problems.filter(p => !p.startsWith('(note'));
  console.log(line + (problems.length ? '\n  ' + (hard.length ? 'PROBLEMS: ' : '') + problems.join('; ') : ''));
  if (hard.length) failed++;
}
if (!only.length) {             // everybody of the game has a file, and nobody a double
  const db = {};
  new Function('window', fs.readFileSync(path.join(ROOT, 'office', 'data', 'db.js'), 'utf8'))(db);
  const who = {};
  for (const n of db.SO_DB.npcs) (who[n.model] = who[n.model] || []).push(n.id);
  for (const h of db.SO_DB.heroes) if (!all.includes(h.model)) { console.log(`hero ${h.id}: no file for ${h.model}`); failed++; }
  for (const [m, ids] of Object.entries(who)) {
    if (!all.includes(m)) { console.log(`${ids}: no file for ${m}`); failed++; }
    if (ids.length > 1) { console.log(`${ids.join(' and ')} both look like ${m}`); failed++; }
  }
}
console.log(failed ? `${failed} file(s) with problems` : `ok: ${ids.length} file(s)`);
process.exit(failed ? 1 : 0);
