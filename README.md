# Mongolian Tourism Knowledge Graph — KGE-MN 2025, Team 4

Knowledge graph of tourism in Mongolia, built with the **iTelos** methodology.
The KG covers tourist attractions, accommodation, service points, activities and activity offers,
tour routes, geographic features and administrative units. It is built to answer 14 competency questions
asked by travellers, tour operators and camp owners.

| Member | Role |
|---|---|
| Baasansuren D. | Project Manager, Data Scientist |
| Bilguun | Domain Expert, Knowledge Engineer |

## Final outputs

| Resource | File |
|---|---|
| **Knowledge Graph** (13,627 entities, 38 ETypes, 127,205 triples) | [`Phase 5 - Data Definition/Team4_Phase5_KG/kg/Team4_Tourism_KG.ttl`](Phase%205%20-%20Data%20Definition/Team4_Phase5_KG/kg/Team4_Tourism_KG.ttl) (also `.nt`) |
| Karma mapping model (R2RML, 38 models merged) | [`Phase 5 - Data Definition/Team4_Phase5_KG/karma_models/Team4_Karma_Mapping.ttl`](Phase%205%20-%20Data%20Definition/Team4_Phase5_KG/karma_models/) |
| Teleology v2 (OWL) | [`Phase 5 - Data Definition/Team4_Phase5_KG/teleology/`](Phase%205%20-%20Data%20Definition/Team4_Phase5_KG/teleology/) |
| Metadata (People, Project, Dataset) | [`Metadata/Team4_Metadata.xlsx`](Metadata/Team4_Metadata.xlsx), [`Metadata/Team4_Metadata.ttl`](Metadata/Team4_Metadata.ttl) |
| Project report (PDF) | [`Documentation/Team4_Project_Report.pdf`](Documentation/Team4_Project_Report.pdf) |

Entity URIs: `https://w3id.org/kge-mn/tourism/resource/<identifier>`; teleology namespace: `http://knowdive.disi.unitn.it/etype#`.

## Repository structure

| Folder | Content |
|---|---|
| `Phase 1 - Purpose Formalization` | PF sheet (scenarios, personas, CQs, concepts) |
| `Phase 2 - Information Gathering` | Standard dataset v1.0 (14,350 records, CSV/GeoJSON/JSON, with source and quality metadata); `Code Libraries/` holds the collection and cleaning scripts |
| `Phase 3 - Language Definition` | Language resource (UKC concepts, English and Mongolian, xlsx + SKOS), filtering scripts and filtered datasets |
| `Phase 4 - Knowledge Definition` | Teleontology and teleology (OWL/TTL), alignment scripts, aligned datasets, evaluation |
| `Phase 5 - Data Definition` | Teleology v2, aligned datasets v1.0, entity matching, Karma input, models and RDF, the final KG, scripts and Karma screenshots |
| `Phase 5 - Entity Definition` | Pointer to `Phase 5 - Data Definition` |
| `Metadata` | iTelos metadata sheet and the same metadata in RDF (DCAT, Dublin Core, VoID, FOAF) |
| `Evaluation` | Evaluation material (GraphDB / SPARQL, coverage, connectivity) |
| `Documentation` | Project report (PDF of each phase and the LaTeX source) |

Each phase folder has a `README.md` that tells how to rebuild its outputs.

## Licences

The datasets that contain OpenStreetMap data (standard dataset, aligned datasets, KG) are released under the
[Open Database License (ODbL 1.0)](https://opendatacommons.org/licenses/odbl/1-0/). The language resource,
teleology and mapping models are released under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The code is under the Apache 2.0 licence in [`LICENSE`](LICENSE).
Sources: team data production, geoBoundaries (CC BY 4.0), Natural Earth (public domain), Wikidata (CC0),
OpenStreetMap (ODbL 1.0), GeoNames (CC BY 4.0).
