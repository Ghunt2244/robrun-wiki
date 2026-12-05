/* ROB RUN Field Manual — 2.5D isometric survey view (pure CSS 3D, no WebGL) */
const base = window.__BASE || '/robrun-wiki';
const RX = 56, RZ = -24; // stage tilt; pins billboard with the inverse
const CATCOLORS = { heist: '#F59E0B', vendor: '#3B82F6', loot: '#A855F7', territory: '#22C55E', user: '#EC4899' };

let data = null, active = false, curMap = null;
let scale = 1, panX = 0, panY = 0;

const view = document.getElementById('iso-view');
const cam = document.getElementById('iso-cam');
const stage = document.getElementById('iso-stage');

function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.round(((n >> 16) & 255) * f), g = Math.round(((n >> 8) & 255) * f), b = Math.round((n & 255) * f);
  return `rgb(${r},${g},${b})`;
}
function el(tag, cls, css) {
  const d = document.createElement(tag);
  if (cls) d.className = cls;
  if (css) d.style.cssText = css;
  return d;
}

function box(b) {
  const g = el('div', 'iso-b', `left:${b.x}px;top:${b.y}px;width:${b.w}px;height:${b.h}px;`);
  g.appendChild(el('div', 'iso-face', `left:0;top:0;width:${b.w}px;height:${b.h}px;background:${b.fill};border:2px solid ${b.stroke};transform:translateZ(${b.t}px);`));
  g.appendChild(el('div', 'iso-face', `left:0;top:${b.h}px;width:${b.w}px;height:${b.t}px;background:${shade(b.fill, .55)};border:1px solid ${shade(b.stroke, .7)};transform-origin:50% 0;transform:rotateX(90deg);`));
  g.appendChild(el('div', 'iso-face', `left:0;top:0;width:${b.w}px;height:${b.t}px;background:${shade(b.fill, .35)};transform-origin:50% 0;transform:rotateX(90deg);`));
  g.appendChild(el('div', 'iso-face', `left:${b.w}px;top:0;width:${b.t}px;height:${b.h}px;background:${shade(b.fill, .45)};border:1px solid ${shade(b.stroke, .7)};transform-origin:0 50%;transform:rotateY(-90deg);`));
  g.appendChild(el('div', 'iso-face', `left:0;top:0;width:${b.t}px;height:${b.h}px;background:${shade(b.fill, .3)};transform-origin:0 50%;transform:rotateY(-90deg);`));
  if (b.name) {
    const l = el('div', 'iso-blabel', `left:${b.w / 2}px;top:${b.h / 2}px;color:${b.kind === 'landmark' ? b.stroke : '#8A9AB8'};transform:translate(-50%,-50%) translateZ(${b.t + 26}px) rotateZ(${-RZ}deg) rotateX(${-RX}deg);`);
    l.textContent = b.name;
    g.appendChild(l);
  }
  return g;
}

function renderPins() {
  stage.querySelectorAll('.iso-pin').forEach(n => n.remove());
  const last = window.__lastMarkers || { markers: [], userPins: [] };
  const pins = [...(last.markers || [])];
  for (const p of (last.userPins || [])) {
    pins.push({ category: 'user', coords: p.coords, title: p.note || 'My pin', confidence: 'approx', notes: 'Your custom pin (2D view: right-click to remove).' });
  }
  for (const m of pins) {
    const c = CATCOLORS[m.category] || '#9CA3AF';
    const [x, y] = m.coords;
    const a = el('div', 'iso-pin', `left:${x}px;top:${y}px;`);
    const ring = el('div', 'iso-ring', `border-color:${c};`);
    const stem = el('div', 'iso-stem', `background:${c};`);
    const dot = el('div', 'iso-dot', `border-color:${c};background:${c}44;transform:translateZ(36px) rotateZ(${-RZ}deg) rotateX(${-RX}deg);`);
    const tip = el('div', 'iso-tip');
    tip.textContent = m.title;
    dot.appendChild(tip);
    a.append(ring, stem, dot);
    a.addEventListener('click', (e) => {
      e.stopPropagation();
      if (window.__openInspector) window.__openInspector(m);
    });
    stage.appendChild(a);
  }
}

function apply() {
  cam.style.transform = `translate3d(${panX}px,${panY}px,0) scale(${scale})`;
}

async function show(mapId) {
  active = true;
  curMap = mapId;
  if (!data) data = await fetch(`${base}/data/buildings.json`).then(r => r.json());
  const B = data[mapId];
  if (!B) return;
  stage.querySelectorAll('.iso-b,.iso-pin').forEach(n => n.remove());
  stage.style.width = B.w + 'px';
  stage.style.height = B.h + 'px';
  stage.style.marginLeft = (-B.w / 2) + 'px';
  stage.style.marginTop = (-B.h / 2) + 'px';
  stage.style.backgroundImage = `url(${base}/maps/${mapId}-flat.svg)`;
  stage.style.transform = `rotateX(${RX}deg) rotateZ(${RZ}deg)`;
  for (const b of B.buildings) stage.appendChild(box(b));
  renderPins();
  const vw = view.clientWidth || 1200, vh = view.clientHeight || 700;
  scale = Math.min(vw / B.w, vh / B.h) * 1.1;
  panX = 0; panY = 0;
  apply();
}

function hide() { active = false; }

/* camera: drag to pan, wheel to zoom */
let dragging = false, sx = 0, sy = 0;
view.addEventListener('pointerdown', (e) => {
  dragging = true; sx = e.clientX - panX; sy = e.clientY - panY;
  view.setPointerCapture(e.pointerId);
});
view.addEventListener('pointermove', (e) => {
  if (!dragging) return;
  panX = e.clientX - sx; panY = e.clientY - sy;
  apply();
});
view.addEventListener('pointerup', () => { dragging = false; });
view.addEventListener('wheel', (e) => {
  e.preventDefault();
  scale = Math.min(2.2, Math.max(0.2, scale * (e.deltaY < 0 ? 1.12 : 0.89)));
  apply();
}, { passive: false });
document.getElementById('iso-zoom-in').addEventListener('click', () => { scale = Math.min(2.2, scale * 1.25); apply(); });
document.getElementById('iso-zoom-out').addEventListener('click', () => { scale = Math.max(0.2, scale / 1.25); apply(); });
document.getElementById('iso-reset').addEventListener('click', () => { if (curMap) show(curMap); });

/* live filter + map-switch sync with the 2D layer drawer */
window.addEventListener('rr:markers', () => {
  if (!active) return;
  const last = window.__lastMarkers;
  if (last && last.mapId !== curMap) show(last.mapId);
  else renderPins();
});

window.ISO = { show, hide, get active() { return active; } };
