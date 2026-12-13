# Team 4 – Mongolian Tourism KG – Phase 5: Entity Definition

| Folder | Content |
|---|---|
| `Team4_Phase5_Submission/` | **Files to submit**: `Team4_Phase5_Mapping_Model.zip` (Karma models), `Team4_Phase5_KG.zip` (KG + entity matching), and the project report PDF (compile `overleaf_upload/`) |
| `overleaf_upload/` | Report sources for Overleaf: `main.tex` (v1.3), `section/8-dataDefinition.tex` (Section 9, Entity Definition), `images/karma_*.png` |
| `Team4_Phase5_KG/kg/` | **The KG**: `Team4_Tourism_KG.ttl` (+ `.nt`): 13 627 entities, 127 205 triples |
| `Team4_Phase5_KG/karma_models/` | **Mapping model**: one Karma R2RML model per EType (`<EType>-model.ttl`) and all of them in `Team4_Karma_Mapping.ttl` |
| `Team4_Phase5_KG/karma_rdf/` | RDF published by Karma, one file per EType |
| `Team4_Phase5_KG/karma_input/` | Input of Karma: aligned CSVs with a `uri` column and URIs in the object-property columns |
| `Team4_Phase5_KG/entity_matching/` | Matching decisions (`entity_matching.csv`), summary, removed → kept URIs (`matched_ids.csv`) |
| `Team4_Phase5_KG/teleology/` | Teleology v2 (38 leaf ETypes) and the Phase 4 teleontology |
| `Team4_Phase5_KG/aligned_v1/` | Aligned datasets v1.0 (Phase 4 rules on the standard dataset v1.0) |
| `Team4_Phase5_KG/karma_semantic_types.csv` | Every column → property, XSD type / link target, language |
| `screenshots/` | Karma screenshots (Hotel, TouristAttraction, RouteStop, ActivityOffer) |
| `scripts/` | All scripts (order below) |

## Rebuild

```
python scripts/build_phase5_data.py     # teleology v2, aligned v1.0, karma_input
python scripts/entity_matching.py       # matching report
python scripts/apply_matching.py        # merge duplicates in karma_input
# start Karma (D:\baaska\graph\karma\Karma-Windows\Karma.exe), then:
python scripts/karma_mapping.py         # Karma: semantic types, links, R2RML models, RDF, merged KG
python scripts/package_phase5.py        # Team4_Karma_Mapping.ttl and the submission zips
python scripts/karma_screenshots.py     # screenshots of the Karma UI (Edge + Playwright)
```

`karma_mapping.py` sends to the Karma server the same commands as the Karma web UI, so the models are normal Karma
models (with `km-dev:hasWorksheetHistory`). They are also stored in Karma's model repository: in Karma,
**Import → From File** a CSV of `karma_input/`, then choose the model with the same name in **Apply Selected Model**.

## Results

| | |
|---|---|
| Entities before / after matching | 13 647 / 13 627 (20 duplicates merged) |
| Mapping operations | 38 URI definitions, 361 data properties, 48 links |
| Triples | 127 205 (14 132 `rdf:type`, 98 549 data, 14 524 links) |
| Check against the CSVs | 0 missing rows, 0 missing values, 0 dangling links, 0 Karma errors |

Link targets in the Karma models are `Entity_GID_1`, because one column can point to several ETypes
(e.g. `has_isLocatedIn` → Soum, District, Aimag); every entity gets its leaf EType from its own file.
