// The signal path on the home page: microphone, console, rack, mast and the map, flown through by the scroll.
// Built to src/station.js with: npm install, then npm run scene
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import './aq.js';
import TILES from './ph-tiles.js';
import MARK from './mark.js';

const root = document.querySelector('.air');
const stage = root.querySelector('.air-stage');
const host = root.querySelector('.air-canvas');
const closing = document.querySelector('.close-mark');
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ss = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;

/* ------------------------------------------------------------ renderer */
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
const canvas = renderer.domElement;
canvas.setAttribute('aria-hidden', 'true');
host.appendChild(canvas);

let W = 1, H = 1, scale = 1, inClose = false, composer = null, bloom = null;
const aq = window.AdaptiveQuality.create({
  key: 'btsi', fps: 60, minScale: 0.55, minDetail: 0.5,
  onScale: s => { scale = s; resize(); },
  onDetail: d => { if (bloom) bloom.enabled = d > 0.7; },
});
aq.loading();
const HIGH = aq.level === 'high', LOW = aq.level === 'low';
const DPR = () => Math.min(devicePixelRatio, HIGH ? 1.75 : LOW ? 1.1 : 1.5) * scale;

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x050c20, 0.05);
const cam = new THREE.PerspectiveCamera(32, 1, 0.05, 900);

if (HIGH) {
  const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
  composer = new EffectComposer(renderer, rt);
  composer.addPass(new RenderPass(scene, cam));
  bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.26, 0.5, 1.0);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
}

/* ------------------------------------------------------- light and sky */
function envScene() {
  const s = new THREE.Scene(); s.background = new THREE.Color(0x02040b);
  const panel = (w, h, c, i, p) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide }));
    m.position.copy(p); m.lookAt(0, 0, 0); s.add(m);
  };
  panel(7, 2.2, 0xcfdcff, 9, V(-3, 5, 3)); panel(1.2, 6, 0x9fb7ff, 9, V(6, 1.5, 2)); panel(1, 5, 0xffd9b0, 5, V(-6, 1, 1));
  panel(8, 1, 0x4c6fd0, 5, V(0, 1, -7)); panel(10, 10, 0x0a1538, 0.8, V(0, -6, 0));
  return s;
}
const pm = new THREE.PMREMGenerator(renderer);
scene.environment = pm.fromScene(envScene(), 0.03).texture;
scene.environmentIntensity = 0.42;

const key = new THREE.SpotLight(0xeef2ff, 11, 9, 0.62, 0.7, 1.6); key.position.set(-1.5, 2.6, 2.1); key.target.position.set(0.5, 0.2, -0.1);
if (!LOW) { key.castShadow = true; key.shadow.mapSize.set(HIGH ? 2048 : 1024, HIGH ? 2048 : 1024); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.004; key.shadow.radius = 5; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; }
const rim = new THREE.PointLight(0x8ea6dc, 3.5, 6, 1.8); rim.position.set(1.4, 1.2, -0.9);
const lampL = new THREE.PointLight(0xff2a18, 3.2, 3.4, 1.8); lampL.position.set(0.6, 0.92, -0.9);
const rackL = new THREE.PointLight(0xbfd0ff, 20, 9, 1.7); rackL.position.set(6.2, 2.2, 2.6);
const rackR = new THREE.PointLight(0x3d63d8, 14, 8, 1.7); rackR.position.set(9, 0.4, 2.2);
const moon = new THREE.DirectionalLight(0xa9c0ff, 1.5); moon.position.set(-14, 26, 20); moon.target.position.set(20, 8, 0);
scene.add(key, key.target, rim, lampL, rackL, rackR, moon, moon.target);

const sky = new THREE.Mesh(new THREE.SphereGeometry(700, 32, 20), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { up: { value: 0 } },
  vertexShader: 'varying vec3 d; void main(){ d=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec3 d; uniform float up;
    float h(vec3 p){ return fract(sin(dot(p,vec3(12.9,78.2,37.7)))*43758.5); }
    void main(){ float y=d.y; vec3 c=mix(vec3(.004,.009,.03),vec3(.022,.05,.15),exp(-max(y,0.)*5.)*up);
      c=mix(c,vec3(.003,.006,.02),smoothstep(0.,-.12,y));
      vec3 g=floor(d*170.); vec3 f=fract(d*170.)-.5; float s=step(.9972,h(g))*smoothstep(.32,.0,length(f))*smoothstep(.05,.3,y)*up;
      gl_FragColor=vec4(c+s*vec3(.5,.58,.75),1.); 
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}));
sky.frustumCulled = false; scene.add(sky);

/* ------------------------------------------------------------- screens */
function board(w, h) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return { c, x, t, w, h };
}
const F = (px, wt = 600) => `${wt} ${px}px Archivo, Arial, sans-serif`;
const B = { onair: board(760, 266), play: board(960, 540), wave: board(700, 400), meter: board(1536, 204), clock: board(224, 240), rack: board(720, 380) };
function drawLamp(on) {
  const { x, w, h, t } = B.onair; x.fillStyle = on ? '#b80d08' : '#1a0504'; x.fillRect(0, 0, w, h);
  if (on) { const g = x.createRadialGradient(w / 2, h / 2, 20, w / 2, h / 2, w * 0.6); g.addColorStop(0, '#ff3a26'); g.addColorStop(1, '#a40a06'); x.fillStyle = g; x.fillRect(0, 0, w, h); }
  x.fillStyle = on ? '#fff3ec' : '#3b1210'; x.font = '700 158px Archivo, Arial, sans-serif'; x.fontStretch && (x.fontStretch = 'expanded'); x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('ON AIR', w / 2, h / 2 + 10); t.needsUpdate = true;
}
function drawPlay(time) {
  const { x, w, h, t } = B.play; x.fillStyle = '#0a1330'; x.fillRect(0, 0, w, h);
  x.fillStyle = '#13214d'; x.fillRect(0, 0, w, 60); x.fillStyle = '#dfe7fb'; x.font = F(28); x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText('Playlist', 24, 32);
  const rows = ['Station ID', 'Morning news', 'Weather', 'Commercial break', 'Music sweep', 'Traffic report', 'Station ID', 'Music sweep', 'Program'];
  const k = Math.floor(time / 7) % 3, f = (time % 7) / 7;
  rows.forEach((r, i) => {
    const y = 84 + i * 50, on = i === k + 1;
    x.fillStyle = on ? '#2b57b8' : i % 2 ? '#0e1a3f' : '#0c1636'; x.fillRect(16, y, w - 32, 44);
    if (on) { x.fillStyle = '#5b8cff'; x.fillRect(16, y + 38, (w - 32) * f, 6); }
    x.fillStyle = on ? '#fff' : '#93a5cf'; x.font = F(24, on ? 600 : 500); x.fillText(r, 36, y + 22); x.textAlign = 'right'; x.fillText(['00:15', '05:00', '01:30', '02:00', '12:40', '01:15', '00:15', '14:05', '30:00'][i], w - 40, y + 22); x.textAlign = 'left';
  }); t.needsUpdate = true;
}
const lev = Array.from({ length: 26 }, (_, i) => ({ v: 0.4, p: 0.5, s: i * 1.7 }));
function speech(t, s) { return clamp(0.5 + 0.3 * Math.sin(t * 5.1 + s) * Math.sin(t * 2.3 + s * 2) + 0.24 * Math.sin(t * 11 + s * 3) * Math.sin(t * 0.9 + s), 0.03, 1); }
function drawMeter(time) {
  const { x, w, h, t } = B.meter; x.fillStyle = '#04070f'; x.fillRect(0, 0, w, h); const bw = w / 26;
  lev.forEach((l, i) => {
    const v = i < 20 ? speech(time, l.s) * (i % 7 === 5 ? 0.12 : 1) : speech(time, 3 + (i % 2)) ; l.v = Math.max(v, l.v - 0.05); l.p = Math.max(l.v, l.p - 0.006);
    for (let s = 0; s < 18; s++) { const on = s / 18 < l.v, y = h - 16 - s * 10; x.fillStyle = s > 15 ? (on ? '#ff3b2a' : '#2a0a0a') : s > 12 ? (on ? '#ffb52e' : '#261a08') : (on ? '#3ee07a' : '#0a2314'); x.fillRect(i * bw + 9, y, bw - 18, 7); }
    x.fillStyle = '#dfe7fb'; x.fillRect(i * bw + 9, h - 16 - l.p * 178, bw - 18, 2);
  }); t.needsUpdate = true;
}
function drawWave(time) {
  const { x, w, h, t } = B.wave; x.fillStyle = '#081030'; x.fillRect(0, 0, w, h); x.fillStyle = '#7fa3ff';
  for (let i = 0; i < 116; i++) { const a = speech(time * 0.6 - (116 - i) * 0.05, 1.3) * h * 0.4; x.fillRect(i * 6 + 3, h / 2 - a, 3.4, a * 2); }
  x.fillStyle = '#e6edff'; x.fillRect(w - 6, 20, 2, h - 40); t.needsUpdate = true;
}
function drawClock() {
  const { x, w, h, t } = B.clock, d = new Date(); x.fillStyle = '#050a18'; x.fillRect(0, 0, w, h); x.fillStyle = '#e8eefc'; x.font = F(46); x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText(String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'), w / 2, h / 2);
  const s = d.getSeconds(); for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2 - Math.PI / 2; x.fillStyle = i <= s ? '#ff4a35' : '#31140f'; x.beginPath(); x.arc(w / 2 + Math.cos(a) * 96, h / 2 + Math.sin(a) * 96, 3.6, 0, 7); x.fill(); } t.needsUpdate = true;
}
function drawRack(time) {
  const { x, w, h, t } = B.rack; x.fillStyle = '#060d24'; x.fillRect(0, 0, w, h); x.strokeStyle = '#1a2a5c'; x.lineWidth = 1.5;
  for (let i = 1; i < 6; i++) { x.beginPath(); x.moveTo(20, i * h / 6); x.lineTo(w - 20, i * h / 6); x.stroke(); }
  x.beginPath(); for (let i = 0; i <= 170; i++) { const u = (i / 170 - 0.5) * 2, m = Math.exp(-u * u * 9) * (0.8 + 0.12 * Math.sin(i * 0.9 + time * 7)) + 0.07 + 0.03 * Math.sin(i * 2.3 + time * 9); x.lineTo(20 + i * (w - 40) / 170, h - 24 - m * (h - 90)); }
  x.strokeStyle = '#8fb0ff'; x.lineWidth = 4; x.stroke(); x.fillStyle = '#e8eefc'; x.font = F(30); x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText('FM carrier', 24, 34); t.needsUpdate = true;
}
function grille() {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#17181c'; x.fillRect(0, 0, 64, 64);
  x.lineWidth = 9; x.strokeStyle = '#8b8f99'; for (const o of [-64, 0, 64]) { x.beginPath(); x.moveTo(o - 8, -8); x.lineTo(o + 72, 72); x.stroke(); x.beginPath(); x.moveTo(o + 72, -8); x.lineTo(o - 8, 72); x.stroke(); }
  x.lineWidth = 3; x.strokeStyle = '#eef1f7'; for (const o of [-64, 0, 64]) { x.beginPath(); x.moveTo(o - 8, -9.5); x.lineTo(o + 72, 70.5); x.stroke(); x.beginPath(); x.moveTo(o + 72, -9.5); x.lineTo(o - 8, 70.5); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; return t;
}

/* --------------------------------------------------- glow, cable, waves */
const glowT = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.18, 'rgba(255,255,255,.42)'); g.addColorStop(0.5, 'rgba(255,255,255,.08)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
function glow(color, size, p, o = 0.6) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, color, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: o, fog: false })); s.scale.setScalar(size); s.position.copy(p); scene.add(s); return s; }
const lampGlow = glow(0xff2a16, 1.5, V(0.6, 0.94, -1.1), 0.2);
const beacons = [V(20, 26.55, 0), V(20, 7.4, 0.75), V(20, 15.4, 0.55)].map(p => glow(0xff2415, 2.4, p, 0.5));

const path = new THREE.CatmullRomCurve3([V(1.45, 0.03, -0.32), V(1.9, 0.02, -0.5), V(3.4, -0.1, 0.1), V(4.4, -0.7, 0.9), V(5.6, -0.735, 1.15), V(7, -0.735, 0.95), V(8.6, -0.735, 1.1), V(12, -0.735, 2.1), V(16, -0.735, 1.6), V(18.6, -0.73, 0.75), V(19.0, -0.6, 0.62), V(19.35, 4, 0.42), V(19.6, 10, 0.3), V(19.75, 18, 0.18), V(19.9, 23.4, 0.08)], false, 'centripetal');
const pulse = { value: 0 };
const cable = new THREE.Mesh(new THREE.TubeGeometry(path, 420, 0.021, 8), new THREE.ShaderMaterial({
  uniforms: { t: pulse }, vertexShader: 'varying vec2 u; varying vec3 n; void main(){ u=uv; n=normalize(normalMatrix*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec2 u; varying vec3 n; uniform float t;
    void main(){ float x=fract(u.x*9.-t); float g=pow(x,14.)+.35*pow(fract(u.x*9.-t+.5),30.); float l=.35+.65*max(n.z,0.);
      gl_FragColor=vec4(vec3(.03,.05,.13)*l+vec3(.75,1.05,2.6)*g,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
})); scene.add(cable);

const waves = new THREE.Group(); waves.position.set(20, 21.5, 0); scene.add(waves);
for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.RingGeometry(0.985, 1, 128), new THREE.MeshBasicMaterial({ color: 0x9fb8ff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); m.rotation.x = -Math.PI / 2; m.userData.i = i / 5; waves.add(m); }

/* ----------------------------------------------- the map, tile by tile */
const U = 1.9, N = TILES.length / 2;
const mapU = { front: { value: -8 }, t: { value: 0 }, show: { value: 0 } };
const tileG = new THREE.CylinderGeometry(U * 0.95, U * 0.95, 1, 6, 1); tileG.rotateY(Math.PI / 6); tileG.translate(0, -0.5, 0);
const dist = new Float32Array(N), rnd = new Float32Array(N);
const tiles = new THREE.InstancedMesh(tileG, new THREE.ShaderMaterial({
  uniforms: mapU,
  vertexShader: `attribute float aD; attribute float aR; varying float l; varying vec3 n; varying vec2 q; varying float r; varying float top; uniform float front,t;
    void main(){ l=1.-smoothstep(front-5.,front+.5,aD); float ring=smoothstep(3.2,0.,abs(aD-front)); float w=.5+.5*sin(aD*.34-t*1.5); r=aR; n=normal; q=position.xz/${(U * 0.95).toFixed(3)}; top=step(.5,normal.y);
      vec3 p=position; p.y*=.7; p.y+=-.78+l*(.35+aR*.5+w*.5)+ring*2.2; l=l*(.62+.38*w)+ring*.9; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(p,1.); }`,
  fragmentShader: `varying float l; varying vec3 n; varying vec2 q; varying float r; varying float top; uniform float show;
    void main(){ vec2 a=abs(q); float h=max(a.x*.866+a.y*.5,a.y); float e=smoothstep(.74,.85,h);
      vec3 off=vec3(.012,.026,.075)*(.75+r*.5); vec3 on=mix(vec3(.07,.17,.55),vec3(.5,.66,1.05),r*r);
      vec3 c=mix(off,on,clamp(l,0.,1.25)); c+=top*e*mix(vec3(.02,.045,.13),vec3(.35,.5,.95),l)*.7; c*=mix(.32+.25*max(n.x,0.)+.2*max(n.z,0.),1.,top);
      gl_FragColor=vec4(c*show,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
}), N);
{
  const m = new THREE.Matrix4();
  for (let i = 0; i < N; i++) { const x = TILES[i * 2], y = TILES[i * 2 + 1]; dist[i] = Math.hypot(x, y); rnd[i] = (Math.sin(i * 91.7) * 43758.5) % 1; if (rnd[i] < 0) rnd[i] += 1; m.makeTranslation(20 + x * U, 0, -y * U); tiles.setMatrixAt(i, m); }
  tileG.setAttribute('aD', new THREE.InstancedBufferAttribute(dist, 1)); tileG.setAttribute('aR', new THREE.InstancedBufferAttribute(rnd, 1));
  tiles.frustumCulled = false; scene.add(tiles);
}

/* ------------------------------------------------------------- the 8 */
const mark = { scene: new THREE.Scene(), cam: new THREE.PerspectiveCamera(28, 1, 0.1, 50), g: new THREE.Group() };
{
  const M = { navy: new THREE.MeshPhysicalMaterial({ color: 0x101a33, roughness: 0.32, metalness: 0.35, clearcoat: 0.7, clearcoatRoughness: 0.2 }), silver: new THREE.MeshPhysicalMaterial({ color: 0xb4bac4, roughness: 0.27, metalness: 0.85, clearcoat: 0.3 }) };
  for (const [col, z, pts] of MARK) {
    const s = new THREE.Shape(), X = x => (x - 607) / 300, Y = y => (500 - y) / 300;
    pts.forEach((p, i) => i ? (p.length === 4 ? s.quadraticCurveTo(X(p[0]), Y(p[1]), X(p[2]), Y(p[3])) : s.lineTo(X(p[0]), Y(p[1]))) : s.moveTo(X(p[0]), Y(p[1])));
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.42 + z * 0.16, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.022, bevelOffset: -0.022, bevelSegments: 4, curveSegments: 28 }); g.translate(0, 0, -0.21 - z * 0.08);
    mark.g.add(new THREE.Mesh(g, M[col]));
  }
  mark.scene.add(mark.g); mark.scene.environment = scene.environment; mark.scene.environmentIntensity = 1.5;
  const k = new THREE.DirectionalLight(0xffffff, 2.6); k.position.set(-3, 4, 6); mark.scene.add(k, new THREE.AmbientLight(0xc9d5ff, 1.1)); mark.cam.position.set(0, 0, 9.6);
}

/* -------------------------------------------------------------- camera */
// u: screens scrolled. Each stop has a way in and a slow drift while its products appear.
const K = [
  { u: 0, p: V(0.2, 0.05, 1.12), t: V(0.2, 0.484, 0), f: 0 },
  { u: 0.9, p: V(0.02, 0.3, 0.95), t: V(0.12, 0.52, 0), f: 0.7 },
  { u: 1.95, p: V(-0.46, 0.44, 0.7), t: V(0.06, 0.47, 0), f: 1 },
  { u: 2.35, p: V(0.62, 0.62, 0.95), t: V(1.25, 0.1, 0.1), f: 1 },
  { u: 3.35, p: V(1.75, 0.5, 0.86), t: V(1.3, 0.09, 0.02), f: 1 },
  { u: 3.6, p: V(3.6, 0.35, 2.2), t: V(5.6, -0.1, 0.4), f: 1 },
  { u: 3.95, p: V(6.0, 0.28, 2.7), t: V(7.05, 0.25, 0), f: 1 },
  { u: 4.95, p: V(7.55, 0.5, 1.75), t: V(6.95, 0.35, 0), f: 1 },
  { u: 5.3, p: V(13.2, 0.2, 9.5), t: V(19.4, 6, 0), f: 1 },
  { u: 5.6, p: V(15.2, 3, 13), t: V(20, 11.6, 0), f: 1 },
  { u: 6.55, p: V(27.5, 24, 12.5), t: V(20, 19.6, 0), f: 1 },
  { u: 7.15, p: V(20, 150, 230), t: V(30, 0, 40), f: 1 },
  { u: 8.6, p: V(44, 205, 240), t: V(34, 0, 44), f: 1 },
];
const pC = new THREE.Vector3(), tC = new THREE.Vector3();
function tangent(i, f) { const a = K[Math.max(0, i - 1)], b = K[Math.min(K.length - 1, i + 1)]; return V(0, 0, 0).subVectors(b[f], a[f]).divideScalar(Math.max(b.u - a.u, 0.01)); }
const TAN = K.map((k, i) => { // short drifts next to long jumps: keep each tangent no larger than its slower side
  const lim = f => { const t = tangent(i, f); if (!i || i === K.length - 1) return t.multiplyScalar(0.0); const s1 = K[i][f].distanceTo(K[i - 1][f]) / (K[i].u - K[i - 1].u), s2 = K[i][f].distanceTo(K[i + 1][f]) / (K[i + 1].u - K[i].u); return t.setLength(Math.min(t.length(), 1.6 * Math.min(s1, s2))); };
  return { p: lim('p'), t: lim('t') };
});
function herm(o, i, f, s, d) { const s2 = s * s, s3 = s2 * s; o.copy(K[i][f]).multiplyScalar(2 * s3 - 3 * s2 + 1).addScaledVector(TAN[i][f], (s3 - 2 * s2 + s) * d).addScaledVector(K[i + 1][f], -2 * s3 + 3 * s2).addScaledVector(TAN[i + 1][f], (s3 - s2) * d); }
let shift = 0;
function pose(u) {
  let i = 0; while (i < K.length - 2 && u > K[i + 1].u) i++;
  const d = K[i + 1].u - K[i].u, s = clamp((u - K[i].u) / d); herm(pC, i, 'p', s, d); herm(tC, i, 't', s, d); shift = lerp(K[i].f, K[i + 1].f, s * s * (3 - 2 * s));
}

/* -------------------------------------------------------------- layout */
function resize() {
  const el = inClose ? closing : host; W = el.clientWidth || 1; H = el.clientHeight || 1; const d = DPR();
  renderer.setPixelRatio(d); renderer.setSize(W, H, false);
  if (composer && !inClose) { composer.setPixelRatio(d); composer.setSize(W, H); }
  mark.cam.aspect = W / H; mark.cam.position.z = W / H < 0.9 ? 9.6 / (W / H) * 0.86 : 9.6; mark.cam.updateProjectionMatrix();
}
addEventListener('resize', () => { resize(); dirty = true; });

/* --------------------------------------------------------------- scroll */
const chapters = [...root.querySelectorAll('.chap')].map(el => ({ el, a: +el.dataset.from, b: +el.dataset.to, items: [...el.querySelectorAll('.hl')], on: null, n: -1 }));
const steps = [...root.querySelectorAll('.path a')], pin = root.querySelector('.map-pin');
let u = 0, uT = 0, dirty = true, near = true, nearClose = false, ready = false, mx = 0, my = 0, mxT = 0, myT = 0, cy = 0;
function read() { const r = root.getBoundingClientRect(); uT = clamp(-r.top / Math.max(1, r.height - innerHeight), 0, 1) * 8.6; if (closing) { const c = closing.getBoundingClientRect(); cy = (c.top + c.height / 2) / innerHeight - 0.5; } }
addEventListener('scroll', () => { read(); dirty = true; }, { passive: true });
addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { mxT = e.clientX / innerWidth - 0.5; myT = e.clientY / innerHeight - 0.5; } }, { passive: true });
function dom(v) {
  stage.style.setProperty('--open', ss(0.03, 0.82, v).toFixed(4));
  stage.classList.toggle('is-open', v > 0.55);
  chapters.forEach((c, i) => {
    const on = v >= c.a && v <= c.b; if (on !== c.on) { c.on = on; c.el.classList.toggle('on', on); c.el.inert = !on; steps[i] && (on ? steps[i].setAttribute('aria-current', 'step') : steps[i].removeAttribute('aria-current')); }
    const n = on ? Math.floor(clamp((v - c.a) / (c.b - c.a) * 1.45, 0, 0.999) * c.items.length) : -1; if (n !== c.n) { c.n = n; c.items.forEach((h, k) => h.classList.toggle('on', k <= n)); }
  });
}
new IntersectionObserver(e => { near = e[0].isIntersecting; swap(); }, { rootMargin: '5% 0px' }).observe(root);
if (closing) new IntersectionObserver(e => { nearClose = e[0].isIntersecting; swap(); }, { rootMargin: '30% 0px' }).observe(closing);
function swap() { const want = nearClose && !near; if (want !== inClose) { inClose = want; (want ? closing : host).appendChild(canvas); resize(); } dirty = true; }

/* ---------------------------------------------------------------- loop */
const G = {}; const faders = []; let lampOn = null, tick = 0, last = 0, booted = 0;
function setLamp(on) { if (on === lampOn) return; lampOn = on; drawLamp(on); lampGlow.material.opacity = on ? 0.2 : 0; }
const pv = new THREE.Vector3();
function frame(now) {
  requestAnimationFrame(frame);
  if (document.hidden || !ready || !(near || inClose)) { last = 0; return; }
  const dt = Math.min(0.05, last ? (now - last) / 1000 : 0.016); last = now; const time = now / 1000; tick++;
  aq.frame(now); mx += (mxT - mx) * Math.min(1, dt * 4); my += (myT - my) * Math.min(1, dt * 4);
  if (inClose) {
    mark.g.rotation.set(0.1 + my * 0.25 + cy * 0.25, -0.5 + mx * 0.9 - cy * 1.7 + Math.sin(time * 0.5) * 0.1, 0); renderer.setClearColor(0, 0); renderer.render(mark.scene, mark.cam); return;
  }
  u += (uT - u) * (Math.abs(uT - u) > 2.5 ? 1 : 1 - Math.exp(-dt * 9)); if (Math.abs(uT - u) < 0.0004) u = uT;
  dom(u); pose(u); const v = u;
  const portrait = W / H < 0.85, sway = v < 6.7 ? Math.min(1, pC.distanceTo(tC) * 0.16) : 6; cam.position.copy(pC); cam.position.x += mx * sway * 0.35; cam.position.y -= my * sway * 0.2;
  // a narrow screen sees less to the sides, so it steps back
  if (portrait) { const k = lerp(1.95, v > 6.6 ? 1.62 : 1.32, ss(1, 1.7, v)); cam.position.sub(tC).multiplyScalar(k).add(tC); }
  cam.fov = portrait ? 40 : 32; cam.aspect = W / H; cam.near = v > 6.4 ? 1 : 0.05; cam.lookAt(tC);
  cam.setViewOffset(W, H, portrait ? W * 0.13 * (1 - ss(1.1, 1.8, v)) : -W * 0.15 * shift, portrait ? H * (0.17 * shift + 0.09 * (1 - ss(0, 0.8, v))) : 0, W, H);
  // what each stop needs switched on
  const inStudio = v < 3.85, inRack = v > 3.3 && v < 5.45, out = ss(4.9, 5.5, v), map = v > 5;
  G.studio && (G.studio.visible = inStudio); G.mic && (G.mic.visible = inStudio); G.console && (G.console.visible = inStudio); G.rack && (G.rack.visible = inRack); G.room && (G.room.visible = v < (portrait ? 5.1 : 5.45)); G.tower && (G.tower.visible = v > 4.8);
  // intensity and not visible: changing the number of lights makes three.js rebuild every shader
  key.intensity = inStudio ? 11 : 0; rim.intensity = inStudio ? 3.5 : 0; lampL.intensity = inStudio && lampOn ? 0.4 : 0; lampGlow.visible = inStudio; rackL.intensity = inRack ? 7 : 0; rackR.intensity = inRack ? 6 : 0; moon.intensity = v > 4.8 ? 1.5 : 0;
  tiles.visible = v > (portrait ? 5.7 : 5); // on a phone the first tiles stand in front of the tower
   sky.material.uniforms.up.value = out; sky.position.copy(cam.position); scene.fog.density = lerp(lerp(0.05, 0.014, out), 0.0004, ss(6.2, 7, v));
  beacons.forEach((b, i) => { b.visible = map; b.material.opacity = 0.16 + 0.42 * Math.pow(0.5 + 0.5 * Math.sin(time * 2.1 + i * 0.2), 2); b.scale.setScalar(v > 6.6 && i === 0 ? 12 : 1.7); });
  pulse.value = time * 0.55 + v * 0.35; cable.visible = v < 6.9;
  waves.visible = v > 5.2; const far = ss(6.5, 7.1, v); waves.children.forEach(m => { const k = (time * 0.16 + m.userData.i) % 1; m.scale.setScalar(1 + k * lerp(15, 190, far)); m.material.opacity = (1 - k) * (1 - k) * lerp(0.42, 0.2, far) * ss(5.3, 5.8, v); });
  waves.position.y = lerp(21.5, 2, far);
  mapU.show.value = ss(5, 5.6, v); mapU.t.value = time; mapU.front.value = lerp(-8, 104, ss(6.75, 8.2, v));
  if (inStudio) {
    faders.forEach((f, i) => { const s = i % 4 === 1 ? 0 : 0.5 + 0.5 * Math.sin(time * 0.45 + i * 1.9 + v * 2.2); f.o.position.copy(f.p).addScaledVector(f.d, (s - 0.5) * 0.12); });
    if (tick % 3 === 0) { drawMeter(time); } if (tick % 5 === 1) drawWave(time); if (tick % 12 === 2) drawPlay(time); if (tick % 30 === 3) drawClock();
    booted += dt; setLamp(booted > 0.62 || (booted > 0.25 && booted < 0.36));
  } else if (inRack && tick % 4 === 0) drawRack(time);
  if (pin) { const on = v > 6.95; pin.classList.toggle('on', on); if (on) { pv.set(20, 24, 0).project(cam); pin.style.transform = `translate(${((pv.x + 1) / 2 * W).toFixed(1)}px,${((1 - pv.y) / 2 * H).toFixed(1)}px)`; } }
  if (composer && bloom.enabled) { bloom.strength = v > 6.6 ? 0.2 : 0.26; composer.render(dt); } else { renderer.setClearColor(0x050c20, 1); renderer.render(scene, cam); }
  dirty = false;
}

/* ---------------------------------------------------------------- load */
const say = m => root.classList.add(m);
new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(root.dataset.model, async g => {
  try { await document.fonts.load('700 100px Archivo'); } catch (e) { /* the lamp falls back to Arial */ }
  const tex = { screen_onair: B.onair, screen_playout: B.play, screen_wave: B.wave, screen_meter: B.meter, screen_clock: B.clock, screen_rack: B.rack }, gt = grille(), seen = new Set();
  for (const n of ['studio', 'mic', 'console', 'rack', 'tower', 'room']) { G[n] = new THREE.Group(); scene.add(G[n]); }
  g.scene.updateMatrixWorld(true); const all = []; g.scene.traverse(o => { if (o.isMesh) all.push(o); });
  for (const o of all) {
    const m = o.material, mn = m.name; let name = o.name, q = o; while (q && !/^(studio|mic|console|rack|tower|room|fader|screen)/.test(q.name)) q = q.parent; if (q) name = q.name;
    if (!seen.has(m)) {
      seen.add(m); m.envMapIntensity = 1;
      if (tex[mn]) { m.emissiveMap = tex[mn].t; m.emissive.set(0xffffff); m.emissiveIntensity = mn === 'screen_onair' ? 1.15 : 1.25; m.color.set(0x05070d); m.roughness = 0.25; }
      if (mn === 'grille') { m.map = gt; m.color.set(0xb9bec8); m.roughness = 0.34; m.bumpMap = gt; m.bumpScale = 1.2; }
      if (/^led_/.test(mn)) m.emissiveIntensity = mn === 'led_red' ? 2.6 : mn === 'led_white' ? 1.3 : 1.9;
      if (mn === 'popscreen') { m.transparent = true; m.opacity = 0.5; m.side = THREE.DoubleSide; m.depthWrite = false; }
    }
    const grp = /^fader/.test(name) ? 'console' : /^screen_rack/.test(name) ? 'rack' : /^screen_(meter|clock)/.test(name) ? 'console' : /^screen/.test(name) ? 'studio' : name.split('__')[0];
    if (/^fader_/.test(name)) { const top = q; if (!top.userData.f) { top.userData.f = 1; G.console.attach(top); faders.push({ o: top, p: top.position.clone(), d: V(0, 0, 1).applyQuaternion(top.quaternion) }); } }
    else if (!/^fadermark/.test(name)) G[grp].attach(o);
    if (!LOW && !/^(rack|tower|room)/.test(grp)) { o.castShadow = mn !== 'popscreen' && mn !== 'wall'; o.receiveShadow = true; }
  }
  drawLamp(false); drawMeter(0); drawWave(0); drawPlay(0); drawClock(); drawRack(0);
  resize(); aq.apply(); read(); u = uT; ready = true;
  // one hidden pass with everything on, so no stop stutters the first time it is reached
  for (const n in G) G[n].visible = true; tiles.visible = true; pose(0); cam.position.copy(pC); cam.lookAt(tC); renderer.shadowMap.needsUpdate = true;
  try { await renderer.compileAsync(scene, cam); } catch (e) { /* compiled on first use instead */ }
  aq.watch(canvas); requestAnimationFrame(t => { frame(t); say('is-ready'); aq.loaded(); });
}, undefined, () => { document.documentElement.classList.remove('live'); aq.loaded(); });
canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); document.documentElement.classList.remove('live'); });
window.fx = { state: () => ({ u, uT, ready, inClose, calls: renderer.info.render.calls, tris: renderer.info.render.triangles, ...aq.state() }), go: x => { u = uT = x; } };
