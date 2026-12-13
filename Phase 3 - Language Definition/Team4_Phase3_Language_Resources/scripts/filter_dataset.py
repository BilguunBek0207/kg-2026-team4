"""Phase 3 – Activity 2: dataset filtering.

Keeps only the dataset elements (ETypes, columns, controlled values, entities) that are defined
by a concept of the language resource; removes the rest and repairs references.

usage: python filter_dataset.py <standard csv dir> <out dir>
Outputs (out/filtered/):
  csv/<etype>.csv            filtered resources (same column names as the standard dataset)
  csv/<etype>.csv            + concept_id column for typed ETypes (value -> concept)
  filtering_log.csv          every removed column / row / repaired reference, with reason
  filtering_summary.csv      rows & columns before / after per EType
  concept_coverage.csv       which concepts are instantiated by the filtered data
"""
import csv, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mapping
from mapping import norm

SRC = sys.argv[1]
OUT = os.path.join(sys.argv[2], "filtered")
os.makedirs(os.path.join(OUT, "csv"), exist_ok=True)
lang = pd.read_csv(os.path.join(sys.argv[2], "language", "language_resource.csv"), dtype=str)
CID = dict(zip(lang["KG name"], lang["ConceptID"]))
KNOWN = set(lang["KG name"])

log, summary, tables = [], [], {}
def L(t, level, element, action, reason, n=1):
    log.append({"etype_file": t, "level": level, "element": element, "action": action, "reason": reason, "count": n})

for t in mapping.COLUMNS:
    p = os.path.join(SRC, t + ".csv")
    if not os.path.exists(p):
        L(t, "EType", t, "missing", "file not present in standard dataset", 0); continue
    d = pd.read_csv(p, dtype=str, keep_default_na=False)
    r0, c0 = d.shape
    # 1. EType must be a concept
    assert mapping.ETYPE[t] in KNOWN
    # 2. columns
    keep = []
    for c in d.columns:
        k = mapping.COLUMNS[t].get(c, "UNMAPPED")
        if k and k != "UNMAPPED" and k in KNOWN:
            keep.append(c)
        else:
            reason = mapping.DROP_REASON.get(c, "column has no concept in the language resource")
            L(t, "column", c, "removed", reason, int((d[c] != "").sum()))
    d = d[keep]
    # 3. controlled values -> concept; rows whose type has no concept are removed
    tc = mapping.TYPE_COL.get(t)
    if tc and tc in d:
        con = d[tc].map(lambda v: mapping.VALUES[tc].get(norm(v)))
        bad = d[con.isna()]
        for v, n in bad[tc].value_counts().items():
            L(t, "row", f"{tc}={v or '(empty)'}", "removed", "type value has no concept in the language resource", int(n))
        d = d[con.notna()].copy(); d.insert(d.columns.get_loc(tc) + 1, "type_concept_id", con[con.notna()].map(CID))
    if t == "activity":
        con = d["name"].map(lambda v: mapping.ACTIVITY.get(norm(v)))
        for v in d[con.isna()]["name"]:
            L(t, "row", f"name={v}", "removed", "activity has no concept in the language resource")
        d = d[con.notna()].copy(); d.insert(2, "activity_concept_id", con[con.notna()].map(CID))
    for col in ("activity_category", "season", "currency"):
        if col in d:
            con = d[col].map(lambda v: mapping.VALUES[col].get(norm(v)) if v else "")
            for v in d[con.isna()][col].unique():
                L(t, "value", f"{col}={v}", "cleared", "value has no concept in the language resource")
            d.loc[con.isna(), col] = ""
    tables[t] = (d, r0, c0)

# 4. referential integrity after filtering (iterate until stable)
changed = True
while changed:
    changed = False
    for (t, col), (tt, key) in mapping.FK.items():
        if t not in tables or tt not in tables or col not in tables[t][0]:
            continue
        d, r0, c0 = tables[t]; target = set(tables[tt][0][key])
        dangling = (d[col] != "") & (~d[col].isin(target))
        if dangling.any():
            n = int(dangling.sum()); changed = True
            if (t, col) in mapping.FK_REQUIRED:
                L(t, "row", f"{col}", "removed", f"referenced {tt} was filtered out", n); d = d[~dangling]
            else:
                L(t, "reference", f"{col}", "cleared", f"referenced {tt} was filtered out", n); d = d.copy(); d.loc[dangling, col] = ""
            tables[t] = (d, r0, c0)

for t, (d, r0, c0) in tables.items():
    d.to_csv(os.path.join(OUT, "csv", t + ".csv"), index=False, encoding="utf-8")
    summary.append({"file": t + ".csv", "etype": mapping.ETYPE[t], "concept_id": CID[mapping.ETYPE[t]],
                    "rows_before": r0, "rows_after": len(d), "rows_removed": r0 - len(d),
                    "columns_before": c0, "columns_after": d.shape[1] - (1 if "type_concept_id" in d or "activity_concept_id" in d else 0)})
pd.DataFrame(summary).to_csv(os.path.join(OUT, "filtering_summary.csv"), index=False)
pd.DataFrame(log, columns=["etype_file", "level", "element", "action", "reason", "count"]).to_csv(os.path.join(OUT, "filtering_log.csv"), index=False)

# 5. concept coverage
used = {}
for t, (d, *_ ) in tables.items():
    used.setdefault(mapping.ETYPE[t], 0); used[mapping.ETYPE[t]] += len(d)
    for c in d.columns:
        k = mapping.COLUMNS[t].get(c)
        if k: used[k] = used.get(k, 0) + int((d[c] != "").sum())
    for c in ("type_concept_id", "activity_concept_id"):
        if c in d:
            for cid, n in d[c].value_counts().items():
                k = lang.loc[lang.ConceptID == cid, "KG name"].iloc[0]; used[k] = used.get(k, 0) + int(n)
    for col in ("activity_category", "season", "currency"):
        if col in d:
            for v, n in d[d[col] != ""][col].value_counts().items():
                k = mapping.VALUES[col][norm(v)]; used[k] = used.get(k, 0) + int(n)
cov = lang[["ConceptID", "KG name", "Kind"]].copy(); cov["instances_or_values"] = cov["KG name"].map(lambda k: used.get(k, 0))
cov.to_csv(os.path.join(OUT, "concept_coverage.csv"), index=False)
print(pd.DataFrame(summary).to_string(index=False))
print("log entries:", len(log), "| concepts instantiated:", int((cov.instances_or_values > 0).sum()), "/", len(cov))
