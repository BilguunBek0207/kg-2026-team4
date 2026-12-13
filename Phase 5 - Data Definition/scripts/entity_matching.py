"""Team 4 - Phase 5: entity matching and entity identification report on the aligned datasets v1.0.

Checks
  1. Identifier: has_identifier is unique over all ETypes (it becomes the URI).
  2. Identifying sets (when no identifier is shared between sources):
       located ETypes   IS = {EType, normalised name, soum (has_isLocatedIn)}
       ActivityOffer    IS = {offeredBy, ofActivity, season}      (ER primary key)
       RouteStop        IS = {isStopOf, stopOrder}                (ER primary key)
     Groups with more than one entity are candidate duplicates.
  3. External identifier: two entities with the same Wikidata QID are the same real-world entity.
  4. Cross-EType matching: a TouristAttraction and a GeographicFeature with the same name in the same soum
     describe the same place in two roles; they are linked with has_isSituatedAt, not merged.
Resolution (metadata, L18): keep the record from the more reliable source (team > Wikidata > OSM) and
record the others as alternative identifiers (has_sourceIdentifier). The decisions are written to
entity_matching.csv; the matching summary to entity_matching_summary.json.
"""
import csv
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

P5 = Path(__file__).resolve().parents[1]
AL = P5 / "Team4_Phase5_KG" / "aligned_v1" / "csv"
OUT = P5 / "Team4_Phase5_KG" / "entity_matching"
OUT.mkdir(parents=True, exist_ok=True)
GENERIC = r"\b(nuur|nuuriin|uul|uulyn|gol|golyn|lake|mountain|river|camp|ger|resort|hotel|lodge|guesthouse|tourist|tour|the)\b"
RANK = {"team": 0, "wikidata": 1, "natural earth": 2, "geoboundaries": 2, "osm": 3, "openstreetmap": 3}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(GENERIC, " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def col(h, prefix):
    return next((c for c in h if c.startswith(prefix)), None)


def rank(src):
    s = (src or "").lower()
    return min((v for k, v in RANK.items() if k in s), default=9)


ents = []
for f in sorted(AL.glob("*.csv")):
    et = f.stem
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    if not rows:
        continue
    h = list(rows[0])
    c = {k: col(h, p) for k, p in [("id", "has_identifier"), ("name", "has_name_GID-2@en"), ("loc", "has_isLocatedIn"),
                                    ("wd", "has_wikidataIdentifier"), ("src", "has_source_"),
                                    ("by", "has_offeredBy"), ("act", "has_ofActivity"), ("season", "has_season"),
                                    ("stopof", "has_isStopOf"), ("order", "has_stopOrder"), ("sit", "has_isSituatedAt"),
                                    ("lat", "has_latitude"), ("lon", "has_longitude")]}
    for r in rows:
        ents.append({"etype": et, **{k: (r.get(v, "") if v else "") for k, v in c.items()}})

report, decisions = {"entities": len(ents)}, []

# 1. identifiers
ids = defaultdict(list)
for e in ents:
    ids[e["id"]].append(e["etype"])
dup_ids = {k: v for k, v in ids.items() if len(v) > 1}
report["identifier unique"] = not dup_ids
report["duplicate identifiers"] = len(dup_ids)

# 2. identifying sets
groups = defaultdict(list)
for e in ents:
    if e["by"]:
        key = ("ActivityOffer", e["by"], e["act"], e["season"])
    elif e["stopof"]:
        key = ("RouteStop", e["stopof"], e["order"])
    elif e["name"] and e["loc"]:
        key = (e["etype"], norm(e["name"]), e["loc"])
    else:
        continue
    if key[-2] or key[0] in ("ActivityOffer", "RouteStop"):
        groups[key].append(e)
import math


def km(a, b):
    try:
        la1, lo1, la2, lo2 = map(float, (a["lat"], a["lon"], b["lat"], b["lon"]))
    except ValueError:
        return None
    p = math.pi / 180
    h = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def radius(et):
    """Phase 2 merge radius: chains share names, so services and lodging must be very close."""
    b = et.split("_")[0]
    if b in {"Shop", "Restaurant", "MedicalPoint", "FuelStation", "TouristCamp", "Hotel", "Guesthouse", "Hostel",
             "Resort", "Lodge", "Homestay", "Airport", "BusStation", "TransportHub"}:
        return 0.15
    if b == "TouristAttraction":
        return 5
    return 15


cand = {}
for k, g in groups.items():
    if len(g) < 2 or k[0] in ("ActivityOffer", "RouteStop"):
        if len(g) > 1:
            cand[k] = g
        continue
    # identifying set = {EType, normalised name, soum, position within the radius}
    left = list(g)
    while left:
        seed, rest = left[0], left[1:]
        near = [e for e in rest if (d := km(seed, e)) is not None and d <= radius(k[0])]
        if near:
            cand[k + (seed["id"],)] = [seed] + near
        left = [e for e in rest if e not in near]
# generic labels are not identifying: many different objects carry them (border cairns, chain fuel stations)
GENERIC_NAMES = {"khiliinovoo", "ovoo", "mt", "fuelstation", "shts", "petrovis", "shatakhuuntugeekhstants",
                 "stupa", "suvarga", "temple", "khiid", "sum", "muzei", "museum", "cave", "agui", "tseg", "monument",
                 "khoshoo", "khoshuu", "statue"}


def generic(name):
    n = norm(name)
    return len(n) <= 3 or n in GENERIC_NAMES or any(n.startswith(g) for g in ("fuelstation", "khiliinovoo"))


for k, g in cand.items():
    g = sorted(g, key=lambda e: (rank(e["src"]), e["id"]))
    for e in g[1:]:
        d = km(g[0], e)
        # a generic name is identifying only together with (almost) the same position:
        # OSM often has one object twice, as a node and as an area
        merge = k[0] in ("ActivityOffer", "RouteStop") or not generic(g[0]["name"]) or (d is not None and d <= 0.15)
        decisions.append({"check": "identifying set {EType, name, soum, position}", "etype": k[0], "kept": g[0]["id"],
                          "kept_name": g[0]["name"], "kept_source": g[0]["src"], "matched": e["id"],
                          "matched_name": e["name"], "matched_source": e["src"],
                          "distance_km": "" if d is None else round(d, 3),
                          "decision": "merge: same entity, keep the more reliable source" if merge
                          else "keep both: generic name, different position"})
report["identifying-set groups with >1 entity"] = len(cand)
report["entities matched by identifying set"] = sum(len(v) - 1 for v in cand.values())

# 3. Wikidata QID
wd = defaultdict(list)
for e in ents:
    if e["wd"]:
        wd[e["wd"]].append(e)
wd_dup = {k: v for k, v in wd.items() if len(v) > 1}
for q, g in wd_dup.items():
    same_type = len({e["etype"] for e in g}) == 1
    g = sorted(g, key=lambda e: (rank(e["src"]), e["id"]))
    for e in g[1:]:
        decisions.append({"check": "same Wikidata QID " + q, "etype": g[0]["etype"] + ("" if same_type else " / " + e["etype"]),
                          "kept": g[0]["id"], "kept_name": g[0]["name"], "kept_source": g[0]["src"],
                          "matched": e["id"], "matched_name": e["name"], "matched_source": e["src"],
                          "decision": "same entity" if same_type else "same place in two roles: link, do not merge"})
report["entities with a Wikidata QID"] = sum(1 for e in ents if e["wd"])
report["QIDs shared by >1 entity"] = len(wd_dup)

# 4. TouristAttraction <-> GeographicFeature in the same soum with the same name
GEO = {"Lake", "River", "Mountain", "MountainRange", "MountainPass", "Spring", "Valley", "Wetland", "SandDunes",
       "Waterfall", "Volcano", "Cave", "Glacier", "Desert", "Plateau"}
geo = defaultdict(list)
for e in ents:
    if e["etype"].split("_")[0] in GEO and e["name"]:
        geo[(norm(e["name"]), e["loc"])].append(e)
cross, linked = 0, 0
for e in ents:
    if e["etype"].startswith("TouristAttraction") and e["name"]:
        for g in geo.get((norm(e["name"]), e["loc"]), []):
            cross += 1
            linked += e["sit"] == g["id"]
            decisions.append({"check": "attraction = feature (name, soum)", "etype": "TouristAttraction / " + g["etype"],
                              "kept": e["id"], "kept_name": e["name"], "kept_source": e["src"], "matched": g["id"],
                              "matched_name": g["name"], "matched_source": g["src"],
                              "decision": "two roles of one place: has_isSituatedAt" + (" (already linked)" if e["sit"] == g["id"] else " (link to add)")})
report["attraction-feature pairs (same name and soum)"] = cross
report["of which already linked by has_isSituatedAt"] = linked

with open(OUT / "entity_matching.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, restval="", fieldnames=["check", "etype", "kept", "kept_name", "kept_source", "matched", "matched_name", "distance_km",
                                      "matched_source", "decision"])
    w.writeheader()
    w.writerows(decisions)
(OUT / "entity_matching_summary.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report, indent=1))
print("decisions:", len(decisions))
for d in decisions[:12]:
    print(" ", d["check"][:28], "|", d["kept_name"], "(", d["kept_source"][:20], ") <-", d["matched_name"], "(", d["matched_source"][:20], ")")
