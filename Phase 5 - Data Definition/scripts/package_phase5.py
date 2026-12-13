"""Team 4 - Phase 5: one mapping file with all Karma models, and the submission zips.

  Team4_Phase5_KG/karma_models/Team4_Karma_Mapping.ttl  - the 38 Karma R2RML models in one Turtle file
  Team4_Phase5_Submission/Team4_Phase5_Mapping_Model.zip - mapping models (38 + merged) and semantic types
  Team4_Phase5_Submission/Team4_Phase5_KG.zip            - the KG (.ttl, .nt), per-EType RDF, entity matching
Run after karma_mapping.py.
"""
import zipfile
from pathlib import Path
import rdflib

P5 = Path(__file__).resolve().parents[1]
KG = P5 / "Team4_Phase5_KG"
SUB = P5 / "Team4_Phase5_Submission"

models = sorted(p for p in (KG / "karma_models").glob("*-model.ttl"))
g = rdflib.Graph()
for m in models:
    g.parse(m, format="turtle")
g.bind("km-dev", "http://isi.edu/integration/karma/dev#")
g.bind("rr", "http://www.w3.org/ns/r2rml#")
g.bind("etg", "http://knowdive.disi.unitn.it/etype#")
merged = KG / "karma_models" / "Team4_Karma_Mapping.ttl"
g.serialize(merged, format="turtle")
print(f"{len(models)} models -> {merged.name}: {len(g)} triples")

SUB.mkdir(exist_ok=True)
def pack(name, files):
    with zipfile.ZipFile(SUB / name, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(KG.parent))
    print(name, len(files), "files", round((SUB / name).stat().st_size / 1e6, 1), "MB")

pack("Team4_Phase5_Mapping_Model.zip", models + [merged, KG / "karma_semantic_types.csv"])
pack("Team4_Phase5_KG.zip", sorted((KG / "kg").glob("*")) + sorted((KG / "karma_rdf").glob("*.nt"))
     + [KG / "karma_summary.json"] + sorted((KG / "entity_matching").glob("*"))
     + sorted((KG / "teleology").glob("Team4_Teleology_v2.*")))
