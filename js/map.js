/* ROB RUN Field Manual — interactive map engine (Leaflet CRS.Simple) */
const base = window.__BASE || '/robrun-wiki';
const MAPS = {
  'looty-bay':   { name: 'Looty Bay (City)', img: 'looty-bay.webp', w: 4096, h: 3355 },
  'desert':      { name: 'Global Desert', img: 'desert.webp', w: 2694, h: 1984 },
  'motel':       { name: "Lenny's Motel", img: 'motel.webp', w: 2048, h: 1205 },
  'sales-center':{ name: 'Sales Center / Hangar', img: 'sales-center.webp', w: 1000, h: 1000 },
  'prison':      { name: 'Prison', img: 'prison.webp', w: 900, h: 700 },
};
const CATS = {
  heist:     { label: 'Heist & Cash Targets', color: '#F59E0B' },
  vendor:    { label: 'Vendors & Exfils', color: '#3B82F6' },
  loot:      { label: 'Loot & Hazards', color: '#A855F7' },
  territory: { label: 'Desert Territory', color: '#22C55E' },
  user:      { label: 'My Pins', color: '#EC4899' },
};
const CONF = {
  'confirmed-location': { label: 'confirmed location', cls: 'text-runc border-runc/40' },
  'approx':   { label: 'approximate position', cls: 'text-amber border-amber/40' },
  'reported': { label: 'reported — unverified', cls: 'text-crimson border-crimson/40' },
};

const params = new URLSearchParams(location.search);
let currentMap = MAPS[params.get('map')] ? params.get('map') : 'looty-bay';
let ALL = [];
const [markers, items] = await Promise.all([
  fetch(`${base}/data/markers.json`).then(r => r.json()),
  fetch(`${base}/data/items.json`).then(r => r.json()),
]);
ALL = markers;

const map = L.map('map', { crs: L.CRS.Simple, minZoom: -2, maxZoom: 3, zoomControl: false, attributionControl: false });
L.control.zoom({ position: 'bottomright' }).addTo(map);
let overlay = null, layerGroups = {}, heat = null, routeLine = null, routePts = [], routeMode = false, pinMode = false;
let userPins = JSON.parse(localStorage.getItem('rr-user-pins-v1') || '[]');

const toLatLng = (x, y) => [-y, x];

function setMap(id) {
  currentMap = id;
  document.querySelectorAll('[data-map-btn]').forEach(b => {
    const on = b.dataset.mapBtn === id;
    b.classList.toggle('text-amber', on); b.classList.toggle('bg-surface', on); b.classList.toggle('border-amber/40', on); b.classList.toggle('border', on);
  });
  const M = MAPS[id];
  const bounds = [[0, 0], [-M.h, M.w]];
  if (overlay) map.removeLayer(overlay);
  overlay = L.imageOverlay(`${base}/maps/${M.img}`, bounds).addTo(map);
  map.setMaxBounds(bounds);
  map.fitBounds(bounds);
  buildLayers();
  const url = new URL(location); url.searchParams.set('map', id); history.replaceState(null, '', url);
}

function markerIcon(m) {
  const c = CATS[m.category]?.color || '#9CA3AF';
  return L.circleMarker(toLatLng(...m.coords), {
    radius: m.category === 'territory' ? 12 : 7, color: c, weight: 2,
    fillColor: c, fillOpacity: 0.35, opacity: 0.9,
  });
}

function visibleCategories() {
  return Object.fromEntries([...document.querySelectorAll('[data-layer]')].map(cb => [cb.dataset.layer, cb.checked]));
}

function buildLayers() {
  Object.values(layerGroups).forEach(g => map.removeLayer(g));
  layerGroups = {};
  const vis = visibleCategories();
  const finder = document.getElementById('item-finder').value.trim().toLowerCase();
  const mapsMarkers = ALL.filter(m => m.mapId === currentMap);
  const visMarkers = [], visUser = [];
  for (const m of mapsMarkers) {
    if (finder && !(m.title.toLowerCase().includes(finder) ||
        (m.lootTable || []).some(l => (l.itemId || '').replaceAll('-', ' ').includes(finder)) ||
        (m.notes || '').toLowerCase().includes(finder) ||
        (m.requiredTool || '').toLowerCase().includes(finder))) continue;
    if (vis[m.category] === false) continue;
    (layerGroups[m.category] ||= L.layerGroup()).addLayer(markerIcon(m).on('click', () => openInspector(m)));
    visMarkers.push(m);
  }
  // user pins
  if (vis.user !== false) {
    for (const p of userPins.filter(p => p.mapId === currentMap)) {
      visUser.push(p);
      (layerGroups.user ||= L.layerGroup()).addLayer(
        markerIcon({ category: 'user', coords: p.coords }).bindTooltip(p.note || 'My pin')
          .on('contextmenu', () => { userPins = userPins.filter(q => q !== p); localStorage.setItem('rr-user-pins-v1', JSON.stringify(userPins)); buildLayers(); })
      );
    }
  }
  Object.entries(layerGroups).forEach(([k, g]) => g.addTo(map));
  buildHeat(mapsMarkers);
  renderLayerPanel(mapsMarkers);
  window.__lastMarkers = { mapId: currentMap, markers: visMarkers, userPins: visUser };
  window.dispatchEvent(new CustomEvent('rr:markers', { detail: window.__lastMarkers }));
}

function buildHeat(mapsMarkers) {
  if (heat) { map.removeLayer(heat); heat = null; }
  if (!document.getElementById('heat-toggle').classList.contains('on')) return;
  const pts = mapsMarkers.filter(m => m.category === 'heist' || m.category === 'loot')
    .map(m => [...toLatLng(...m.coords), m.subcategory === 'bank' || m.subcategory === 'gallery' ? 1.0 : 0.5]);
  if (pts.length && L.heatLayer) heat = L.heatLayer(pts, { radius: 60, blur: 45, maxZoom: 1,
    gradient: { 0.2: '#262A34', 0.5: '#F59E0B', 0.8: '#EF4444' } }).addTo(map);
}

function renderLayerPanel(mapsMarkers) {
  const el = document.getElementById('layers');
  const counts = {};
  mapsMarkers.forEach(m => counts[m.category] = (counts[m.category] || 0) + 1);
  counts.user = userPins.filter(p => p.mapId === currentMap).length;
  el.innerHTML = Object.entries(CATS).map(([k, c]) => {
    if (!counts[k] && k !== 'user') return '';
    const subs = {};
    mapsMarkers.filter(m => m.category === k).forEach(m => subs[m.subcategory] = (subs[m.subcategory] || 0) + 1);
    return `<div>
      <label class="flex items-center gap-2 text-sm cursor-pointer">
        <input type="checkbox" data-layer="${k}" checked class="accent-amber" />
        <span class="w-2.5 h-2.5 rounded-full" style="background:${c.color}"></span>
        <span>${c.label}</span>
        <span class="ml-auto text-xs text-gray-500 font-mono">${counts[k] || 0}</span>
      </label>
      <div class="ml-7 mt-1 text-[11px] text-gray-500">${Object.entries(subs).map(([s, n]) => `${s} (${n})`).join(' · ')}</div>
    </div>`;
  }).join('');
  el.querySelectorAll('[data-layer]').forEach(cb => cb.addEventListener('change', buildLayers));
}

/* inspector */
let currentMarker = null;
window.__openInspector = (m) => openInspector(m);
function openInspector(m) {
  currentMarker = m;
  const ins = document.getElementById('inspector');
  ins.classList.remove('hidden');
  document.getElementById('insp-cat').textContent = `${CATS[m.category]?.label || m.category} · ${m.subcategory}`;
  document.getElementById('insp-title').textContent = m.title;
  const conf = CONF[m.confidence || 'approx'];
  document.getElementById('insp-conf').innerHTML = `<span class="chip ${conf.cls}">${conf.label}</span>`;
  const tr = document.getElementById('insp-tool-row');
  if (m.requiredTool) { tr.classList.remove('hidden'); document.getElementById('insp-tool').textContent = m.requiredTool; } else tr.classList.add('hidden');
  const rr = document.getElementById('insp-respawn-row');
  if (m.respawnSec) { rr.classList.remove('hidden'); document.getElementById('insp-respawn').textContent = m.respawnSec + ' s'; } else rr.classList.add('hidden');
  document.getElementById('insp-coords').textContent = `X ${m.coords[0]} · Y ${m.coords[1]}`;
  document.getElementById('insp-notes').textContent = m.notes || '—';
  const loot = (m.lootTable || []).map(l => {
    const it = items.find(i => i.id === l.itemId);
    return `<a href="${base}/database/${it ? it.slug : ''}/" class="flex items-center gap-2 text-sm py-1 hover:text-amber">
      <span class="w-2 h-2 rounded-full" style="background:${rarityColor(it?.rarity)}"></span>${it ? it.name : l.itemId}</a>`;
  }).join('');
  document.getElementById('insp-loot').innerHTML = loot ? `<div class="text-xs text-gray-500 font-mono mb-1">POSSIBLE LOOT</div>${loot}` : '';
  map.flyTo(toLatLng(...m.coords), Math.max(map.getZoom(), 0));
  if (window.lucide) lucide.createIcons();
}
function rarityColor(r) {
  return { common: '#9CA3AF', uncommon: '#22C55E', rare: '#3B82F6', epic: '#A855F7', legendary: '#F59E0B', exotic: '#EC4899' }[r] || '#9CA3AF';
}
document.getElementById('insp-close').addEventListener('click', () => document.getElementById('inspector').classList.add('hidden'));
document.getElementById('copy-pin').addEventListener('click', async (e) => {
  if (!currentMarker) return;
  const url = new URL(location); url.searchParams.set('map', currentMap); url.searchParams.set('pin', currentMarker.id);
  await navigator.clipboard.writeText(url.toString());
  e.currentTarget.innerHTML = '✓ Link copied';
  setTimeout(() => e.currentTarget.innerHTML = '<i data-lucide="link" class="w-4 h-4"></i> Copy Direct Pin Link', 1500);
});

/* coords + route + pins */
map.on('mousemove', e => {
  document.getElementById('coord-x').textContent = Math.round(e.latlng.lng);
  document.getElementById('coord-y').textContent = Math.round(-e.latlng.lat);
});
map.on('click', e => {
  if (routeMode) {
    routePts.push(e.latlng);
    if (routeLine) map.removeLayer(routeLine);
    routeLine = L.polyline(routePts, { color: '#F59E0B', weight: 3, dashArray: '8 6' }).addTo(map);
    let d = 0;
    for (let i = 1; i < routePts.length; i++) d += map.distance(routePts[i - 1], routePts[i]);
    const runSecs = d / 6; // ~6 units/s sprint estimate
    document.getElementById('route-info').classList.remove('hidden');
    document.getElementById('route-info').textContent = `${Math.round(d)} units · ~${Math.round(runSecs)}s sprint`;
  } else if (pinMode) {
    const note = prompt('Pin note:') || 'My pin';
    userPins.push({ mapId: currentMap, coords: [Math.round(e.latlng.lng), Math.round(-e.latlng.lat)], note });
    localStorage.setItem('rr-user-pins-v1', JSON.stringify(userPins));
    pinMode = false; document.getElementById('pin-toggle').classList.remove('text-amber');
    buildLayers();
  }
});
document.getElementById('route-toggle').addEventListener('click', (e) => {
  routeMode = !routeMode; pinMode = false;
  e.currentTarget.classList.toggle('text-amber', routeMode);
  if (!routeMode) {
    routePts = []; if (routeLine) { map.removeLayer(routeLine); routeLine = null; }
    document.getElementById('route-info').classList.add('hidden');
  }
});
document.getElementById('pin-toggle').addEventListener('click', (e) => {
  pinMode = !pinMode; routeMode = false;
  e.currentTarget.classList.toggle('text-amber', pinMode);
});

/* drawer + filters */
document.getElementById('drawer-collapse').addEventListener('click', () => {
  document.getElementById('drawer').style.transform = 'translateX(-120%)';
  document.getElementById('drawer-open').classList.remove('hidden');
});
document.getElementById('drawer-open').addEventListener('click', () => {
  document.getElementById('drawer').style.transform = '';
  document.getElementById('drawer-open').classList.add('hidden');
});
document.getElementById('show-all').addEventListener('click', () => { document.querySelectorAll('[data-layer]').forEach(cb => cb.checked = true); buildLayers(); });
document.getElementById('hide-all').addEventListener('click', () => { document.querySelectorAll('[data-layer]').forEach(cb => cb.checked = false); buildLayers(); });
document.getElementById('item-finder').addEventListener('input', buildLayers);
document.getElementById('heat-toggle').addEventListener('click', (e) => {
  e.currentTarget.classList.toggle('on');
  e.currentTarget.classList.toggle('text-amber');
  buildLayers();
});
document.querySelectorAll('[data-map-btn]').forEach(b => b.addEventListener('click', () => setMap(b.dataset.mapBtn)));

/* 2D / 2.5D view toggle */
let isoOn = false;
const viewToggleBtn = document.getElementById('view-toggle');
function setIso(on) {
  isoOn = on;
  viewToggleBtn.classList.toggle('bg-amber', on);
  viewToggleBtn.classList.toggle('text-ink', on);
  document.getElementById('iso-view').classList.toggle('hidden', !on);
  document.getElementById('map').style.visibility = on ? 'hidden' : '';
  ['route-toggle', 'pin-toggle'].forEach(id => {
    const b = document.getElementById(id);
    b.classList.toggle('opacity-40', on);
    b.classList.toggle('pointer-events-none', on);
  });
  if (on && window.ISO) ISO.show(currentMap);
  const url = new URL(location);
  if (on) url.searchParams.set('view', 'iso'); else url.searchParams.delete('view');
  history.replaceState(null, '', url);
}
viewToggleBtn.addEventListener('click', () => setIso(!isoOn));

/* item finder datalist */
document.getElementById('item-list').innerHTML = items.map(i => `<option value="${i.name}">`).join('');

/* boot */
setMap(currentMap);
if (params.get('view') === 'iso') setIso(true);
const pinId = params.get('pin');
if (pinId) {
  const m = ALL.find(x => x.id === pinId);
  if (m) { if (m.mapId !== currentMap) setMap(m.mapId); openInspector(m); }
}
