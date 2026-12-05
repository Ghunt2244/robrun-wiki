#!/usr/bin/env python3
"""Build final site data JSON from parsed wiki research + curated content."""
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from parse import parse_weapons, parse_categories, split_docs, read, slugify

OUT = os.path.expanduser("~/robrun-wiki/public/data")
os.makedirs(OUT, exist_ok=True)

def dump(name, obj):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=1)
    print(f"wrote {name}: {len(obj) if hasattr(obj,'__len__') else '?'} entries")

weapons = parse_weapons()
cats = parse_categories()

# ---------- items.json (unified database) ----------
CATLABEL = {"valuables": "Valuables", "cargo": "Cargo", "tools": "Keys/Tools", "keys": "Keys/Tools",
            "armor": "Armor", "grenades": "Weapons", "medicine": "Medicine", "ammo": "Ammo", "vehicles": "Vehicles"}
items = []
for cat, arr in cats.items():
    if cat == "locations": continue
    for it in arr:
        items.append({
            "id": it["id"], "name": it["name"], "slug": it["id"],
            "category": CATLABEL.get(cat, cat.title()), "subcategory": cat,
            "rarity": it.get("rarity"), "weight": None, "stackSize": None,
            "sellPrice": it.get("price"), "fencePrice": None, "desertPrice": None,
            "stats": {}, "barterRecipe": [], "evidence": "confirmed",
        })
for w in weapons:
    items.append({
        "id": "w-" + w["id"], "name": w["name"], "slug": "w-" + w["id"],
        "category": "Weapons", "subcategory": (w["mk1"].get("class") or "Weapon"),
        "rarity": w["rarity"], "weight": None, "stackSize": 1,
        "sellPrice": None, "fencePrice": None,
        "desertPrice": None,
        "buyPrice": w["mk1"].get("blackMarketPrice"),
        "stats": w["mk1"], "tiers": w["shipmentTiers"],
        "description": w["description"], "acquisition": w["acquisition"],
        "barterRecipe": [], "evidence": "confirmed",
    })
dump("items.json", items)
dump("weapons.json", weapons)

# ---------- armor ----------
dump("armor.json", cats["armor"])

# ---------- heists ----------
heist_docs = split_docs(read("heist-details.txt"))
heists = []
for d in heist_docs:
    h = {}
    m = re.search(r"^# (.+)$", d, re.M)
    if not m: continue
    h["name"] = m.group(1).strip()
    h["id"] = slugify(h["name"])
    m = re.search(r"District: ([^#\n]+)", d)
    h["district"] = m.group(1).strip() if m else None
    m = re.search(r"(Small business|Large business|House|Cottage|Mansion)", d)
    h["size"] = m.group(1) if m else None
    m = re.search(r"## Description\n\nNote on this section: Description\n\n(.+?)\n\n", d, re.S)
    h["description"] = " ".join(m.group(1).split()) if m else ""
    m = re.search(r"##### How to rob it\n\n(.+?)\n\n", d, re.S)
    h["howTo"] = " ".join(m.group(1).split()) if m else None
    m = re.search(r"Special job: (.+)", d)
    h["specialJob"] = m.group(1).strip() if m else None
    tools = re.findall(r"^([A-Z][A-Za-z ]+)\n\n(.+?)\n\n", d, re.M)
    h["evidence"] = "confirmed"
    heists.append(h)
# spec-featured targets with no verified detail page yet
heists.append({"name": "Grand Hotel (Lambo Heist)", "id": "grand-hotel", "district": None,
               "size": "Large business", "description": "Named by the developers and the community as a major hotel heist (the 'Lambo Heist'). No verified walkthrough or loot table yet.",
               "howTo": None, "specialJob": None, "evidence": "reported"})
heists.append({"name": "Police Evidence Vault", "id": "police-evidence-vault", "district": None,
               "size": None, "description": "Police armories and evidence storage are listed as robbery targets in developer posts. Exact location, entry tools and payout are not verified yet.",
               "howTo": None, "specialJob": None, "evidence": "reported"})
dump("heists.json", heists)

# ---------- patch notes ----------
news = read("news.txt")
notes = []
for m in re.finditer(r"### (.+?)\n\n([A-Z][a-z]{2} \d{1,2}, \d{4})\n\n(.+?)(?=\n\n- |\n\n### |\Z)", news, re.S):
    title, date, snippet = m.groups()
    kind = "Patch notes" if "patch" in title.lower() or "update" in title.lower() or "restart" in title.lower() else "Announcement"
    notes.append({"title": title.strip(), "date": date.strip(),
                  "kind": kind, "snippet": " ".join(snippet.split())[:400]})
dump("patchnotes.json", notes)

# ---------- districts ----------
districts = [
    {"id": "highlands", "name": "Highlands", "tier": None, "note": "Central district. The clan holding Highlands provides the Shadow Governor, who taxes all other clans."},
    {"id": "rustvale", "name": "Rustvale", "tier": None, "note": None},
    {"id": "fairfield", "name": "Fairfield", "tier": None, "note": None},
    {"id": "dustbowl", "name": "Dustbowl", "tier": None, "note": None},
    {"id": "redstone", "name": "Redstone", "tier": None, "note": None},
    {"id": "loneford", "name": "Loneford", "tier": None, "note": None},
    {"id": "cascadas", "name": "Cascadas", "tier": None, "note": None},
    {"id": "fallrock", "name": "Fallrock", "tier": None, "note": None},
    {"id": "rivertown", "name": "Rivertown", "tier": None, "note": None},
    {"id": "el-peso", "name": "El Peso", "tier": None, "note": None},
]
dump("districts.json", districts)

# ---------- guides (from mechanics pages) ----------
mech = read("mechanics.txt")
guides = []
for d in split_docs(mech):
    g = {}
    m = re.search(r"^# (.+)$", d, re.M)
    if not m: continue
    g["title"] = m.group(1).strip()
    g["id"] = slugify(g["title"])
    m = re.search(r"## Description\n\nNote on this section: Description\n\n(.+?)\n\n## ", d, re.S)
    if not m:
        m = re.search(r"## Description\n\nNote on this section: Description\n\n(.+)$", d, re.S)
    body = m.group(1).strip() if m else ""
    body = re.sub(r"Note on this section:[^\n]*\n", "", body)
    g["body"] = body
    m = re.search(r"Rules\n\n((?:- .+\n?)+)", d)
    g["rules"] = [l.strip("- ").strip() for l in m.group(1).splitlines()] if m else []
    m = re.search(r"## Not known yet\n\nThese values lack a proof[^\n]*\n\n((?:- .+\n?)+)", d)
    g["unknown"] = [l.strip("- ").strip() for l in m.group(1).splitlines()] if m else []
    guides.append(g)
dump("guides.json", guides)

# ---------- meta ----------
dump("meta.json", {
    "gameVersion": "0.7.0.4005", "gameStage": "Early Access",
    "launchDate": "2026-11-04", "wipeCycleDays": 7,
    "lastPatchDate": "2026-12-04",
    "counts": {"items": len(items), "weapons": len(weapons),
               "valuables": len(cats["valuables"]), "heists": len(heists)},
    "sources": ["hub.robrun.de wiki (evidence-labelled, verified in game 0.7.0.4005)",
                "Steam news feed for ROB RUN (app 4262460)"],
})
print("done")
