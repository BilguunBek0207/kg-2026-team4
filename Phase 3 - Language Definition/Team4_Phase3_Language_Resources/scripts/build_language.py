"""Phase 3 – Activity 1: build the purpose-specific language resource.

Outputs (out/language/):
  Team4_Language_Resource.xlsx  – course template columns (ConceptID, Word-en, Gloss-en,
                                  Word-Other language, Gloss-Other Language) + traceability columns
  language_resource.csv         – same table, UTF-8
  language_resource.ttl         – SKOS rendering of the concepts (en + mn labels and glosses)
"""
import csv, json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from concepts_spec import C
from concepts_mn import MN, EN_GLOSS, OSM_URL
import mapping

OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "out"), "language")
os.makedirs(OUT, exist_ok=True)
UKC = {k: v for k, v in json.load(open(os.path.join(HERE, "ukc_lookup.json"), encoding="utf-8")).items() if k != "_meta"}
NS = "https://w3id.org/kge-mn/tourism/concept/"
PROJECT_RANGE = "KGE25-4-"          # template Option 3: KGE<yy>-<project #>-xxxx

def used_for(key):
    """Dataset elements (column / value) aligned to the concept."""
    uses = []
    for t, cols in mapping.COLUMNS.items():
        for c, k in cols.items():
            if k == key:
                uses.append(f"{t}.{c}")
    for col, vm in mapping.VALUES.items():
        if key in set(vm.values()):
            uses.append(f"{col}=value")
    if key in set(mapping.ACTIVITY.values()):
        uses.append("activity.name=value")
    if key in mapping.ETYPE.values():
        uses.insert(0, [t for t, e in mapping.ETYPE.items() if e == key][0] + ".csv (EType)")
    return "; ".join(uses)

rows, new_n = [], 0
for key, kind, words_en, ref, origin in C:
    wmn, gmn = MN[key]
    if ref.startswith("UKC-"):
        cid = ref
        g_en, lem_en, lem_mn, gid = UKC[ref[4:]]
        option, ukc_mn = "1 – UKC concept", lem_mn
        # first listed word is the label used in the KG; UKC lemmas appended as synonyms
        syn = [w.strip() for w in lem_en.split(",") if w.strip() and w.strip() not in words_en]
        word_en = words_en + (" (UKC: " + ", ".join(syn[:4]) + ")" if syn else "")
        link = f"https://ukc.datascientia.eu/concept (concept {ref[4:]}, GID {gid})"
    elif ref.startswith("OSM:"):
        cid = OSM_URL[ref]
        g_en, gid, option, ukc_mn, word_en, link = EN_GLOSS[key], "", "2 – OSM Map Features", "", words_en, OSM_URL[ref]
    else:
        new_n += 1
        cid = f"{PROJECT_RANGE}{new_n:04d}"
        g_en, gid, option, ukc_mn, word_en, link = EN_GLOSS[key], "", "3 – new concept (project range)", "", words_en, NS + key
    label = f"{key}_{cid if not cid.startswith('http') else ref.split(':',1)[1].replace(':','_')}"
    rows.append({
        "ConceptID": cid, "Word-en": word_en, "Gloss-en": g_en,
        "Word-mn": wmn, "Gloss-mn": gmn,
        "Concept label": label, "Kind": kind, "Definition option": option,
        "UKC GID": gid, "UKC Mongolian lemma": ukc_mn,
        "Selected from": origin, "Used for (dataset element)": used_for(key),
        "KG name": key, "Reference": link,
    })

HEAD = list(rows[0].keys())
with open(os.path.join(OUT, "language_resource.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, HEAD); w.writeheader(); w.writerows(rows)

# ---------------- xlsx ----------------
wb = Workbook(); ws = wb.active; ws.title = "Language resource"
hdr = ["ConceptID", "Word-en", "Gloss-en", "Word-Other language (mn)", "Gloss-Other Language (mn)"] + HEAD[5:]
ws.append(hdr)
for r in rows:
    ws.append([r[h] for h in HEAD])
bold = Font(bold=True, color="FFFFFF"); fill = PatternFill("solid", fgColor="1F4E79")
kfill = {"EType": "DDEBF7", "SubType": "EDF5FC", "ObjectProperty": "E2EFDA", "DataProperty": "F2F8EE", "Value": "FFF2CC"}
for c in ws[1]:
    c.font = bold; c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical="center")
for i, r in enumerate(rows, start=2):
    for c in ws[i]:
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(i, 7).fill = PatternFill("solid", fgColor=kfill[r["Kind"]])
widths = [22, 30, 48, 28, 48, 30, 14, 24, 9, 26, 30, 44, 20, 40]
for i, wdt in enumerate(widths, start=1):
    ws.column_dimensions[get_column_letter(i)].width = wdt
ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions

# summary sheet
s = wb.create_sheet("Summary")
s.append(["Team 4 – Mongolian Tourism KG – Language resource (Phase 3)"]); s["A1"].font = Font(bold=True, size=13)
s.append(["Languages", "English (en), Mongolian (mn)"])
s.append(["Namespace for new concepts", NS])
s.append(["Project concept-ID range", PROJECT_RANGE + "0001 … " + PROJECT_RANGE + "9999"])
s.append(["UKC portal", "https://ukc.datascientia.eu/concept (queried 2026-11-23)"])
s.append([])
s.append(["Kind", "UKC", "OSM", "New", "Total"])
for k in ["EType", "SubType", "ObjectProperty", "DataProperty", "Value"]:
    sub = [r for r in rows if r["Kind"] == k]
    u = sum(r["Definition option"].startswith("1") for r in sub)
    o = sum(r["Definition option"].startswith("2") for r in sub)
    n = sum(r["Definition option"].startswith("3") for r in sub)
    s.append([k, u, o, n, len(sub)])
tot = [sum(r["Definition option"].startswith(x) for r in rows) for x in "123"]
s.append(["Total", *tot, len(rows)])
for c in s[7]:
    c.font = Font(bold=True)
s.column_dimensions["A"].width = 28; s.column_dimensions["B"].width = 50

# column mapping sheet
m = wb.create_sheet("Column mapping")
m.append(["Dataset file", "Column", "Concept (KG name)", "ConceptID", "Decision", "Reason"])
idx = {r["KG name"]: r["ConceptID"] for r in rows}
for t, cols in mapping.COLUMNS.items():
    for c, k in cols.items():
        m.append([t + ".csv", c, k or "–", idx.get(k, "–"), "keep" if k else "filter out",
                  "" if k else mapping.DROP_REASON.get(c, "no concept")])
for c in m[1]:
    c.font = Font(bold=True)
for col, wdt in zip("ABCDEF", [24, 26, 20, 26, 12, 70]):
    m.column_dimensions[col].width = wdt

v = wb.create_sheet("Value mapping")
v.append(["Dataset column", "Value (normalised)", "Concept (KG name)", "ConceptID"])
for col, vm in {**mapping.VALUES, "activity.name": mapping.ACTIVITY}.items():
    for val, k in vm.items():
        v.append([col, val, k, idx[k]])
for c in v[1]:
    c.font = Font(bold=True)
for col, wdt in zip("ABCD", [22, 26, 20, 26]):
    v.column_dimensions[col].width = wdt
wb.save(os.path.join(OUT, "Team4_Language_Resource.xlsx"))

# ---------------- SKOS ----------------
def lit(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
ttl = ["@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
       "@prefix dcterms: <http://purl.org/dc/terms/> .",
       f"@prefix lc: <{NS}> .", "",
       "lc:scheme a skos:ConceptScheme ;",
       '  dcterms:title "Mongolian Tourism KG – purpose-specific language (Team 4)"@en ;',
       '  dcterms:created "2026-11-23" .', ""]
for r in rows:
    pref_en = r["Word-en"].split(" (UKC:")[0].split(",")[0].strip()
    alts_en = [w.strip() for w in r["Word-en"].split(" (UKC:")[0].split(",")[1:] if w.strip()]
    pref_mn = r["Word-mn"].split(",")[0].strip()
    alts_mn = [w.strip() for w in r["Word-mn"].split(",")[1:] if w.strip()]
    t = [f"lc:{r['KG name']} a skos:Concept ;", "  skos:inScheme lc:scheme ;",
         f"  skos:notation {lit(r['ConceptID'])} ;",
         f"  skos:prefLabel {lit(pref_en)}@en, {lit(pref_mn)}@mn ;"]
    if alts_en or alts_mn:
        t.append("  skos:altLabel " + ", ".join([lit(a) + "@en" for a in alts_en] + [lit(a) + "@mn" for a in alts_mn]) + " ;")
    t.append(f"  skos:definition {lit(r['Gloss-en'])}@en, {lit(r['Gloss-mn'])}@mn ;")
    if r["Definition option"].startswith("2"):
        t.append(f"  skos:exactMatch <{r['Reference'].split(' ')[0]}> ;")
    t.append(f"  dcterms:type {lit(r['Kind'])} .")
    ttl += t + [""]
open(os.path.join(OUT, "language_resource.ttl"), "w", encoding="utf-8").write("\n".join(ttl))
print(f"{len(rows)} concepts; UKC {tot[0]}, OSM {tot[1]}, new {tot[2]} -> {OUT}")
