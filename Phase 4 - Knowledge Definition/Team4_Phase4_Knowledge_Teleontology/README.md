# Team 4 – Mongolian Tourism KG – Phase 4: Knowledge Teleontology

## Teleontology (`teleontology/`)
| File | Content |
|---|---|
| `Team4_Knowledge_Teleontology.owl` / `.ttl` | **Knowledge teleontology**: 62 ETypes in an IS-A hierarchy of up to six levels under `Entity_GID_1` (UKC upper level → general domain ETypes → 21 leaf ETypes with data → 30 specific sub-ETypes of the language resource without data), 14 object and 30 data properties. Open the `.owl` in Protégé. |
| `Team4_Teleology.owl` / `.ttl` | **Teleology**: flat schema of the Entity Graph – the 21 leaf ETypes with data, properties inherited from the dropped general ETypes, union domains/ranges, `only`/`some` restrictions. Same IRIs as the teleontology. |
| `Team4_ER_formalization.ttl` | Step 1: the purpose ER model written in OWL before alignment (9 classes, 9 object, 45 data properties). |

Conventions (course Protégé guidelines): namespace `http://knowdive.disi.unitn.it/etype#`; every EType under `Entity_GID_1` with
`isEtype = true` (xsd:boolean); every property starts with `has_`; data types int / float / long / string / dateTime / boolean.
Names follow the language resource: `Label_GID-<UKC GID>` (e.g. `Lake_GID-49734`, `has_isLocatedIn_GID-113597`), or the
`KGE25-4-xxxx` / OSM identifier when the concept is not in the UKC. Every element has `conceptId`, `ukcGID`, `rdfs:label` and
`rdfs:comment` (gloss) in English and Mongolian, and `focus` for ETypes. Alignment to schema.org, GeoNames, OSM, WGS84 and Wikidata:
`skos:exactMatch` / `skos:closeMatch` / `skos:broadMatch`.

## Alignment (`alignment/`)
`alignment_etypes.csv`, `alignment_properties.csv` – every teleontology element with its concept, GID, parent, domain/range,
reference matches and source dataset.

## Language resource v1.1 (`language/`)
Phase 3 resource + 8 concepts added for the teleontology (entity, location, abstract entity, event, act, facility, body of water,
metre); column *Teleontology element(s)* links each concept to the elements that use it. xlsx (course template), csv and SKOS ttl.

## Evaluation (`evaluation/`)
`evaluation_report.json` (guideline checks, coverage, reasoning, CQs), `coverage.csv`, `cq_queries_teleology.rq`,
`cq_results_teleology.md/.csv` (all 14 CQs: CQ1–CQ8 return the same rows as in Phase 2; CQ9–CQ14 were added after the Phase 1 feedback on time, price and service points), `alignment_check_instances.ttl`
(aligned CSVs loaded as RDF for the test only – the KG itself is built in Phase 5). The report also checks class satisfiability (OWL 2 RL, one test individual per class) and that the .owl and .ttl files are isomorphic.

## Rebuild
```
pip install rdflib openpyxl owlrl
python scripts/build_phase4.py  [Phase3_dir] [Phase4_dir]   # teleontology, teleology, language v1.1, aligned datasets
python scripts/evaluate.py                                   # evaluation/ (OWL 2 RL closure takes ~5 min)
python scripts/gen_figure.py                                 # TikZ figure of the teleontology for the report
```
Inputs: `Phase3_Language_Definition/Team4_Phase3_Language_Resources` (language resource, `mapping.py`) and
`Team4_Phase3_Filtered_Resources.zip`. All modelling decisions are in `scripts/spec.py`.
