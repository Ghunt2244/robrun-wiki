#!/usr/bin/env python3
"""Maps + markers for the ROB RUN Field Manual.

City, desert and motel maps use real game geometry (robrun.info atlas).
Prison and Sales Center use ORIGINAL schematic backgrounds drawn in the game's
real coordinate spaces, with real pin positions from robrunwiki.net's map data
(the game's map stills are Kefir copyright with no documented reuse license, so
they are not hosted here; the source map is linked from the map page).
robrunwiki.net pins also supply parking terminals, fence vans and cargo
exchanges (calibrated onto the datamined city geometry, ~24px mean error).
City exits confirmed against unofficialrobrun.com: only 2 bridge exits exist."""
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

# The city has exactly TWO exits (unofficialrobrun.com exit list; robrun.space + robrun-game.com guides):
# the west bridge out of Sunny Beach and the east bridge out of Downtown. Both verified against the
# real map geometry (only two road crossings over water match "240m from Strip Club" / "240m from Gun Shop: East").
EXIT_NOTE = ("One of only 2 city exits. Cross the bridge exit zone to leave Looty Bay and end Criminal status; "
             "the visit timer ('Leave the city before the feds arrive') costs a Criminal their carried gear at zero. "
             "Police can temporarily roadblock bridges.")
mark("exit-sunny-beach", "looty-bay", "vendor", "exfil", "Exit · Sunny Beach (west bridge)", 220, 2490,
     notes=EXIT_NOTE, confidence="confirmed-location")
mark("exit-downtown", "looty-bay", "vendor", "exfil", "Exit · Downtown (east bridge)", 3990, 2455,
     notes=EXIT_NOTE, confidence="confirmed-location")

# ---- services & logistics: parking terminals, fence vans, cargo exchanges, hospital ----
# Positions from robrunwiki.net's pin set, calibrated onto the datamined geometry (X=3.1159x+9.1, Y=3.092y+161.3).
mark("hospital", "looty-bay", "vendor", "hospital", "Hospital", 2234, 2270,
     notes="Parkside. The city hospital.", confidence="confirmed-location")
FENCES = [("fence-loraine-hills", "Fence Van · Loraine Hills beach", 1813, 857),
          ("fence-dt-underpass", "Fence Van · Downtown underpass", 3324, 1571),
          ("fence-dt-south", "Fence Van · south Downtown", 3144, 2375),
          ("fence-sb-pier", "Fence Van · Sunny Beach pier", 1249, 2848)]
for fid, t, x, y in FENCES:
    mark(fid, "looty-bay", "vendor", "fence", t, x, y,
         notes="Mobile fence: buys stolen goods in the field. Vans can move between wipes.",
         confidence="confirmed-location")
CARGO = [("cargo-liquor-sb", "Cargo Exchange · Sunny Beach", 969, 2125),
         ("cargo-sb-pier", "Cargo Exchange · Sunny Beach pier", 1240, 2854),
         ("cargo-lh-beach", "Cargo Exchange · Loraine Hills beach", 1819, 854),
         ("cargo-dt-south", "Cargo Exchange · south Downtown", 3147, 2372),
         ("cargo-dt-underpass", "Cargo Exchange · Downtown underpass", 3312, 1565),
         ("cargo-downtown", "Cargo Exchange · Downtown", 3468, 1782)]
for cid, t, x, y in CARGO:
    mark(cid, "looty-bay", "vendor", "cargo", t, x, y,
         notes="Valuable Cargo event exchange point. Drawing a weapon drops carried cargo.",
         confidence="confirmed-location")
PARKING = [("parking-strip-club", "Strip Club", 679, 2233), ("parking-sb-1", "Sunny Beach 1", 744, 1522),
           ("parking-liquor-sb-1", "Liquor Store: Sunny Beach 1", 959, 1973),
           ("parking-liquor-sb-2", "Liquor Store: Sunny Beach 2", 1040, 2131),
           ("parking-sb-pier", "Fence Van: Sunny Beach pier", 1277, 2787),
           ("parking-hotel-sb", "Hotel: south Sunny Beach (east)", 1308, 2422),
           ("parking-sb-2", "Sunny Beach 2", 1458, 1380),
           ("parking-lh-house-ne", "Loraine Hills house (north-east)", 1536, 702),
           ("parking-police-1", "Police Station 1", 1773, 2224), ("parking-parkside-1", "Parkside 1", 1801, 1754),
           ("parking-parkside-2", "Parkside 2", 1913, 1899), ("parking-police-2", "Police Station 2", 1953, 2375),
           ("parking-gallery", "Art Gallery", 2087, 2607), ("parking-hospital", "Hospital", 2181, 2412),
           ("parking-gas", "Gas Station", 2907, 2054), ("parking-downtown", "Downtown", 2913, 1129),
           ("parking-jewelry-dt", "Jewelry Store: Downtown", 3122, 2180),
           ("parking-equipment-dt", "Equipment Store: Downtown", 3259, 2693),
           ("parking-dt-underpass", "Fence Van: Downtown underpass", 3399, 1763),
           ("parking-liquor-ne-dt", "Liquor Store: north-east Downtown", 3642, 1525),
           ("parking-liquor-dt", "Liquor Store: Downtown", 3732, 2029)]
for pid, near, x, y in PARKING:
    mark(pid, "looty-bay", "vendor", "parking", f"Parking Terminal · {near}", x, y,
         notes="Rent a parking spot for your car. Rentals can't be upgraded; a house garage is the upgrade path.",
         confidence="confirmed-location")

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
    note = f"Level {lvl} district. This district has its own Sales Center; only its plot tenants can sell there."
    if did == "highlands":
        note += " Central district: the clan holding Highlands provides the Shadow Governor, who taxes all other clans."
    else:
        note += " Plot costs and tax rates unverified — check in game."
    mark(f"district-{did}", "desert", "territory", "district", f"{name} District (L{lvl})", x, y,
         notes=note, confidence="confirmed-location")
# Real realm positions from the robrun.info atlas (same 2694x1984 space)
mark("city-looty-bay", "desert", "territory", "city", "Looty Bay (city)", 2260, 1492,
     notes="The city for heists, deals, armored raids and murders. East coast, two bridge exits.", confidence="confirmed-location")
mark("place-prison", "desert", "territory", "prison", "Prison", 403, 792,
     notes="Northwest desert. Surrender to Feds and weekly-wipe sentencing send you here; the prison escape is the tutorial.",
     confidence="confirmed-location")
mark("place-motel", "desert", "territory", "motel", "Lenny's Motel (hub)", 590, 1259,
     notes="Your hub: Lenny's shop, shipments, unlock tree and the Barter dealer's secret door.",
     confidence="confirmed-location")

# ================= LENNY'S MOTEL (real floor plan, 2048x1205) =================
MW, MH = 2048, 1205
BUILDINGS["motel"] = {"w": MW, "h": MH, "img": "maps/motel.webp", "buildings": []}
mark("motel-lenny", "motel", "vendor", "npc", "Lenny (Trader at the counter)", 971, 483,
     notes="Tutorial, shipments and unlock tree.", confidence="confirmed-location")
mark("motel-barter", "motel", "vendor", "barter", "Secret Door (Barter Dealer)", 1379, 711,
     notes="Trade finds for tools — e.g. Glass Cutter for 3 full Code Tablets; armory ID Card for Evidence.", confidence="confirmed-location")
mark("motel-entrance", "motel", "vendor", "exfil", "Main Entrance", 1042, 920,
     notes="Motel main entrance.", confidence="confirmed-location")

# ================= Interior maps (real stills via robrunwiki.net) =================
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

def svg_wrap(w, h, body, name, caption="HAND-DRAWN (NO PUBLIC LAYOUT)"):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' viewBox='0 0 {w} {h}'>"
            f"<rect width='{w}' height='{h}' fill='{INK}'/>{grid(w,h)}{body}"
            f"<text x='{w-24}' y='{h-24}' fill='#374151' font-size='18' text-anchor='end' font-family='ui-monospace,monospace'>ROB RUN // {name} — {caption}</text>"
            f"</svg>")

def schematic(w, h):
    """Original schematic backdrop: grid, double border, crosshair ticks. No invented geometry -
    the pins carry the real positions, the backdrop deliberately shows no room layout."""
    parts = [f"<rect x='24' y='24' width='{w-48}' height='{h-48}' fill='none' stroke='{EDGE}' stroke-width='2'/>",
             f"<rect x='36' y='36' width='{w-72}' height='{h-72}' fill='none' stroke='{GRID}' stroke-width='1'/>",
             f"<line x1='{w/2}' y1='24' x2='{w/2}' y2='44' stroke='{EDGE}' stroke-width='2'/>",
             f"<line x1='{w/2}' y1='{h-44}' x2='{w/2}' y2='{h-24}' stroke='{EDGE}' stroke-width='2'/>",
             f"<line x1='24' y1='{h/2}' x2='44' y2='{h/2}' stroke='{EDGE}' stroke-width='2'/>",
             f"<line x1='{w-44}' y1='{h/2}' x2='{w-24}' y2='{h/2}' stroke='{EDGE}' stroke-width='2'/>"]
    return "".join(parts)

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

# ---- SALES CENTER (original schematic, 1000x1000; real pin positions via robrunwiki.net) ----
# The Sales Center is a desert airstrip/hangar compound; each district has one.
# No documented reuse basis for the game's map stills (Kefir ToS: no copying without written consent),
# so the background is our own schematic in the game's real coordinate space; pins keep the real positions.
begin("sales-center", 1000, 1000, "maps/sales-center.svg")
mark("sc-buyer", "sales-center", "vendor", "sell", "Buyer", 544, 518,
     notes="Sells your stolen goods. Only tenants of the district can sell at its Sales Center; sale bonus scales with district level. "
           "Vendor tier equals your plot's district level: I without a plot, II at level 2, III at level 3.",
     confidence="confirmed-location")
mark("sc-cargo", "sales-center", "vendor", "cargo", "Cargo Exchange", 547, 518,
     notes="Exchange point for Valuable Cargo.", confidence="confirmed-location")
mark("sc-middle-man", "sales-center", "vendor", "npc", "Middle Man", 550, 538,
     notes="Sales Center NPC.", confidence="confirmed-location")
mark("sc-informant", "sales-center", "vendor", "npc", "Informant", 518, 483,
     notes="Sells intel.", confidence="confirmed-location")
mark("sc-utility", "sales-center", "loot", "poi", "Utility Room", 572, 500, confidence="confirmed-location")
mark("sc-radio", "sales-center", "loot", "poi", "Radio", 512, 556,
     notes="Radio intel point.", confidence="confirmed-location")
mark("sc-heli", "sales-center", "loot", "spawn", "Helicopter Spawn", 579, 490,
     notes="Helicopters spawn on the airstrip apron.", confidence="confirmed-location")
for i, (x, y) in enumerate([(908, 469), (354, 117), (530, 513), (193, 925)]):
    mark(f"sc-vehicle-{i+1}", "sales-center", "loot", "spawn", f"Vehicle Spawn #{i+1}", x, y,
         notes="Better cars need a higher-level district.", confidence="confirmed-location")
for i, (x, y) in enumerate([(489, 504), (587, 517)]):
    mark(f"sc-trash-{i+1}", "sales-center", "loot", "trash", f"Trash Bin #{i+1}", x, y,
         notes="Searchable.", confidence="confirmed-location")
for i, (x, y) in enumerate([(470, 337), (780, 766)]):
    mark(f"sc-treasure-{i+1}", "sales-center", "loot", "treasure", f"Treasure #{i+1}", x, y,
         notes="Treasure spot on the compound.", confidence="confirmed-location")
for i, (x, y) in enumerate([(545, 460), (535, 539), (571, 517), (538, 527), (528, 470), (583, 518)]):
    mark(f"sc-door-{i+1}", "sales-center", "loot", "door", f"Door #{i+1}", x, y,
         notes="Door on the main building; some doors are locked.", confidence="confirmed-location")
open(f"{OUT_SVG}/sales-center.svg", "w").write(svg_wrap(1000, 1000, schematic(1000, 1000), "SALES CENTER",
    "ORIGINAL SCHEMATIC · REAL PIN POSITIONS VIA ROBRUNWIKI.NET"))

# ---- PRISON (original schematic, 900x700; real pin positions via robrunwiki.net) ----
begin("prison", 900, 700, "maps/prison.svg")
mark("prison-tattoo", "prison", "vendor", "npc", "Tattoo Artist", 542, 355,
     notes="Prison NPC.", confidence="confirmed-location")
mark("prison-taskboard", "prison", "vendor", "service", "Task Board", 548, 165,
     notes="Prison jobs board.", confidence="confirmed-location")
mark("prison-phone", "prison", "vendor", "service", "Phone", 365, 140, confidence="confirmed-location")
mark("prison-mailbox", "prison", "vendor", "service", "Mailbox", 507, 144, confidence="confirmed-location")
mark("prison-yard", "prison", "territory", "area", "Yard", 433, 136, confidence="confirmed-location")
mark("prison-gym", "prison", "territory", "area", "Gym", 433, 614, confidence="confirmed-location")
mark("prison-west-block", "prison", "territory", "area", "West Block", 318, 524,
     notes="Cell block.", confidence="confirmed-location")
for pid, t, x, y in [("prison-execution", "Execution", 372, 559), ("prison-prank", "Prank", 310, 404), ("prison-spit", "Spit", 443, 251)]:
    mark(pid, "prison", "loot", "interaction", t, x, y,
         notes="In-game interaction point (named as-is in the game).", confidence="confirmed-location")
open(f"{OUT_SVG}/prison.svg", "w").write(svg_wrap(900, 700, schematic(900, 700), "PRISON",
    "ORIGINAL SCHEMATIC · REAL PIN POSITIONS VIA ROBRUNWIKI.NET"))

# retire the old hand-drawn SVGs and the copied game stills (no documented reuse basis)
for f in ["looty-bay.svg", "looty-bay-flat.svg", "desert.svg", "desert-flat.svg", "motel.svg", "motel-flat.svg",
          "prison-flat.svg", "sales-center-flat.svg", "prison.webp", "sales-center.webp"]:
    p = f"{OUT_SVG}/{f}"
    if os.path.exists(p):
        os.remove(p)

json.dump(markers, open(f"{OUT_DATA}/markers.json", "w"), indent=1)
json.dump(BUILDINGS, open(f"{OUT_DATA}/buildings.json", "w"))
print(f"maps written, {len(markers)} markers, {sum(len(v['buildings']) for v in BUILDINGS.values())} extruded buildings")
