# Team 4 – Mongolian Tourism KG – Phase 3: Language Definition

## Language resources (`language/`)
| File | Content |
|---|---|
| `Team4_Language_Resource.xlsx` | Course template (ConceptID, Word-en, Gloss-en, Word-Other language = Mongolian, Gloss-Other language) + traceability columns; sheets *Summary*, *Column mapping*, *Value mapping* |
| `language_resource.csv` | Same table, UTF-8 |
| `language_resource.ttl` | SKOS concept scheme (en + mn prefLabel / altLabel / definition) |

ConceptID options (course template): `UKC-<concept id>` = Universal Knowledge Core concept (https://ukc.datascientia.eu, queried 2026-11-23);
OSM wiki URL = OpenStreetMap Map Features concept; `KGE25-4-xxxx` = new concept in the Team 4 range
(namespace https://w3id.org/kge-mn/tourism/concept/).

## Filtered resources (`filtered/`)
`csv/<etype>.csv` – standard dataset restricted to the elements defined by the language resource
(typed ETypes get `type_concept_id`, activities get `activity_concept_id`);
`filtering_log.csv` – every removed column / row / reference with its reason; `filtering_summary.csv`; `concept_coverage.csv`.

## Rebuild
```
pip install pandas openpyxl
python scripts/build_language.py out
python scripts/filter_dataset.py <Team4_Standard_Dataset/csv> out
python scripts/gen_section7.py out v1.0      # LaTeX for report Section 7
```
