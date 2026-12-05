#!/usr/bin/env python3
"""Generate blueprint-style SVG maps + markers.json for the ROB RUN Field Manual.
Coordinates are SVG pixels (x right, y down); the Leaflet layer inverts y.
Positions are cartographer-placed approximations unless a source gives an exact spot."""
import json, os

OUT_SVG = os.path.expanduser("~/robrun-wiki/public/maps")
OUT_DATA = os.path.expanduser("~/robrun-wiki/public/data")
os.makedirs(OUT_SVG, exist_ok=True)

INK = "#0F1115"; SURF = "#181B22"; EDGE = "#262A34"; AMBER = "#F59E0B"
GRID = "#1B2029"; ROAD = "#232936"; WATER = "#0D1B24"; BLUELINE = "#2A3550"

def grid(w, h, step=64):
    lines = []
    for x in range(0, w + 1, step):
        lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{GRID}" stroke-width="1"/>')
    for y in range(0, h + 1, step):
        lines.append(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
    return "".join(lines)

def label(x, y, text, size=22, color="#6B7280", anchor="middle", mono=True, opacity=1):
    f = "font-family='ui-monospace,monospace'" if mono else ""
    return (f"<text x='{x}' y='{y}' fill='{color}' font-size='{size}' text-anchor='{anchor}' {f} "
            f"letter-spacing='2' opacity='{opacity}'>{text}</text>")

def svg_wrap(w, h, body, name):
    s = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
         f"<rect width='{w}' height='{h}' fill='{INK}'/>{grid(w,h)}{body}"
         f"<text x='{w-24}' y='{h-24}' fill='#374151' font-size='18' text-anchor='end' font-family='ui-monospace,monospace'>ROB RUN // {name} — COMMUNITY SURVEY</text>"
         f"</svg>")
    return s

markers = []
BUILDINGS = {}        # mapId -> {w, h, buildings:[{x,y,w,h,t,fill,stroke,kind,name}]}
REMOVE_FLAT = []      # svg fragments excluded from the -flat.svg ground variant

def mark(id, mapId, category, sub, title, x, y, tool=None, respawn=None, loot=None, notes=None, confidence="approx"):
    markers.append({"id": id, "mapId": mapId, "category": category, "subcategory": sub, "title": title,
                    "coords": [x, y], "requiredTool": tool, "respawnSec": respawn,
                    "lootTable": loot or [], "imageUrl": None, "notes": notes, "confidence": confidence})

def block(x, y, w, h, fill=SURF, stroke=EDGE, sw=2, ext=0, kind="bldg", name=None, label_frag=None):
    r = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>"
    if ext:
        BUILDINGS[_cur]["buildings"].append({"x": x, "y": y, "w": w, "h": h, "t": ext,
                                             "fill": fill, "stroke": stroke, "kind": kind, "name": name})
        REMOVE_FLAT.append(r)
        if label_frag:
            REMOVE_FLAT.append(label_frag)
    return r

def flat_body(b, name):
    s = "".join(b)
    for frag in REMOVE_FLAT:
        s = s.replace(frag, "", 1)
    return s

def begin(map_id):
    global _cur, REMOVE_FLAT
    _cur = map_id
    BUILDINGS[map_id] = {"w": None, "h": None, "buildings": []}
    REMOVE_FLAT = []

# ================= LOOTY BAY (2048x1536) =================
W, H = 2048, 1536
begin("looty-bay")
BUILDINGS[_cur]["w"], BUILDINGS[_cur]["h"] = W, H
b = []
# water (south coast)
b.append(f"<path d='M0,1240 C400,1180 800,1260 1200,1220 C1600,1180 1900,1240 2048,1210 L2048,1536 L0,1536 Z' fill='{WATER}' stroke='#1E3A4C' stroke-width='2'/>")
b.append(label(1024, 1460, "GULF OF LOOTY BAY", 26, "#1E4A5C"))
# district fills
b.append(f"<rect x='880' y='420' width='560' height='520' fill='#141920' stroke='{BLUELINE}' stroke-width='2' stroke-dasharray='8 6'/>")
b.append(f"<rect x='1500' y='420' width='460' height='560' fill='#131A18' stroke='#2A4A3A' stroke-width='2' stroke-dasharray='8 6'/>")
b.append(f"<rect x='180' y='160' width='580' height='480' fill='#191620' stroke='#3A2A4A' stroke-width='2' stroke-dasharray='8 6'/>")
b.append(f"<rect x='620' y='1000' width='820' height='230' fill='#1A1A14' stroke='#4A4A2A' stroke-width='2' stroke-dasharray='8 6'/>")
b.append(f"<rect x='140' y='760' width='460' height='380' fill='#161A1E' stroke='#2A3A4A' stroke-width='2' stroke-dasharray='8 6'/>")
b.append(label(1160, 400, "DOWNTOWN", 24, "#4A5A75"))
b.append(label(1730, 400, "PALM SIDE", 24, "#3A6A5A"))
b.append(label(470, 140, "LORAINE HILLS", 24, "#6A5A8A"))
b.append(label(1030, 990, "SUNNY BEACH", 24, "#8A8A4A"))
b.append(label(370, 745, "DOCKSIDE", 24, "#4A6A8A"))
# roads downtown grid
for x in [960, 1080, 1200, 1320]:
    b.append(f"<line x1='{x}' y1='420' x2='{x}' y2='940' stroke='{ROAD}' stroke-width='14'/>")
for y in [500, 620, 740, 860]:
    b.append(f"<line x1='880' y1='{y}' x2='1440' y2='{y}' stroke='{ROAD}' stroke-width='14'/>")
# main avenues
b.append(f"<line x1='180' y1='700' x2='1960' y2='700' stroke='{ROAD}' stroke-width='18'/>")
b.append(f"<line x1='760' y1='160' x2='760' y2='1240' stroke='{ROAD}' stroke-width='16'/>")
b.append(f"<line x1='1440' y1='680' x2='1500' y2='700' stroke='{ROAD}' stroke-width='14'/>")
b.append(f"<line x1='620' y1='1115' x2='1440' y2='1115' stroke='{ROAD}' stroke-width='14'/>")
# downtown buildings
import random
random.seed(7)
for bx in range(890, 1420, 130):
    for by in range(430, 920, 130):
        if random.random() < 0.8:
            bw, bh = random.choice([46, 60, 74]), random.choice([46, 60, 74])
            b.append(block(bx + random.randint(0, 12), by + random.randint(0, 12), bw, bh, ext=max(16, int(max(bw, bh) * 0.45))))
# palm side villas
for bx in range(1520, 1930, 105):
    for by in range(440, 950, 130):
        if random.random() < 0.65:
            b.append(block(bx + random.randint(0, 16), by + random.randint(0, 20), 52, 52, "#17201C", "#2A3A34", ext=24))
# hills houses
for i in range(14):
    hx, hy = random.randint(220, 700), random.randint(200, 600)
    hw, hh = random.choice([40, 54]), random.choice([40, 54])
    b.append(block(hx, hy, hw, hh, "#1C1826", "#33294A", ext=22))
# sunny beach row
for bx in range(650, 1420, 95):
    b.append(block(bx, random.randint(1030, 1080), 44, 44, "#201F16", "#3F3E24", ext=18))
# dockside warehouses
for bx in range(170, 580, 110):
    for by in range(790, 1120, 115):
        if random.random() < 0.8:
            b.append(block(bx, by, 84, 70, "#161C22", "#2A3644", ext=32))
# pier
b.append(f"<rect x='980' y='1220' width='60' height='150' fill='{SURF}' stroke='{EDGE}' stroke-width='2'/>")

# ---- landmarks (marker coords must match) ----
def landmark(x, y, w, h, name, color=AMBER):
    r = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='#241D10' stroke='{color}' stroke-width='3'/>"
    lab = label(x + w/2, y - 10, name, 16, color)
    b.append(r)
    b.append(lab)
    REMOVE_FLAT.extend([r, lab])
    BUILDINGS[_cur]["buildings"].append({"x": x, "y": y, "w": w, "h": h, "t": 46,
                                         "fill": "#241D10", "stroke": color, "kind": "landmark", "name": name})

landmark(1090, 640, 90, 90, "LOOTY BAY BANK")
mark("heist-bank", "looty-bay", "heist", "bank", "Looty Bay Bank", 1135, 685,
     tool="Drill + 3× Mini Drill + Bank ID Card",
     loot=[{"itemId": "bank-money-bag", "dropRate": None}, {"itemId": "gold-bar", "dropRate": None}],
     notes="Downtown. 3 large safes, 12 deposit boxes. Gold Vault special job. Open a bank account here as a Civilian to unlock laundering.",
     confidence="confirmed-location")
landmark(1650, 600, 80, 70, "ART GALLERY")
mark("heist-art-gallery", "looty-bay", "heist", "gallery", "Art Gallery (BIG EGG)", 1690, 635,
     tool="Glass Cutter (3 Code Tablets at Barter) or Keycard V6",
     loot=[{"itemId": "big-egg-53", "dropRate": None}],
     notes="Palm Side. Exhibit Theft special job: the Fabergé egg display piece. Keycard opens vault with 2 large safes.",
     confidence="confirmed-location")
landmark(420, 300, 70, 60, "MANSION")
mark("heist-mansion", "looty-bay", "heist", "mansion", "Aristocrat's Mansion", 455, 330,
     loot=[], notes="Loraine Hills. High-tier residential target.", confidence="confirmed-location")
mark("heist-cottage5", "looty-bay", "heist", "cottage", "Cottage No. 5", 330, 520,
     notes="Loraine Hills residential target.", confidence="confirmed-location")
mark("heist-luxury-cottage", "looty-bay", "heist", "cottage", "Luxury Cottage", 560, 540,
     notes="Loraine Hills residential target.", confidence="confirmed-location")
landmark(850, 1040, 60, 50, "PHARMACY")
mark("shop-pharmacy", "looty-bay", "vendor", "pharmacy", "Pharmacy (Sunny Beach)", 880, 1065,
     notes="Sunny Beach. Safe Key Pharmacy Sunny Beach exists in the key database.", confidence="confirmed-location")
landmark(1830, 830, 70, 55, "GUN SHOP EAST")
mark("shop-gun-east", "looty-bay", "vendor", "gun-shop", "Gun Shop East", 1865, 857,
     notes="Room Key Gun Shop East exists in the key database.", confidence="confirmed-location")
landmark(1330, 1150, 80, 55, "LENNY'S MOTEL")
mark("hub-lennys", "looty-bay", "vendor", "hub", "Lenny's Motel (city access)", 1370, 1177,
     notes="Starting accommodation: tutorial, Black Market access, cash storage, Barter dealer, neutral hub.", confidence="confirmed-location")
landmark(300, 900, 90, 70, "SALES CENTER")
mark("vendor-sales-center", "looty-bay", "vendor", "sell", "Sales Center (Dockside)", 345, 935,
     notes="Sell loot here. Settlement residents can offload goods; anyone can walk in.", confidence="confirmed-location")
# generic infrastructure (approximate)
for i, (x, y) in enumerate([(1000, 520), (1250, 760), (1560, 540), (700, 1060)]):
    mark(f"atm-{i+1}", "looty-bay", "heist", "atm", f"ATM #{i+1}", x, y,
         notes="ATMs get restocked over time.", confidence="approx")
for i, (x, y) in enumerate([(950, 860), (1400, 460), (1730, 930), (380, 830)]):
    mark(f"parking-{i+1}", "looty-bay", "vendor", "parking", f"Parking Terminal #{i+1}", x, y,
         notes="Free rental car when you have no active vehicle.", confidence="approx")
for i, (x, y) in enumerate([(1120, 550), (1350, 700), (1600, 760)]):
    mark(f"camera-{i+1}", "looty-bay", "loot", "camera", f"Security Camera #{i+1}", x, y,
         notes="Shoot cameras before a heist or the alarm can still go off.", confidence="approx")
for i, (x, y, t) in enumerate([(96, 700, "West"), (2000, 700, "East"), (760, 60, "North"), (1100, 1300, "Pier")]):
    mark(f"exfil-{t.lower()}", "looty-bay", "vendor", "exfil", f"{t} Exfil", x, y,
         notes="District exfil border.", confidence="approx")
mark("fence-van-1", "looty-bay", "vendor", "fence", "Fence Van (reported)", 620, 760,
     notes="Fence vans move; sell stolen goods for cash. Position reported by the community, verify in game.", confidence="reported")
mark("loot-jewelry-1", "looty-bay", "loot", "jewelry", "Jewelry Shop (reported)", 1290, 610,
     notes="Jewelry shops are named heist targets in dev posts; exact stock varies.", confidence="reported")
mark("hidden-room-1", "looty-bay", "heist", "hidden", "Hidden Room (reported)", 550, 420,
     tool="Mini Drill", notes="Rooms behind purple-or-better room keys need the Mini Drill for their safes.", confidence="reported")

svg = svg_wrap(W, H, "".join(b), "LOOTY BAY")
open(f"{OUT_SVG}/looty-bay.svg", "w").write(svg)
open(f"{OUT_SVG}/looty-bay-flat.svg", "w").write(svg_wrap(W, H, flat_body(b, "LOOTY BAY"), "LOOTY BAY"))

# ================= DESERT GLOBAL MAP (2048x1536) =================
begin("desert")
BUILDINGS[_cur]["w"], BUILDINGS[_cur]["h"] = W, H
b = []
cx, cy, R = 1024, 700, 88
import math
def hexagon(cx, cy, r):
    pts = []
    for k in range(6):
        a = math.pi / 3 * k + math.pi / 6
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)
districts = json.load(open(f"{OUT_DATA}/districts.json"))
ring = [(0, 0, "highlands"), (1, 0, "rustvale"), (0, 1, "fairfield"), (-1, 1, "dustbowl"),
        (-1, 0, "redstone"), (0, -1, "loneford"), (1, -1, "cascadas"),
        (2, -1, "fallrock"), (-2, 1, "rivertown"), (1, 1, "el-peso")]
coords = {}
for q, r_, did in ring:
    x = cx + R * 1.55 * q * 1.9
    y = cy + R * 1.75 * r_ * 1.35 + (q % 2) * R * 0.9
    coords[did] = (x, y)
for d in districts:
    x, y = coords[d["id"]]
    col = AMBER if d["id"] == "highlands" else "#3A4A6A"
    b.append(f"<polygon points='{hexagon(x, y, R)}' fill='#141920' stroke='{col}' stroke-width='3'/>")
    b.append(label(x, y - 6, d["name"].upper(), 20, "#8A9AB8"))
    b.append(label(x, y + 20, "TIER " + ("?" if d["tier"] is None else str(d["tier"])), 14, "#5A6A88"))
    mark(f"district-{d['id']}", "desert", "territory", "district", f"{d['name']} District", int(x), int(y),
         notes=(d.get("note") or "District tier, plot costs and tax rates unverified — check in game.") , confidence="approx")
    # settlement dots
    for k in range(4):
        a = math.pi / 2 * k + 0.5
        sx, sy = int(x + 52 * math.cos(a)), int(y + 52 * math.sin(a))
        b.append(f"<circle cx='{sx}' cy='{sy}' r='6' fill='{SURF}' stroke='{EDGE}' stroke-width='2'/>")
# Looty Bay on the edge
b.append(f"<rect x='120' y='1330' width='180' height='110' fill='#141920' stroke='{AMBER}' stroke-width='3'/>")
b.append(label(210, 1395, "LOOTY BAY", 20, AMBER))
mark("city-looty-bay", "desert", "territory", "city", "Looty Bay (city)", 210, 1385,
     notes="The city for heists, deals, armored raids and murders.", confidence="confirmed-location")
b.append(label(1024, 120, "GLOBAL DESERT MAP — HEX SURVEY (DISTRICTS NOT TO SCALE)", 18, "#5A6A88"))
open(f"{OUT_SVG}/desert.svg", "w").write(svg_wrap(W, H, "".join(b), "DESERT"))
open(f"{OUT_SVG}/desert-flat.svg", "w").write(svg_wrap(W, H, "".join(b), "DESERT"))

# ================= LENNY'S MOTEL (1200x800) =================
begin("motel")
BUILDINGS[_cur]["w"], BUILDINGS[_cur]["h"] = 1200, 800
b = []
b.append(block(80, 80, 1040, 640, "#12161C", EDGE, 3))
rooms = [("LOBBY & LENNY", 120, 130, 300, 200), ("BLACK MARKET", 120, 380, 300, 300),
         ("YOUR ROOM", 470, 130, 300, 200), ("CASH STORAGE", 470, 380, 300, 130),
         ("BARTER DEALER", 470, 550, 300, 130), ("MOTEL COURT", 820, 130, 260, 550)]
for name, x, y, w, h in rooms:
    lab = label(x + w/2, y + h/2, name, 16, "#8A9AB8")
    b.append(block(x, y, w, h, SURF, EDGE, ext=18, kind="room", name=name, label_frag=lab))
    b.append(lab)
mark("motel-lenny", "motel", "vendor", "npc", "Lenny", 270, 230, notes="Tutorial, shipments and unlock tree.", confidence="confirmed-location")
mark("motel-blackmarket", "motel", "vendor", "blackmarket", "Black Market", 270, 530, notes="Buy unlocked weapons and gear.", confidence="confirmed-location")
mark("motel-barter", "motel", "vendor", "barter", "Barter Dealer", 620, 615, notes="Trade finds for tools — e.g. Glass Cutter for 3 full Code Tablets; armory ID Card for Evidence.", confidence="confirmed-location")
mark("motel-storage", "motel", "vendor", "storage", "Cash Storage", 620, 445, notes="Neutral cash storage.", confidence="confirmed-location")
open(f"{OUT_SVG}/motel.svg", "w").write(svg_wrap(1200, 800, "".join(b), "LENNY'S MOTEL"))
open(f"{OUT_SVG}/motel-flat.svg", "w").write(svg_wrap(1200, 800, flat_body(b, "LENNY'S MOTEL"), "LENNY'S MOTEL"))

# ================= SALES CENTER / HANGAR (1200x800) =================
begin("sales-center")
BUILDINGS[_cur]["w"], BUILDINGS[_cur]["h"] = 1200, 800
b = []
b.append(block(80, 80, 1040, 640, "#12161C", EDGE, 3))
for name, x, y, w, h in [("SELL COUNTER", 140, 140, 340, 220), ("TRADE LAPTOP", 140, 420, 340, 220),
                          ("HANGAR BAY", 540, 140, 520, 500)]:
    lab = label(x + w/2, y + h/2, name, 16, "#8A9AB8")
    b.append(block(x, y, w, h, SURF, EDGE, ext=18, kind="room", name=name, label_frag=lab)); b.append(lab)
mark("sc-sell", "sales-center", "vendor", "sell", "Sell Counter", 310, 250, notes="Only tenants of the district can sell at its Sales Center; sale bonus scales with district level.", confidence="confirmed-location")
mark("sc-laptop", "sales-center", "vendor", "trade-laptop", "Trade Laptop", 310, 530, notes="Vendor tier equals your plot's district level: I without a plot, II at level 2, III at level 3.", confidence="confirmed-location")
mark("sc-hangar", "sales-center", "loot", "vehicle", "Hangar Bay", 800, 390, notes="Better cars need a higher-level district.", confidence="approx")
open(f"{OUT_SVG}/sales-center.svg", "w").write(svg_wrap(1200, 800, "".join(b), "SALES CENTER"))
open(f"{OUT_SVG}/sales-center-flat.svg", "w").write(svg_wrap(1200, 800, flat_body(b, "SALES CENTER"), "SALES CENTER"))

# ================= PRISON (1200x800) =================
begin("prison")
BUILDINGS[_cur]["w"], BUILDINGS[_cur]["h"] = 1200, 800
b = []
b.append(block(80, 80, 1040, 640, "#12161C", EDGE, 3))
for name, x, y, w, h in [("CELL BLOCK A", 120, 130, 280, 240), ("CELL BLOCK B", 120, 420, 280, 240),
                          ("YARD", 460, 130, 300, 530), ("ARMORY", 820, 130, 240, 240), ("GATE HOUSE", 820, 420, 240, 240)]:
    lab = label(x + w/2, y + h/2, name, 16, "#8A9AB8")
    b.append(block(x, y, w, h, SURF, EDGE, ext=18, kind="room", name=name, label_frag=lab)); b.append(lab)
mark("prison-start", "prison", "loot", "start", "Tutorial Start (your cell)", 260, 250, notes="Prison escape is the tutorial and the first step of the beginner route.", confidence="confirmed-location")
mark("prison-armory", "prison", "heist", "armory", "Prison Armory", 940, 250, tool="Armory ID Card (Barter: Evidence)", notes="Police armories are listed heist targets; the armory ID Card trades for Evidence at the Barter.", confidence="reported")
mark("prison-exit", "prison", "vendor", "exfil", "Gate House Exit", 940, 540, notes="Escape route.", confidence="approx")
open(f"{OUT_SVG}/prison.svg", "w").write(svg_wrap(1200, 800, "".join(b), "PRISON"))
open(f"{OUT_SVG}/prison-flat.svg", "w").write(svg_wrap(1200, 800, flat_body(b, "PRISON"), "PRISON"))

json.dump(markers, open(f"{OUT_DATA}/markers.json", "w"), indent=1)
json.dump(BUILDINGS, open(f"{OUT_DATA}/buildings.json", "w"))
print(f"maps written, {len(markers)} markers, {sum(len(v['buildings']) for v in BUILDINGS.values())} extruded buildings")
