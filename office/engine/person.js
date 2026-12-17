/* Sim Office — how a person is drawn and moves: their one material (cloth, skin, hair, the drawn face), the joints between
   the bones, blinking, speaking, standing about and the gait for a speed. One of the engine's plain scripts (office/engine,
   office/systems) that share one scope; office/index.html loads them in order. See office/PLAN.md. */
'use strict';
// ---------------------------------------------------------------- a person's mesh (tools/characters/glb.py)
// A person of office/models/ is one skinned mesh: a vertex says which colour of the person's palette it has (_PART.x), how
// shut in it is by the rest of them (_PART.y) and, for trousers and hair, where on them it lies (_LEG). The shader makes of
// the flat colours what they are: cloth that folds and is a little unevenly dyed, trousers with their seams and worn
// denim, a checked shirt, hair in strands, curls or braids that ends strand by strand, skin with the face's pictures on
// it (SO_FACES: one for across the room, one for near; tools/characters/faces.py). After the people of yonsei-1997
// (web/src/characters.js), here on the toon material with a ramp without steps, so they are lit as the world is.
const PERSON_M = 0.96 / 1.765;                  // units of the game to a metre of the model (tools/office-characters.py SCALE)
const isPerson = (g) => { let x = null; g.scene.traverse(o => { if (o.userData && o.userData.palette) x = o.userData; }); return x; };
const personRamp = (function () {               // the light on a surface by how far it turns away: the world's five steps, eased
  const at = [78, 92, 132, 182, 226, 255], n = 48, d = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const x = i / (n - 1) * (at.length - 1), k = Math.min(at.length - 2, Math.floor(x));
    d[i] = Math.round(at[k] + (at[k + 1] - at[k]) * (x - k));
  }
  const t = new T.DataTexture(d, n, 1, T.RedFormat);
  t.minFilter = t.magFilter = T.LinearFilter;
  t.needsUpdate = true;
  return t;
})();
const faceTexture = (url) => {
  const t = new T.Texture();
  t.colorSpace = T.SRGBColorSpace;
  t.flipY = false;
  t.anisotropy = 4;
  t.ready = new Promise(ok => { const i = new Image(); i.onload = () => { t.image = i; t.needsUpdate = true; ok(); }; i.onerror = () => ok(); i.src = url; });
  return t;
};
// the loaded .glb made ready to draw: plain attributes, the colours laid on, the face's pictures read
async function preparePerson(g, name) {
  const x = isPerson(g);
  let mesh = null;
  g.scene.traverse(o => { if (o.isSkinnedMesh) mesh = o; });
  const s = mesh.geometry.attributes, n = s.position.count, geo = new T.BufferGeometry();
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), col = new Float32Array(n * 3), part = new Float32Array(n * 2), leg = new Uint8Array(n * 4);
  const pal = x.palette.map(([id, hex, kind]) => ({ id, c: eased(new T.Color(hex)), kind, denim: kind ? 0 : denim(new T.Color(hex)) }));
  x.id = name; x.pal = pal; x.part = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const p = pal[s._part.getX(i)];
    pos[i * 3] = s.position.getX(i) * x.reach; pos[i * 3 + 1] = s.position.getY(i) * x.reach; pos[i * 3 + 2] = s.position.getZ(i) * x.reach;
    nor[i * 3] = s.normal.getX(i); nor[i * 3 + 1] = s.normal.getY(i); nor[i * 3 + 2] = s.normal.getZ(i);
    col[i * 3] = p.c.r; col[i * 3 + 1] = p.c.g; col[i * 3 + 2] = p.c.b;
    x.part[i] = s._part.getX(i);
    part[i * 2] = p.id === 'Check' ? 4 : p.denim ? 5 + p.denim : p.kind; part[i * 2 + 1] = s._part.getY(i) / 255;
    for (let k = 0; k < 4; k++) leg[i * 4 + k] = s._leg.getComponent(i, k);
  }
  const set = (key, arr, w, norm) => geo.setAttribute(key, new T.BufferAttribute(arr, w, !!norm));
  set('position', pos, 3); set('normal', nor, 3); set('color', col, 3); set('part', part, 2); set('leg', leg, 4, true);
  geo.setAttribute('uv', s.uv); geo.setAttribute('skinIndex', s.skinIndex); geo.setAttribute('skinWeight', s.skinWeight);
  geo.setIndex(mesh.geometry.index);
  geo.boundingSphere = new T.Sphere(new T.Vector3(0, 0.5, 0), 0.75);
  mesh.geometry = geo;
  mesh.boundingSphere = new T.Sphere(new T.Vector3(0, 0.5, 0), 0.95);      // (whatever the arms do, and sitting)
  mesh.frustumCulled = true;
  const pics = (window.SO_FACES || {})[name] || {};
  x.look = {
    far: faceTexture(pics.far), near: faceTexture(pics.near), hair: { straight: 0, curl: 1, braid: 2, none: 3 }[x.hair] || 0, mouth: new T.Vector4(x.face[0], x.face[1], x.face[2], x.face[3]), lip: new T.Vector2(x.face[4], x.face[5]),
    cell: x.face[6], cheer: x.face[7]
  };
  await Promise.all([x.look.far.ready, x.look.near.ready]);
  mesh.material = personMaterial(x.look);
  return x;
}
// the film curve of the renderer (ACES) deepens strong colours; people are laid on a little paler against it
function eased(c) {
  const l = 0.3 * c.r + 0.59 * c.g + 0.11 * c.b, k = 0.14;
  return c.setRGB((c.r + (l - c.r) * k) * 1.06 + 0.003, (c.g + (l - c.g) * k) * 1.06 + 0.003, (c.b + (l - c.b) * k) * 1.06 + 0.003);
}
// how washed out a pair of trousers of this colour is: 0 not denim, 1 dark, 2 mid (and black), 3 pale
const DENIM = [['#44628f', 2], ['#1e2b4a', 1], ['#8fabcc', 3], ['#26272b', 2]].map(([h, w]) => [new T.Color(h), w]);
function denim(c) {
  const d = DENIM.find(([k]) => Math.abs(k.r - c.r) + Math.abs(k.g - c.g) + Math.abs(k.b - c.b) < 0.02);
  return d ? d[1] : 0;
}

// ---------------------------------------------------------------- the material
// all lengths are in metres of the model at rest (vRest)
const MOUTH_GLSL = `
uniform vec4 uFaceAct, uMouth;                  // how far the lips are parted (of the face's cell), the smile, -, a cell's width
uniform vec2 uLip;                              // uMouth: the lips' line: height, half width, its rise to the corners (t^2, t^3)
float pLipLine( float t ) { float a = min( abs( t ), 1.0 ); return uMouth.x - a * a * ( uMouth.z + uMouth.w * a ) + 0.002667 * exp( - 25.0 * t * t ); }
float pLipLow( float t ) { return max( uLip.x * pow( max( 1e-6, 1.0 - t * t / 0.6724 ), 0.7 ), 0.005333 ); }
float pMouthGap( float t ) { return uFaceAct.x * pow( max( 1e-6, 1.0 - t * t / 0.64 ), 0.8 ) * step( abs( t ), 0.8 ); }
`;
const PERSON_VERT_HEAD = `#include <common>
attribute vec2 part;
attribute vec4 leg;
varying vec2 vPart;
varying vec3 vRest, vRestN, vHairT;
varying vec4 vLeg;
varying vec2 vFace;                             // where on the person's far picture (x over 0.667: the ear, the bare skin)
${MOUTH_GLSL}`;
const PERSON_VERT_BEGIN = `#include <begin_vertex>
  vPart = part; vLeg = leg; vRest = position / ${PERSON_M.toFixed(6)}; vRestN = normal; vFace = uv;
  if ( uFaceAct.x + uFaceAct.y > 0.0 && part.x > 0.5 && part.x < 1.5 && uv.x < 0.6666 ) {
    vec2 fC = vec2( uv.x * 1.5, uv.y );
    float fT = ( fC.x - 0.5 ) / uMouth.y;
    float fB = fC.y - pLipLine( fT ), fLow = pLipLow( fT ), fUnder = step( 0.2 * fLow, fB );
    float fDown = fUnder * ( 1.0 - smoothstep( fLow, fLow + 0.06, fB ) );
    float fUp = ( 1.0 - fUnder ) * ( 1.0 - smoothstep( 0.5 * uLip.y, uLip.y + 0.03, - fB ) );
    float fY = pMouthGap( fT ) * ( 0.16 * fUp - 0.84 * fDown );
    vec2 fD = vec2( ( abs( fT ) - 1.0 ) * uMouth.y, fC.y - pLipLine( 1.0 ) );
    float fS = uFaceAct.y * exp( - dot( fD, fD ) / 0.004356 );
    transformed.xy += vec2( sign( fT ) * 0.016 * fS, fY + 0.017 * fS ) * uFaceAct.w;
  }`;
const PERSON_VERT_SKIN = `#include <skinning_vertex>
  vHairT = vec3( 0.0 );
  if ( part.x > 1.5 && part.x < 2.5 ) {         // which way a hair runs: down the head from the crown
    vec3 hR = vec3( vRest.x, 0.0, vRest.z + 0.04 );
    hR /= max( length( hR ), 1e-4 );
    vec3 hT = cross( vec3( hR.z, 0.0, - hR.x ), normal );
    if ( dot( normal, hR ) < - 0.3 ) hT = - hT;
    if ( dot( hT, hT ) < 0.04 ) hT = cross( normal, cross( vec3( 0.0, - 1.0, 0.0 ), normal ) );
    #ifdef USE_SKINNING
      hT = ( skinMatrix * vec4( hT, 0.0 ) ).xyz;
    #endif
    vHairT = normalMatrix * hT;
  }`;
const PERSON_FRAG_HEAD = `#include <common>
varying vec2 vPart;
varying vec3 vRest, vRestN, vHairT;
varying vec4 vLeg;
varying vec2 vFace;
uniform sampler2D uNear;
uniform float uShut, uHair;
${MOUTH_GLSL}
float pLine( float x, float w, float d ) { return clamp( ( w - abs( x ) ) / max( d, 1e-5 ) + 0.5, 0.0, 1.0 ) * min( 1.0, 2.0 * w / max( d, 1e-5 ) ); }
float pHash2( vec2 p ) { vec3 q = fract( p.xyx * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float pRing( vec2 p, float per ) {              // noise that comes round again after per cells of x (the round of a head)
  vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f );
  float x0 = mod( i.x, per ), x1 = mod( i.x + 1.0, per );
  return mix( mix( pHash2( vec2( x0, i.y ) ), pHash2( vec2( x1, i.y ) ), f.x ), mix( pHash2( vec2( x0, i.y + 1.0 ) ), pHash2( vec2( x1, i.y + 1.0 ) ), f.x ), f.y );
}
// strands side by side, half as many each time the round of the head halves towards the crown; even grey where they are
// finer than a pixel
float pStrands( float a, float s, float lv, float per, float px ) {
  float l0 = floor( lv ), fr = lv - l0, p0 = per * exp2( l0 );
  float n = mix( pRing( vec2( a * p0, s + 17.0 * l0 ), p0 ), pRing( vec2( a * p0 * 2.0, s + 17.0 * l0 + 17.0 ), p0 * 2.0 ), fr );
  return mix( n, 0.5, smoothstep( 0.45, 1.0, px * p0 * ( 1.0 + fr ) ) );
}
float pHash( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float pNoise( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
  return mix( mix( mix( pHash( i ), pHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( pHash( i + vec3( 0, 1, 0 ) ), pHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
              mix( mix( pHash( i + vec3( 0, 0, 1 ) ), pHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( pHash( i + vec3( 0, 1, 1 ) ), pHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
// checked cloth of the colour base at q (in checks; d: checks to a pixel)
vec3 pPlaid( vec2 q, float d, vec3 base ) {
  vec2 c = abs( fract( q ) - 0.5 );
  vec2 band = clamp( ( 0.2 - c ) / max( d, 1e-4 ) + 0.5, 0.0, 1.0 );
  vec2 thin = clamp( ( c - 0.465 ) / max( d, 1e-4 ) + 0.5, 0.0, 1.0 ) * min( 1.0, 0.07 / max( d, 1e-4 ) );
  float far = smoothstep( 0.35, 0.9, d );
  band = mix( band, vec2( 0.4 ), far ); thin = mix( thin, vec2( 0.07 ), far );
  vec3 col = mix( base, base * vec3( 0.42, 0.46, 0.56 ), 0.5 * ( band.x + band.y ) );
  return mix( col, vec3( 0.86, 0.84, 0.78 ), 0.7 * max( thin.x, thin.y ) );
}
// the folds of cloth, as a height (m) over the rest pose
float pFolds( vec3 p, float trousers ) {
  float ax = abs( p.x ), n = pNoise( p * vec3( 12.0, 6.0, 11.0 ) ) - 0.5;
  if ( trousers > 0.5 ) {
    float h = vLeg.z * 1.25, front = vLeg.x;
    float stack = ( 1.0 - smoothstep( 0.04, 0.23, h ) ) * smoothstep( 0.0, 0.04, h );
    float knee = ( 1.0 - smoothstep( 0.01, 0.14, abs( h - 0.49 ) ) ) * ( 1.0 - 0.8 * front );
    float hip = 1.0 - smoothstep( 0.01, 0.12, abs( h - 0.93 ) );
    return 0.0032 * ( n + sin( h * 83.0 + p.x * 24.0 + n * 6.0 ) * ( 0.62 * stack + 0.68 * knee ) + 0.34 * hip * sin( ( p.y + ax * 0.34 ) * 91.0 + n * 7.0 ) );
  }
  float sleeve = smoothstep( 0.17, 0.24, ax );
  float bunch = 1.0 - smoothstep( 0.0, 0.11, min( abs( ax - 0.41 ), abs( ax - 0.58 ) ) );
  float waist = 1.0 - smoothstep( 0.0, 0.19, abs( p.y - 1.00 ) );
  float tuck = sin( 83.0 * ( sleeve > 0.5 ? ax + 0.45 * p.z : p.y + 0.23 * p.x ) + 10.0 * n );
  float drape = pNoise( p * vec3( 22.0, 3.0, 19.0 ) ) - 0.5;
  float side = smoothstep( 0.0, 0.12, ax ) * ( 1.0 - smoothstep( 0.16, 0.20, ax ) );
  return 0.0032 * ( n + drape * waist * ( 1.0 - sleeve ) + tuck * ( 0.34 * waist * side + 0.48 * bunch ) );
}`;
const PERSON_FRAG_COLOR = `
  float pKind = floor( vPart.x + 0.5 );         // 0 cloth, 1 skin, 2 hair, 3 shoes and glasses, 4 a checked shirt, 6-8 denim by its wash
  float pWash = pKind > 5.5 ? pKind - 5.0 : 0.0;
  float pSkin = pKind == 1.0 ? 1.0 : 0.0, pHair = pKind == 2.0 ? 1.0 : 0.0, pCloth = pKind == 0.0 || pKind > 3.5 ? 1.0 : 0.0;
  float pM = length( fwidth( vRest ) );         // metres to a pixel
  float pClose = 1.0 - smoothstep( 0.006, 0.02, pM );
  vec3 pTone = vColor.rgb;                      // the colour of the part
  diffuseColor.rgb = pTone;
  float pLegs = pCloth * step( 0.5, vLeg.w ) * step( 0.01, vLeg.x + vLeg.y );
  float pGloss = 0.0;
  if ( pSkin > 0.5 ) {
    // the face: the lips part as they speak (the strip under the line of the lips is the mouth's inside then), the eyes blink
    vec2 cell = vec2( vFace.x * 1.5, vFace.y ), at = cell;
    float onFace = step( vFace.x, 0.6666 ), mouthIn = 0.0, teeth = 0.0;
    vec2 dx = dFdx( cell ), dy = dFdy( cell );
    if ( uFaceAct.x > 0.0 && onFace > 0.5 ) {
      float fT = ( cell.x - 0.5 ) / uMouth.y, fB = cell.y - pLipLine( fT ), fH = 0.4 * pLipLow( fT ), fGap = pMouthGap( fT );
      float fA = fB * ( fH + fGap ) / fH;
      float fOn = step( 0.0, fB ) * step( fB, fH ) * step( 1e-5, fGap );
      mouthIn = fOn * clamp( ( fGap - fA ) / max( fwidth( fA ), 1e-6 ) + 0.5, 0.0, 1.0 );
      at.y += fOn * ( max( fA - fGap, 0.0 ) - fB );
      float fTh = min( 0.012 + 0.014 * uFaceAct.y, 0.62 * fGap );
      teeth = ( 1.0 - smoothstep( 0.75 * fTh, fTh, fA ) ) * ( 1.0 - smoothstep( 0.38, 0.72, abs( fT ) ) ) * smoothstep( 0.008, 0.026, uFaceAct.x );
    }
    vec3 drawn = textureGrad( map, vec2( at.x / 1.5, at.y ), dFdx( vFace ) * 0.6, dFdy( vFace ) * 0.6 ).rgb;
    float cellPx = 1.0 / max( max( length( dx ), length( dy ) ), 1e-6 );
    float near = onFace * smoothstep( 90.0, 190.0, cellPx );
    if ( near > 0.0 ) drawn = mix( drawn, textureGrad( uNear, at, dx, dy ).rgb, near );
    if ( uShut > 0.0 && onFace > 0.5 ) {        // the lids down: skin over the eye and the lashes' line
      vec2 e = vec2( ( abs( cell.x - 0.5 ) - 0.24 ) / 0.14, ( cell.y - 0.26 ) / 0.0867 );
      float lid = uShut * ( 1.0 - smoothstep( 0.8, 1.0, length( e ) ) );
      float lash = ( 1.0 - smoothstep( 0.09, 0.20, abs( e.y - 0.38 + 0.30 * e.x * e.x ) ) ) * step( abs( e.x ), 0.92 );
      drawn = mix( drawn, pTone * mix( vec3( 0.93, 0.89, 0.88 ), vec3( 0.07, 0.05, 0.05 ), lash ), lid );
    }
    drawn = mix( drawn, mix( vec3( 0.06, 0.017, 0.017 ), vec3( 0.62, 0.57, 0.50 ), teeth ), mouthIn );
    { float l = dot( drawn, vec3( 0.3, 0.59, 0.11 ) ); drawn = mix( drawn, vec3( l ), 0.14 ) * 1.06 + 0.003; }          // (as eased() does the rest)
    diffuseColor.rgb = drawn;
  }
  if ( pKind == 4.0 ) {                         // checks: round the trunk and up it; round a sleeve and along it
    float ax = abs( vRest.x ), k = 18.5, dq = pM * k;
    vec3 trunk = pPlaid( vec2( atan( vRest.x * 0.83, vRest.z ) * 2.546, vRest.y * k ), dq, pTone );
    trunk = mix( trunk, pPlaid( vRest.xz * k, dq, pTone ), smoothstep( 0.55, 0.8, abs( normalize( vRestN ).y ) ) );
    diffuseColor.rgb = ax > 0.215 ? pPlaid( vec2( atan( vRest.y - 1.40, vRest.z ) * 0.955, ax * k ), dq, pTone ) : trunk;
  }
  if ( pLegs > 0.5 ) {                          // trousers by a leg's own coordinates: seams, hem, pockets, and denim's wear
    vec2 a = normalize( vLeg.xy * 2.0 - 1.0 + 1e-4 ), da = fwidth( a );
    float h = vLeg.z * 1.25, dh = fwidth( h );
    float below = 1.0 - smoothstep( 0.80, 0.86, h );
    float thigh = smoothstep( 0.0, 0.8, a.x ) * smoothstep( 0.36, 0.62, h ) * ( 1.0 - smoothstep( 0.84, 1.02, h ) ) * 0.8;
    float knee = smoothstep( 0.1, 0.9, a.x ) * exp( - pow( ( h - 0.50 ) / 0.10, 2.0 ) );
    float seat = smoothstep( 0.1, 0.8, - a.x ) * exp( - pow( ( h - 0.97 ) / 0.085, 2.0 ) ) * ( 1.0 - smoothstep( 0.45, 0.9, abs( a.y ) ) );
    float worn = max( max( thigh, knee ), seat * 0.8 );
    float dark = max( smoothstep( 0.3, 0.95, - a.y ) * below * 0.7, ( 1.0 - smoothstep( 0.03, 0.09, h ) ) * 0.35 );
    float fade = pWash < 0.5 ? 0.0 : pWash < 1.5 ? 0.07 : pWash < 2.5 ? 0.25 : 0.55;
    vec3 pale = mix( vec3( 0.36, 0.37, 0.40 ), vec3( 0.60, 0.68, 0.78 ), smoothstep( 0.01, 0.04, vColor.b - vColor.r ) );
    diffuseColor.rgb = mix( diffuseColor.rgb, pale, fade * worn );
    diffuseColor.rgb *= 1.0 - dark * ( pWash < 0.5 ? 0.0 : 0.30 );
    float side = max( pLine( a.x, 0.035, da.x ) * step( 0.0, a.y ), pLine( a.x, 0.035, da.x ) * step( a.y, 0.0 ) * below );
    float hem = pLine( h - 0.030, 0.0035, dh ) + pLine( h - 1.105, 0.004, dh );
    float px = ( a.y - 0.06 ) / 0.50, foot = 0.865 - 0.03 * ( 1.0 - min( 1.0, abs( px ) ) );
    float pocket = step( a.x, -0.2 ) * max( max( pLine( abs( px ) - 1.0, 0.045, da.y / 0.50 ) * step( foot, h ) * step( h, 1.015 ),
      pLine( h - 1.015, 0.004, dh ) * step( abs( px ), 1.0 ) ), pLine( h - foot, 0.004, dh ) * step( abs( px ), 1.0 ) );
    float scoop = pLine( h - ( 1.105 - 0.17 * smoothstep( 0.30, 0.98, a.y ) ), 0.004, dh ) * step( 0.0, a.x ) * step( 0.30, a.y );
    diffuseColor.rgb *= 1.0 - max( max( side, min( 1.0, hem ) ), max( pocket, scoop ) ) * ( pWash < 0.5 ? 0.18 : 0.34 );
  }
  float pDye = pNoise( vRest * vec3( 9.0, 5.0, 9.0 ) ) * 0.6 + pNoise( vRest * vec3( 37.0, 23.0, 37.0 ) ) * 0.4;
  diffuseColor.rgb *= mix( 1.0, mix( 0.90 + 0.18 * pDye, 0.82 + 0.34 * pDye, pLegs * pWash / 3.0 ), pCloth );
  float pLock = 0.5, pFine = 0.5, pRelief = 0.0;
  if ( pHair > 0.5 ) {
    float px = pM, on = vLeg.w;                 // (the shell of hair; not the scalp painted under it)
    if ( on > 0.5 && vLeg.y < 0.5 ) {           // clipped hair and a beard: grain, thinning out at its edge
      float g = mix( 0.5, pNoise( vRest * vec3( 620.0, 420.0, 620.0 ) ), 1.0 - smoothstep( 0.0009, 0.0026, px ) );
      float clump = pNoise( vRest * vec3( 150.0, 90.0, 150.0 ) );
      if ( vLeg.x < 0.40 * vLeg.z * ( 0.45 + g + 0.15 * clump ) ) discard;
      diffuseColor.rgb *= 0.74 + 0.40 * g + 0.16 * clump;
      pRelief = ( clump - 0.5 ) * 0.0010;
    } else if ( uHair > 0.5 && uHair < 1.5 ) {  // coils: clumps of them, and the coils in a clump
      float c1 = pNoise( vRest * 95.0 ), c2 = mix( 0.5, pNoise( vRest * 270.0 + 5.0 * c1 ), 1.0 - smoothstep( 0.002, 0.006, px ) );
      pLock = c1; pFine = c2;
      if ( on > 0.5 && vLeg.x * 0.06 < vLeg.z * 0.040 * ( 1.0 - 0.5 * c1 - 0.5 * c2 ) * pClose ) discard;
      diffuseColor.rgb *= 0.62 + 0.42 * c1 + 0.36 * c2;
      pRelief = ( c1 - 0.5 ) * 0.0075 + ( c2 - 0.5 ) * 0.0026;
    } else {
      vec2 hR = vec2( vRest.x, vRest.z + 0.04 );
      float hr = max( length( hR ), 0.007 );
      float hA = atan( hR.x, hR.y ) * 0.15915494 + 0.5, hLv = clamp( log2( hr * 10.0 ), - 3.0, 0.99 );
      float hPx = length( fwidth( hR ) ) / hr * 0.15915494, hS = hr - vRest.y;
      float off = smoothstep( 0.004, 0.022, hr );
      if ( uHair > 1.5 && uHair < 2.5 ) {       // plaits side by side, each woven; the parting between them
        float l0 = floor( hLv + 0.5 ), n = 46.0 * exp2( l0 ), u = fract( hA * n ) - 0.5;
        float plait = 1.0 - smoothstep( 0.30, 0.50, abs( u ) );
        float weave = 0.5 + 0.5 * sin( hS * 560.0 + sign( u ) * 1.5 + 7.0 * abs( u ) );
        weave = mix( 0.5, weave, 1.0 - smoothstep( 0.0016, 0.0045, px ) );
        pLock = mix( 0.5, plait, off ); pFine = mix( 0.5, weave, off );
        diffuseColor.rgb *= 0.46 + 0.50 * pLock + 0.34 * pFine;
        pRelief = ( pLock * 0.0060 + ( pFine - 0.5 ) * 0.0016 ) * off;
        if ( on > 0.5 && vLeg.x * 0.06 < vLeg.z * 0.030 * ( 1.0 - plait ) * pClose ) discard;
      } else {
        pLock = pStrands( hA, hS * 5.0, hLv, 48.0, hPx );
        float thin = pStrands( hA, hS * 13.0, hLv, 1536.0, hPx );
        pFine = 0.6 * pStrands( hA, hS * 9.0, hLv, 384.0, hPx ) + 0.4 * thin;
        pLock = mix( 0.5, pLock, off ); pFine = mix( 0.5, pFine, off );
        if ( on > 0.5 ) {                       // every strand ends where it does, within the cut's raggedness of the hem
          float end = clamp( ( 0.15 * pLock + 0.40 * pFine + 0.45 * thin - 0.3 ) * 2.5, 0.0, 1.0 );
          if ( vLeg.x * 0.06 < vLeg.z * 0.040 * pow( 1.0 - end, mix( 1.65, 1.0, smoothstep( 0.25, 0.5, vLeg.z ) ) ) * pClose ) discard;
        }
        diffuseColor.rgb *= mix( 1.0, 0.64 + 0.28 * pLock + 0.44 * pFine, pClose );
        pRelief = ( pLock - 0.5 ) * 0.0024;
      }
      pGloss = on * vLeg.y * smoothstep( 0.05, 0.5, vLeg.x );
    }
  }`;
const PERSON_FRAG_NORMAL = `#include <normal_fragment_maps>
  {
    float pH = pRelief * pClose;
    if ( pCloth * pClose > 0.0 ) pH += pFolds( vRest, pLegs ) * pClose;
    if ( pH != 0.0 || pCloth + pHair > 0.5 ) {
      pH *= ${PERSON_M.toFixed(4)};
      vec3 pDx = dFdx( - vViewPosition ), pDy = dFdy( - vViewPosition );
      vec3 pR1 = cross( pDy, normal ), pR2 = cross( normal, pDx );
      float pDet = dot( pDx, pR1 );
      normal = normalize( abs( pDet ) * normal - sign( pDet ) * ( dFdx( pH ) * pR1 + dFdy( pH ) * pR2 ) );
    }
  }`;
const PERSON_FRAG_LIGHT = `#include <aomap_fragment>
  {
    // the shut-in places (the hair over the brow, the chin over the throat, sleeves): skin shades warm
    vec3 shade = mix( vec3( 1.0 ), mix( vec3( 0.22 * pHair ), vec3( 0.60, 0.37, 0.30 ), pSkin ), vPart.y * mix( 1.0, 0.8, pSkin ) );
    reflectedLight.indirectDiffuse *= shade;
    reflectedLight.directDiffuse *= mix( vec3( 1.0 ), shade, 0.62 );
    vec3 lit = ( reflectedLight.directDiffuse + reflectedLight.indirectDiffuse ) / max( diffuseColor.rgb, vec3( 0.02 ) );
    vec3 V = normalize( vViewPosition );
    float edge = pow( 1.0 - saturate( dot( normal, V ) ), 3.0 );
    reflectedLight.indirectDiffuse += lit * edge * ( pCloth * 0.10 * diffuseColor.rgb + pSkin * 0.05 * vec3( 1.0, 0.72, 0.60 ) * diffuseColor.rgb );
    #if NUM_DIR_LIGHTS > 0
      vec3 L = directionalLights[ 0 ].direction;
      vec3 H = normalize( L + V );
      if ( pGloss > 0.0 && uHair < 2.5 ) {      // the band of light round a head of hair, where the strands lie across it
        vec3 hT = vHairT - normal * dot( vHairT, normal );
        float l = dot( hT, hT );
        if ( l > 1e-6 ) {
          hT *= inversesqrt( l );
          float sh = ( pFine - 0.5 ) * 0.45 + ( pLock - 0.5 ) * 0.2, k = uHair > 0.5 ? 0.30 : 1.0;
          float d1 = dot( normalize( hT + normal * ( 0.05 + sh ) ), H ), d2 = dot( normalize( hT + normal * ( sh * 1.5 - 0.20 ) ), H );
          float mx = max( vColor.r, max( vColor.g, vColor.b ) );
          vec3 tint = mix( pTone / max( mx, 1e-3 ), vec3( 1.0, 0.80, 0.62 ), 0.35 ) * mix( 0.5, 1.0, smoothstep( 0.0, 0.25, mx ) );
          reflectedLight.directDiffuse += lit * k * pGloss * pClose * mix( 0.3, 1.6, smoothstep( 0.3, 0.7, pFine ) ) * ( 1.0 - vPart.y )
            * ( 0.10 * pow( max( 0.0, 1.0 - d1 * d1 ), 70.0 ) + 0.09 * tint * pow( max( 0.0, 1.0 - d2 * d2 ), 20.0 ) );
        }
      }
      // skin's soft sheen, shoes and glasses a little more
      reflectedLight.directDiffuse += lit * ( pSkin * 0.045 * pow( saturate( dot( normal, H ) ), 18.0 ) + ( pKind == 3.0 ? 0.10 : 0.0 ) * pow( saturate( dot( normal, H ) ), 30.0 ) ) * ( 1.0 - vPart.y );
    #endif
  }`;
function personMaterial(look) {
  const m = litMaterial({ vertexColors: true, map: look.far });
  if (m.gradientMap !== undefined) m.gradientMap = personRamp;
  const u = m.userData.person = { look, act: { value: new T.Vector4(0, 0, 0, look.cell) }, shut: { value: 0 } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uNear: { value: look.near }, uShut: u.shut, uHair: { value: look.hair },
      uFaceAct: u.act, uMouth: { value: look.mouth }, uLip: { value: look.lip } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', PERSON_VERT_HEAD).replace('#include <begin_vertex>', PERSON_VERT_BEGIN)
      .replace('#include <skinning_vertex>', PERSON_VERT_SKIN);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', PERSON_FRAG_HEAD).replace('#include <map_fragment>', '')
      .replace('#include <color_fragment>', PERSON_FRAG_COLOR).replace('#include <normal_fragment_maps>', PERSON_FRAG_NORMAL)
      .replace('#include <aomap_fragment>', PERSON_FRAG_LIGHT);
  };
  m.customProgramCacheKey = () => 'person';
  return m;
}

// ---------------------------------------------------------------- the joints between the bones
// Cap (over the shoulder), Elbow and Knee lie where the upper arm, the forearm and the shin do and hold the round of the
// joint: no clip moves them; just before the skin is drawn each is turned half as far as its limb, and the cap rises and
// swells a little with a raised arm (tools/characters/body.py shoulder_caps, bend_joints).
const CAP = { gain: 0.2, max: 1.3, lift: 0.032 * PERSON_M, full: 1.3 };
const capV = new T.Vector3(), capC = new T.Vector3(), capQ = new T.Quaternion();
function turnCap(cap, limb) {
  const q0 = cap.quaternion, q = limb.quaternion, s = q0.dot(q) < 0 ? -1 : 1;
  capQ.set(q0.x + s * q.x, q0.y + s * q.y, q0.z + s * q.z, q0.w + s * q.w).normalize();
  cap.position.copy(limb.position);
  const h = cap.userData.hang;
  if (h) {
    capV.set(0, 1, 0).applyQuaternion(q);
    const far = 1 - (capV.x * h[0] + capV.y * h[1] + capV.z * h[2]), k = Math.min(CAP.max, 1 + CAP.gain * far);
    cap.scale.set(k, 1, k);
    capC.set(0, 1, 0).applyQuaternion(capQ);
    const along = capC.x * h[0] + capC.y * h[1] + capC.z * h[2];
    capV.set(along * capC.x - h[0], along * capC.y - h[1], along * capC.z - h[2]);
    const len = capV.length();
    if (len > 1e-4) cap.position.addScaledVector(capV, CAP.lift * Math.min(1, (far / CAP.full) ** 2) / len);
  }
  cap.matrix.compose(cap.position, capQ, cap.scale);
  cap.matrixWorld.multiplyMatrices(cap.parent.matrixWorld, cap.matrix);
}
// one person of their own: the size, the joints, a material whose face is theirs alone. Returns what animates the face
function dressPerson(root, pack) {
  const x = pack.person;
  root.scale.set(x.tall * x.broad, x.tall, x.tall * x.broad);
  const caps = [], meshes = [];
  for (const side of ['L', 'R']) for (const [c, l] of [['Cap', 'UpperArm'], ['Elbow', 'LowerArm'], ['Knee', 'LowerLeg']]) {
    const cap = root.getObjectByName(c + side), limb = root.getObjectByName(l + side);
    if (cap && limb) { cap.matrixAutoUpdate = cap.matrixWorldAutoUpdate = false; caps.push([cap, limb]); }
  }
  root.traverse(o => { if (o.isSkinnedMesh) meshes.push(o); });
  let mat = null;
  meshes.forEach(o => {
    mat = o.material = personMaterial(x.look);
    const sk = o.skeleton, update = sk.update;
    sk.update = function () { for (const [c, l] of caps) turnCap(c, l); update.call(this); };
  });
  return { u: mat.userData.person, blinkAt: Math.random() * 4, shut: 0, open: 0, smile: 0, from: 0, until: 0, seed: Math.random() * 9 };
}

// the same person in other clothes: the cloth of the palette in colours of `variant`'s (a passer-by who comes by twice)
const DYES = ['#3f5f86', '#7d3f46', '#4f7355', '#8a7a4e', '#5c5a74', '#b08a4a', '#4d7f86', '#9a6a5a'], SOBER = ['#39435a', '#5a5f68', '#8b7c62', '#4b463f', '#55604c', '#2f3238'];
const redressed = {};
function redress(root, pack, variant) {
  const x = pack.person;
  root.traverse(o => {
    if (!o.isSkinnedMesh) return;
    const key = x.id + variant;
    if (!redressed[key]) {
      const g = new T.BufferGeometry(), src = o.geometry, hsl = {};
      Object.entries(src.attributes).forEach(([k, at]) => g.setAttribute(k, at));
      g.setIndex(src.index);
      g.boundingSphere = src.boundingSphere;
      const made = x.pal.map((p, i) => {
        new T.Color(x.palette[i][1]).getHSL(hsl);
        if (p.kind || p.denim || hsl.l > 0.82) return p.c;
        const from = hsl.s < 0.16 || hsl.l < 0.28 ? SOBER : DYES;
        return eased(new T.Color(from[hash(p.id + variant) % from.length]));
      });
      const col = new Float32Array(x.part.length * 3);
      for (let i = 0; i < x.part.length; i++) { const c = made[x.part[i]]; col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
      g.setAttribute('color', new T.BufferAttribute(col, 3));
      redressed[key] = g;
    }
    o.geometry = redressed[key];
  });
}

// ---------------------------------------------------------------- the face moves: blinking, and the mouth while they speak
// speak(a, text, secs): the lips go on the bubble's words for about as long as it takes to say them
function speak(a, text, secs) {
  if (!a || !a.face) return;
  a.face.from = elapsed;
  a.face.until = elapsed + Math.min(secs || 9, Math.max(0.7, String(text).length * 0.062));
  a.face.glad = /sorry|afraid|unfortunately/i.test(text) ? 0.1 : /[!]/.test(text) ? 0.75 : 0.4;
}
const speaking = (a) => !!(a && a.face && elapsed < a.face.until);
function faceTick(a, dt) {
  const f = a.face;
  if (!f) return;
  f.blinkAt -= dt;
  if (f.blinkAt < -0.13) f.blinkAt = 2.2 + Math.random() * 3.8;
  f.u.shut.value = f.blinkAt < 0 ? 1 : 0;
  let open = 0, smile = 0;
  if (speaking(a)) {
    const t = (elapsed - f.from) * 5.6 + f.seed, k = Math.floor(t), w = t - k, h = Math.abs(Math.sin(k * 12.9898 + f.seed * 78.233) * 43758.5453) % 1;
    open = h < 0.14 ? 0 : (0.35 + 0.65 * h) * (0.3 + 0.7 * Math.sin(Math.PI * w) ** 0.7);       // a syllable after another, now and then a stop
    smile = f.glad || 0.4;
  }
  f.open += (open - f.open) * (1 - Math.exp(-dt * 26));
  f.smile += (smile - f.smile) * (1 - Math.exp(-dt * 4));
  const act = f.u.act.value;
  act.x = f.open < 0.02 ? 0 : 0.052 * Math.min(1, f.open);
  act.y = f.smile < 0.02 ? 0 : Math.min(1, f.smile);
}

// ---------------------------------------------------------------- standing about, and the gait for a speed
// Somebody who stands does not stand like a post: the weight goes from one leg to the other, they look round, fold their
// arms; while they speak the hands go with it. a.stand is the clip of the moment, picked anew every 6 to 16 seconds.
const STANDS = ['idle', 'idle-shift', 'idle-look', 'idle', 'idle-fold'];
function standTick(a, t) {
  if (!a.mixer || a.sit || a.walk || a.cup || gesturing(a)) return;
  if (t > (a.standAt || (a.standAt = t + 3 + Math.random() * 9))) {
    a.standAt = t + 6 + Math.random() * 10;
    a.stand = STANDS[Math.floor(Math.random() * STANDS.length)];
  }
  play(a, rest(a), { fade: 0.8 });
}
const GAITS = ['walk-slow', 'walk', 'walk-fast', 'walk-brisk', 'sprint', 'run'];
// the cycle whose feet go over the ground at about this speed; the one that is on is kept while it will do
function gaitFor(a, speed) {
  const v = Math.abs(speed), off = (g) => Math.abs(Math.log(v / (a.speeds[g] || 1e-3)));
  const list = GAITS.filter(g => a.actions[g] && a.speeds[g]);
  if (!list.length) return null;
  if (a.gait && list.includes(a.gait) && off(a.gait) < 0.26) return a.gait;
  return list.reduce((b, g) => off(g) < off(b) ? g : b, list[0]);
}
function stride(a, speed) {
  const g = gaitFor(a, speed), was = a.current;
  if (!g) return false;
  const old = a.gait;
  if (was !== a.actions[g]) {
    const phase = old && was === a.actions[old] ? was.time / was.getClip().duration + (old === 'run' ? 0.5 : 0) : null;
    const act = play(a, g, { fade: 0.22 });
    if (phase != null) act.time = ((phase + (g === 'run' ? 0.5 : 0)) % 1 + 1) % 1 * act.getClip().duration;      // the same foot goes on
  }
  a.gait = g;
  a.current.timeScale = clamp(speed / a.speeds[g], -2.2, 2.2);
  return true;
}
