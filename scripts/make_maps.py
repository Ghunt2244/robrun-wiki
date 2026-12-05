#!/usr/bin/env python3
"""Maps + markers for the ROB RUN Field Manual.

City, desert and motel maps use REAL game geometry (robrun.info atlas, rendered
from original Unity scene data; corroborated by robruncalc.com's in-game map).
Marker positions for named buildings, ATMs and desert districts come from that
datamined atlas. Sales Center and Prison have no public real layout, so they
stay hand-drawn blueprints labelled as approximations."""
import json, os

OUT_SVG = os.path.expanduser("~/robrun-wiki/public/maps")
OUT_DATA = os.path.expanduser("~/robrun-wiki/public/data")
os.makedirs(OUT_SVG, exist_ok=True)

INK = "#0F1115"; SURF = "#181B22"; EDGE = "#262A34"; AMBER = "#F59E0B"
GRID = "#1B2029"

markers = []
BUILDINGS = {}   # mapId -> {w, h, img, buildings:[...]}  (for the 2.5D view)

def mark(id, mapId, category, sub, title, x, y, tool=None, respawn=None, loot=None, notes=None, confidence="approx"):
    markers.append({"id": id, "mapId": mapId, "category": category, "subcategory": sub, "title": title,
                    "coords": [int(x), int(y)], "requiredTool": tool, "respawnSec": respawn,
                    "lootTable": loot or [], "imageUrl": None, "notes": notes, "confidence": confidence})

# ================= LOOTY BAY (real map, 4096x3355) =================
# Source: robrun.info atlas (original Unity geometry, build 27059819), positions datamined.
LBW, LBH = 4096, 3355
BUILDINGS["looty-bay"] = {"w": LBW, "h": LBH, "img": "maps/looty-bay.webp", "buildings": []}

def heist(id, sub, title, x, y, notes, tool=None, loot=None):
    mark(id, "looty-bay", "heist", sub, title, x, y, tool=tool, loot=loot, notes=notes, confidence="confirmed-location")

heist("heist-bank", "bank", "Looty Bay Bank", 3178, 1142,
      "Downtown. The city's main bank: vault door plus key-locked side entrance, safes and deposit boxes inside. Open an account here as a Civilian to unlock laundering.",
      tool="Drill + 3× Mini Drill + Bank ID Card",
      loot=[{"itemId": "bank-money-bag", "dropRate": None}, {"itemId": "gold-bar", "dropRate": None}])
heist("heist-art-gallery", "gallery", "Art Gallery (BIG EGG)", 2099, 2674,
      "Parkside. Exhibit Theft special job: the Fabergé egg display piece. Keycard V6 opens the vault with 2 large safes.",
      tool="Glass Cutter (3 Code Tablets at Barter) or Keycard V6",
      loot=[{"itemId": "big-egg-53", "dropRate": None}])
heist("heist-grand-hotel", "hotel", "Grand Hotel (Lambo Heist)", 1096, 1638,
      "Sunny Beach. The most prestigious hotel in the city; confirmed in game files as a major loot building. Dev-named 'Lambo Heist'.")
heist("heist-police-station", "police", "Police Station", 1934, 2313,
      "Parkside. Central police department with the armory. Armory ID Card trades for Evidence at the Barter.")
heist("heist-mansion", "mansion", "Aristocrat's Mansion", 1003, 774,
      "Loraine Hills. Lavish mansion in the upscale district; high-tier residential target.")
heist("heist-luxury-cottage", "cottage", "Luxury Cottage", 1199, 661, "Loraine Hills. Top-standard luxury residence.")
heist("heist-cottage3", "cottage", "Cottage No. 3", 1362, 653, "Loraine Hills. Rumor: the owner collected rare items.")
heist("heist-cottage4", "cottage", "Cottage No. 4", 1327, 882, "Loraine Hills residential target.")
heist("heist-cottage5", "cottage", "Cottage No. 5", 1183, 839, "Loraine Hills residential target.")
heist("heist-jewelry-east", "jewelry", "Jewelry Store: East", 3248, 2180, "Downtown. Brittany jewelry branch with one-of-a-kind pieces.")
heist("heist-jewelry-west", "jewelry", "Jewelry Store: West", 836, 1960, "Sunny Beach. Brittany jewelry branch with one-of-a-kind pieces.")
heist("heist-strip-club", "club", "Strip Club", 703, 2356, "Sunny Beach nightlife target.")
heist("heist-gas-station", "gas", "Gas Station", 2867, 1929, "Downtown. Gas station with repair shop; officers like to stop here.")
heist("heist-reef-hotel", "hotel", "Reef Hotel", 1002, 2401, "Sunny Beach. The blue hotel overlooking the ocean.")
heist("heist-seasons-hotel", "hotel", "Seasons Hotel", 1264, 2397, "Sunny Beach. The yellow hotel overlooking the pier.")
heist("heist-conv-dt-center", "store", "Convenience Store · Downtown · Center", 3548, 1994, "Downtown business district.")
heist("heist-conv-dt-north", "store", "Convenience Store · Downtown · North", 3680, 1481, "Downtown resort side.")
heist("heist-conv-sb", "store", "Convenience Store · Sunny Beach", 937, 2034, "Sunny Beach.")
heist("heist-electronics-dt", "store", "Electronics Store · Downtown", 2806, 1519, "Emporium east branch: smartphones, laptops.")
heist("heist-electronics-sb", "store", "Electronics Store · Sunny Beach", 1355, 2162, "Emporium west branch: smartphones, laptops.")
heist("heist-rusty-burgers", "food", "Rusty Burgers Café", 2875, 2194, "Downtown burger joint.")
heist("heist-ocean-breeze", "food", "Ocean Breeze Café", 1132, 3032, "Sunny Beach. Small café on the pier.")

mark("gun-shop-east", "looty-bay", "vendor", "gun-shop", "Gun Shop: East", 3463, 2642,
     notes="Downtown. Coastal Eagle east branch.", confidence="confirmed-location")
mark("gun-shop-west", "looty-bay", "vendor", "gun-shop", "Gun Shop: West", 1163, 2192,
     notes="Sunny Beach. Coastal Eagle west branch. Room Key Gun Shop West exists in the key database.", confidence="confirmed-location")
mark("equipment-east", "looty-bay", "vendor", "equipment", "Equipment Store: East", 3110, 2684,
     notes="Downtown. Ammunition and protection.", confidence="confirmed-location")
mark("equipment-west", "looty-bay", "vendor", "equipment", "Equipment Store: West", 1191, 2080,
     notes="Sunny Beach. Ammunition and protection.", confidence="confirmed-location")
mark("pharmacy-downtown", "looty-bay", "vendor", "pharmacy", "Pharmacy · Downtown", 3250, 1980,
     notes="Main pharmacy chain, downtown branch.", confidence="confirmed-location")
mark("pharmacy-sunny-beach", "looty-bay", "vendor", "pharmacy", "Pharmacy · Sunny Beach", 1301, 2144,
     notes="Safe Key Pharmacy Sunny Beach exists in the key database.", confidence="confirmed-location")

ATMS = [(3176, 1130, "Downtown"), (1184, 2925, "Sunny Beach"), (683, 2376, "Sunny Beach"),
        (1264, 2057, "Sunny Beach"), (1472, 1361, "Sunny Beach"), (1078, 1578, "Sunny Beach"),
        (2224, 1940, "Parkside"), (2145, 2612, "Parkside"), (2822, 1498, "Downtown"),
        (3675, 1506, "Downtown"), (3730, 2156, "Downtown"), (3207, 1166, "Downtown"),
        (3279, 2215, "Downtown"), (3318, 2622, "Downtown")]
for i, (x, y, region) in enumerate(ATMS):
    mark(f"atm-{i+1}", "looty-bay", "heist", "atm", f"ATM #{i+1} ({region})", x, y,
         notes="ATMs get restocked over time.", confidence="confirmed-location")

# Map-edge exits, read from the real map geometry (trigger zones themselves unverified)
for id, t, x, y in [("exfil-west", "West Highway Exfil", 8, 2487), ("exfil-east", "East Bridge Exfil", 4088, 1117),
                    ("exfil-southeast", "East Highway Exfil (south)", 4088, 2587), ("exfil-pier", "Pier Exfil", 1080, 3325)]:
    mark(id, "looty-bay", "vendor", "exfil", t, x, y,
         notes="Road/water exit visible on the map; exact exfil trigger zone unverified.", confidence="approx")

# ================= GLOBAL DESERT (real map, 2694x1984) =================
# District positions from the game's district-select scene (space-realm), via robrun.info.
DW, DH = 2694, 1984
BUILDINGS["desert"] = {"w": DW, "h": DH, "img": "maps/desert.webp", "buildings": []}

DISTRICTS = [  # id, name, level, px, py  (levels datamined; names per hub.robrun.de + robrunwiki.net)
    ("highlands", "Highlands", 3, 1347, 1193), ("rivertown", "Rivertown", 2, 1347, 834),
    ("fallrock", "Fallrock", 2, 1057, 1193), ("el-peso", "El Peso", 2, 1555, 1337),
    ("dustbowl", "Dustbowl", 1, 1140, 546), ("redstone", "Redstone", 1, 1679, 762),
    ("fairfield", "Fairfield", 1, 808, 906), ("rustvale", "Rustvale", 1, 849, 1337),
    ("loneford", "Loneford", 1, 1845, 1049), ("cascadas", "Cascadas", 1, 1741, 1517),
]
for did, name, lvl, x, y in DISTRICTS:
    note = f"Level {lvl} district."
    if did == "highlands":
        note += " Central district: the clan holding Highlands provides the Shadow Governor, who taxes all other clans."
    else:
        note += " Plot costs and tax rates unverified — check in game."
    mark(f"district-{did}", "desert", "territory", "district", f"{name} District (L{lvl})", x, y,
         notes=note, confidence="confirmed-location")
mark("city-looty-bay", "desert", "territory", "city", "Looty Bay (city)", 2241, 1408,
     notes="The city for heists, deals, armored raids and murders. Position read from the map image.", confidence="approx")

# ================= LENNY'S MOTEL (real floor plan, 2048x1205) =================
MW, MH = 2048, 1205
BUILDINGS["motel"] = {"w": MW, "h": MH, "img": "maps/motel.webp", "buildings": []}
mark("motel-lenny", "motel", "vendor", "npc", "Lenny (Trader at the counter)", 971, 483,
     notes="Tutorial, shipments and unlock tree.", confidence="confirmed-location")
mark("motel-barter", "motel", "vendor", "barter", "Secret Door (Barter Dealer)", 1379, 711,
     notes="Trade finds for tools — e.g. Glass Cutter for 3 full Code Tablets; armory ID Card for Evidence.", confidence="confirmed-location")
mark("motel-entrance", "motel", "vendor", "exfil", "Main Entrance", 1042, 920,
     notes="Motel main entrance.", confidence="confirmed-location")

# ================= Blueprint maps (no public real layout — hand-drawn) =================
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
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
            f"<rect width='{w}' height='{h}' fill='{INK}'/>{grid(w,h)}{body}"
            f"<text x='{w-24}' y='{h-24}' fill='#374151' font-size='18' text-anchor='end' font-family='ui-monospace,monospace'>ROB RUN // {name} — HAND-DRAWN (NO PUBLIC LAYOUT)</text>"
            f"</svg>")

REMOVE_FLAT = []
def block(x, y, w, h, fill=SURF, stroke=EDGE, sw=2, ext=0, kind="bldg", name=None, label_frag=None):
    r = f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>"
    if ext:
        BUILDINGS[_cur]["buildings"].append({"x": x, "y": y, "w": w, "h": h, "t": ext,
                                             "fill": fill, "stroke": stroke, "kind": kind, "name": name})
        REMOVE_FLAT.append(r)
        if label_frag:
            REMOVE_FLAT.append(label_frag)
    return r

def flat_body(b):
    s = "".join(b)
    for frag in REMOVE_FLAT:
        s = s.replace(frag, "", 1)
    return s

def begin(map_id, w, h, img):
    global _cur, REMOVE_FLAT
    _cur = map_id
    BUILDINGS[map_id] = {"w": w, "h": h, "img": img, "buildings": []}
    REMOVE_FLAT = []

# ---- SALES CENTER / HANGAR (1200x800, hand-drawn) ----
begin("sales-center", 1200, 800, "maps/sales-center-flat.svg")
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
open(f"{OUT_SVG}/sales-center-flat.svg", "w").write(svg_wrap(1200, 800, flat_body(b), "SALES CENTER"))

# ---- PRISON (1200x800, hand-drawn) ----
begin("prison", 1200, 800, "maps/prison-flat.svg")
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
open(f"{OUT_SVG}/prison-flat.svg", "w").write(svg_wrap(1200, 800, flat_body(b), "PRISON"))

# retire the old hand-drawn city/desert/motel SVGs
for f in ["looty-bay.svg", "looty-bay-flat.svg", "desert.svg", "desert-flat.svg", "motel.svg", "motel-flat.svg"]:
    p = f"{OUT_SVG}/{f}"
    if os.path.exists(p):
        os.remove(p)

json.dump(markers, open(f"{OUT_DATA}/markers.json", "w"), indent=1)
json.dump(BUILDINGS, open(f"{OUT_DATA}/buildings.json", "w"))
print(f"maps written, {len(markers)} markers, {sum(len(v['buildings']) for v in BUILDINGS.values())} extruded buildings")
