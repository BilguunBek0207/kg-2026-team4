"""Team 4 - Phase 5: apply the entity-matching decisions to the Karma input files.

- merge: the matched entity is removed; every link to it is redirected to the kept entity
  (one URI per real-world entity); its identifier is recorded in matched_ids.csv.
- link to add: the attraction gets has_isSituatedAt -> the geographic feature (if it has none yet).
Run after build_phase5_data.py and entity_matching.py.
"""
import csv
from pathlib import Path

P5 = Path(__file__).resolve().parents[1]
KG = P5 / "Team4_Phase5_KG"
KIN = KG / "karma_input"
RES = "https://w3id.org/kge-mn/tourism/resource/"

dec = list(csv.DictReader(open(KG / "entity_matching" / "entity_matching.csv", encoding="utf-8")))
merge = {RES + d["matched"]: RES + d["kept"] for d in dec
         if d["decision"].startswith("merge") or d["decision"] == "same entity"}
links = {RES + d["kept"]: RES + d["matched"] for d in dec if d["decision"].endswith("(link to add)")}

removed = linked = redirected = 0
for f in sorted(KIN.glob("*.csv")):
    rows = list(csv.reader(open(f, encoding="utf-8")))
    head, body = rows[0], rows[1:]
    sit = next((i for i, h in enumerate(head) if h.startswith("has_isSituatedAt")), None)
    out = []
    for r in body:
        if r[0] in merge:
            removed += 1
            continue
        for i, h in enumerate(head):
            if h.endswith("_uri") and r[i] in merge:
                r[i] = merge[r[i]]
                redirected += 1
        if sit is not None and r[0] in links and not r[sit]:
            r[sit] = links[r[0]]
            linked += 1
        out.append(r)
    with open(f, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(out)
with open(KG / "entity_matching" / "matched_ids.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["removed_uri", "kept_uri"])
    w.writerows(sorted(merge.items()))
total = sum(sum(1 for _ in open(f, encoding="utf-8")) - 1 for f in KIN.glob("*.csv"))
print(f"merged (removed) {removed}, links redirected {redirected}, has_isSituatedAt added {linked}; entities now {total}")
