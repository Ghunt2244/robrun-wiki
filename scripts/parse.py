#!/usr/bin/env python3
"""Parse hub.robrun.de wiki captures into ROB RUN Field Manual data JSON."""
import json, re, os, unicodedata

WIKI = "/tmp/wiki"
OUT = os.path.expanduser("~/robrun-wiki/public/data")
os.makedirs(OUT, exist_ok=True)

RARITY = {"grau": "common", "gruen": "uncommon", "lila": "epic", "gold": "legendary", "rot": "exotic",
          "grey": "common", "green": "uncommon", "purple": "epic", "red": "exotic"}

def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s

def split_docs(text):
    docs, cur = [], None
    for line in text.splitlines():
        m = re.match(r"^\[(\d+)\] ", line)
        if m:
            if cur: docs.append("\n".join(cur))
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur: docs.append("\n".join(cur))
    return docs

def read(name):
    with open(os.path.join(WIKI, name)) as f:
        return f.read()

# ---------------- weapons ----------------
def parse_weapons():
    docs = []
    for f in ["w0.txt", "w1.txt", "w2.txt", "w3.txt", "w4.txt"]:
        docs += split_docs(read(f))
    weapons = []
    for d in docs:
        w = {}
        m = re.search(r"^# (.+)$", d, re.M)
        if not m: continue
        w["name"] = m.group(1).strip()
        w["id"] = slugify(w["name"])
        m = re.search(r"Rarity (Grey|Green|Purple|Gold|Red)", d)
        w["rarity"] = RARITY.get(m.group(1).lower(), None) if m else None
        m = re.search(r"As of: (Early Access [\d.]+)", d)
        w["gameVersion"] = m.group(1) if m else None
        m = re.search(r"There are (\d+) versions", d)
        w["tiers"] = int(m.group(1)) if m else 1
        m = re.search(r"## Description\n\nNote on this section: Description\n\n(.+?)\n", d, re.S)
        w["description"] = m.group(1).strip() if m else ""
        acq = []
        m = re.search(r"## Acquisition\n\nNote on this section: Acquisition\n\n(.+?)\n\n", d, re.S)
        if m:
            acq = [l.strip("- ").strip() for l in m.group(1).strip().splitlines() if l.strip()]
        w["acquisition"] = acq
        mks = []
        for row in re.findall(r"^\| ([A-Z0-9].+?) \| (Free|\$[\d,]+) \| \$([\d,]+) \|(?:(\d+) years \|)?", d, re.M):
            label, unlock, price, prison = row
            mks.append({"tier": label.strip(),
                        "unlock": 0 if unlock == "Free" else int(unlock.replace(",", "").lstrip("$")),
                        "price": int(price.replace(",", "")),
                        "prisonYears": int(prison) if prison else None})
        w["shipmentTiers"] = mks
        m = re.search(r"Shots per minute \| ([\d.]+)", d)
        w["rpm"] = float(m.group(1)) if m else None
        fs = {}
        m = re.search(r"## Fact sheet(?: MK1)?\n\n(.+)$", d, re.S)
        block = m.group(1) if m else ""
        def field(label):
            mm = re.search(re.escape(label) + r"\n\n([^\n]+)", block)
            if not mm: return None
            v = re.sub(r"\s*Note on this section:.*$", "", mm.group(1)).strip()
            return v
        fs["class"] = field("Weapon class")
        bh = field("Body/head damage")
        if bh:
            mm = re.match(r"\((\d+)/(\d+)\)x(\d+)", bh)
            if mm:
                fs["bodyDamage"], fs["headDamage"], fs["pellets"] = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
            else:
                mm = re.match(r"(\d+)/(\d+)", bh)
                if mm: fs["bodyDamage"], fs["headDamage"] = int(mm.group(1)), int(mm.group(2))
        fr = field("Fire rate")
        if fr: fs["fireRate"] = float(re.match(r"([\d.]+)", fr).group(1))
        fs["firingMode"] = field("Firing mode")
        mag = field("Magazine size")
        if mag: fs["magazine"] = int(mag)
        rl = field("Reload time")
        if rl: fs["reloadSec"] = float(re.match(r"([\d.]+)", rl).group(1))
        fd = field("Full damage to")
        if fd: fs["fullDamageToM"] = int(re.match(r"(\d+)", fd).group(1))
        rg = field("Range")
        if rg: fs["rangeM"] = int(re.match(r"(\d+)", rg).group(1))
        dbr = field("Damage by range")
        if dbr:
            parts = re.findall(r"(\d+) (up to|at|from) (\d+) m", dbr)
            fs["damageByRange"] = [{"damage": int(a), "mode": b, "m": int(c)} for a, b, c in parts]
        bp = field("Base price (Black Market)")
        if bp:
            mm = re.search(r"\$([\d,]+)", bp)
            if mm: fs["blackMarketPrice"] = int(mm.group(1).replace(",", ""))
        am = field("Ammo")
        if am:
            mm = re.search(r"\) ?([A-Za-z].+)$", am)
            fs["ammo"] = (mm.group(1) if mm else am).strip()
        w["mk1"] = fs
        nk = re.search(r"## Not known yet\n\nThese values lack a proof[^\n]*\n\n((?:- .+\n?)+)", d)
        w["unknownFields"] = [l.strip("- ").strip() for l in nk.group(1).splitlines()] if nk else []
        weapons.append(w)
    return weapons

# ---------------- category list pages ----------------
def parse_category(doc):
    items = []
    lines = doc.splitlines()
    for i, line in enumerate(lines):
        m = re.search(r"uploads%2Fwiki%2F[^&]*%2F([a-z0-9-]+)\.webp.*?(\$[\d,]+)?\s*$", line)
        if not m: continue
        fname, price = m.group(1), m.group(2)
        name = None
        for j in range(i + 1, min(i + 4, len(lines))):
            t = lines[j].strip()
            if not t: continue
            if t.startswith("Confirmed") or t.startswith("Reported"): break
            name = t; break
        if not name: continue
        rarity = None
        for suf, r in RARITY.items():
            if "-" + suf + "-" in fname:
                rarity = r; break
        items.append({"name": name, "id": slugify(name), "rarity": rarity,
                      "price": int(price.replace(",", "").lstrip("$")) if price else None,
                      "iconFile": fname})
    seen, out = set(), []
    for it in items:
        if it["id"] in seen: continue
        seen.add(it["id"]); out.append(it)
    return out

def parse_locations(doc):
    rows = []
    for m in re.finditer(r"^\| ([A-Z][^|]+?) \| ([^|]+?) \| (\w+) \| ([^|]+?) \|", doc, re.M):
        name_desc, ltype, evidence, changed = m.groups()
        parts = name_desc.strip().split(" ", 1)
        rows.append({"name": name_desc.strip(), "type": ltype.strip(), "evidence": evidence.strip()})
    return rows

def parse_categories():
    cats = {}
    docs1 = split_docs(read("cats1.txt"))
    docs2 = split_docs(read("cats2.txt"))
    cats["valuables"] = parse_category(docs1[0])
    for extra in ["val2.txt", "val3.txt", "val4.txt"]:
        for doc in split_docs(read(extra)):
            if "/valuables" in doc.splitlines()[0] or "Valuables" in doc.splitlines()[0]:
                cats["valuables"] += parse_category(doc)
            elif "/tools" in doc.splitlines()[0]:
                cats.setdefault("tools_extra", []).extend(parse_category(doc))
            elif "/keys" in doc.splitlines()[0]:
                cats.setdefault("keys_extra", []).extend(parse_category(doc))
    cats["vehicles"] = parse_category(docs1[1])
    cats["locations"] = parse_locations(docs1[2])
    cats["tools"] = parse_category(docs1[3]) + cats.pop("tools_extra", [])
    cats["keys"] = parse_category(docs1[4]) + cats.pop("keys_extra", [])
    cats["cargo"] = parse_category(docs2[0]) + parse_category(split_docs(read("cargo2.txt"))[0])
    for name, doc in zip(["armor", "grenades", "medicine", "ammo"], docs2[1:]):
        cats[name] = parse_category(doc)
    # dedupe each list
    for k, v in cats.items():
        if isinstance(v, list) and v and "id" in v[0]:
            seen, out = set(), []
            for it in v:
                if it["id"] in seen: continue
                seen.add(it["id"]); out.append(it)
            cats[k] = out
    return cats

if __name__ == "__main__":
    weapons = parse_weapons()
    print(f"weapons: {len(weapons)}")
    for w in weapons:
        print(" ", w["name"], w["rarity"], "mk1:", w["mk1"].get("bodyDamage"), "/", w["mk1"].get("headDamage"),
              "rpm:", w.get("rpm"), "tiers:", len(w["shipmentTiers"]))
    cats = parse_categories()
    for k, v in cats.items():
        priced = sum(1 for i in v if i.get("price"))
        rar = sum(1 for i in v if i.get("rarity"))
        print(f"{k}: {len(v)} entries ({priced} priced, {rar} with rarity)")
