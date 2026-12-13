"""Team 4 - Phase 5 Entity Definition: data preparation for Karma.

1. Phase 3 filtering is run on the standard dataset v1.0 (14 350 records) -> work/p3out/filtered/csv
   (python filter_dataset.py <std csv> work/p3out, done once by run_phase5.sh)
2. Teleology v2: every sub-EType of the Phase 4 teleontology that now has data becomes a leaf
   (rule of Phase 4: "they enter the teleology as soon as a dataset populates them").
   Rows are assigned to their leaf by the concept of their type (type_concept_id), not by the raw label,
   so Cafe / Fast Food / Restaurant all become Restaurant_GID-22500, Pharmacy / Clinic / Hospital MedicalPoint, ...
   TouristAttraction keeps its kinds as has_type values (Phase 4 design choice).
3. Aligned datasets v1.0: Phase 4 alignment rules (build_phase4.align_datasets) on the filtered v1.0 data.
4. Entity identification: one URI per entity, https://w3id.org/kge-mn/tourism/resource/<identifier>;
   identifying sets for the weak entities (Phase 4) and the matching report (entity_matching.py).
5. Karma input: the aligned CSVs with two extra columns, uri (the entity URI) and the URIs of the
   referenced entities, so that Karma only has to set semantic types and links.

Usage: python build_phase5_data.py
"""
import csv
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
P5 = HERE.parent
P4 = P5.parent / "Phase4_Knowledge_Definition"
sys.path.insert(0, str(P4 / "Team4_Phase4_Knowledge_Teleontology" / "scripts"))
sys.argv = [sys.argv[0]]

import spec                      # noqa: E402  Phase 4 specification (teleontology)
import build_phase4 as b4        # noqa: E402

FILTERED = P5 / "work" / "p3out" / "filtered" / "csv"
OUT = P5 / "Team4_Phase5_KG"
RES = "https://w3id.org/kge-mn/tourism/resource/"
TYPED = {"administrative_unit": "type_concept_id", "geographic_feature": "type_concept_id",
         "accommodation": "type_concept_id", "service_point": "type_concept_id"}


def read_filtered_v1():
    data = {}
    for f in FILTERED.glob("*.csv"):
        data[f.stem] = list(csv.DictReader(open(f, encoding="utf-8")))
    return data


def teleology_v2(lang, data):
    """Turn every EType whose concept is used as a type of some rows into a leaf with data."""
    kg_of = {c["id"]: k for k, c in lang.items()}
    used = Counter()
    src_of = {}
    for src, col in TYPED.items():
        for r in data[src]:
            k = kg_of.get(r[col])
            used[k] += 1
            src_of[k] = (src, r[col])
    new = []
    for i, (n, parent, focus, leaf, matches, src, flt) in enumerate(spec.ETYPES):
        if n in src_of:   # typed EType with rows: leaf, selected by its type concept
            s, cid = src_of[n]
            spec.ETYPES[i] = (n, parent, focus, True, matches, s, ("type_concept_id", cid))
            if not leaf:
                new.append(n)
    spec.EMPTY_IN_V09 = set()
    # the new leaves are disjoint from their siblings already (Phase 4 DISJOINT groups)
    return used, new


def main():
    rows3, lang = b4.load_language()
    data = read_filtered_v1()
    used, new = teleology_v2(lang, data)
    m = b4.Model(lang)

    # teleology v2 (same IRIs as the Phase 4 teleontology)
    (OUT / "teleology").mkdir(parents=True, exist_ok=True)
    tl = b4.build_teleology(m)
    tl.serialize(OUT / "teleology" / "Team4_Teleology_v2.owl", format="xml")
    tl.serialize(OUT / "teleology" / "Team4_Teleology_v2.ttl", format="turtle")
    shutil.copy(P4 / "Team4_Phase4_Knowledge_Teleontology" / "teleontology" / "Team4_Knowledge_Teleontology.owl",
                OUT / "teleology" / "Team4_Knowledge_Teleontology.owl")

    # aligned datasets v1.0
    b4.read_filtered = read_filtered_v1
    b4.AD = OUT / "aligned_v1"
    summary, aligned, issues, log = b4.align_datasets(m)

    # Karma input: uri column + URIs in the object-property columns
    kin = OUT / "karma_input"
    if kin.exists():
        shutil.rmtree(kin)
    kin.mkdir(parents=True)
    obj_cols = {m.pname(p[0]) for p in spec.OBJ_PROPS}
    id_col = m.pname("identifier")
    for leaf, (header, rows) in aligned.items():
        with open(kin / b4.aligned_file(m, leaf), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["uri"] + [h + ("_uri" if h in obj_cols else "") for h in header])
            i = header.index(id_col)
            for r in rows:
                w.writerow([RES + r[i]] + [(RES + v if v else "") if h in obj_cols else v for h, v in zip(header, r)])

    print(f"teleology v2: {len(m.leaves())} leaf ETypes ({len(new)} new: {', '.join(new)})")
    print(f"aligned v1.0: {len(summary)} files, {sum(s['rows'] for s in summary)} entities, dangling references: {len(issues)}")
    for s in sorted(summary, key=lambda s: -s["rows"]):
        print(f"  {s['file']:<48}{s['rows']:>6}")


if __name__ == "__main__":
    main()
