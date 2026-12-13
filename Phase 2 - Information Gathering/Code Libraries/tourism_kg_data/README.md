# Mongolia Tourism Knowledge Graph – Information Gathering (Phase 2)

NUM Knowledge Graph Engineering, Team 4 (Baasansuren – Project Manager / Data Scientist, Bilguun – Domain Expert / Knowledge Engineer). Methodology: iTelos.

## How to run

```bash
pip install -r requirements.txt
python run_all.py            # download all sources + build the standard dataset (about 5–15 min)
python run_all.py --skip-fetch   # rebuild data/standard from the raw files that are already downloaded
```

If one source fails (for example an Overpass server is busy), the other sources still run. Re-run later, or run a single step with `python scripts/fetch_osm.py`.

## Folder structure

```
run_all.py                 pipeline entry point
scripts/
  common.py                paths, HTTP helpers, provenance log, transliteration, distance
  fetch_boundaries.py      geoBoundaries ADM1/ADM2 (aimag/soum polygons)
  fetch_geonames.py        GeoNames MN.zip dump
  fetch_osm.py             OpenStreetMap (Overpass API), 8 queries
  fetch_wikidata.py        Wikidata SPARQL query
  build_standard.py        cleaning, standardisation, integration, linking
data/raw/                  untouched source files (+ retrieval_log.json, the provenance)
  boundaries/ geonames/ osm/ wikidata/ team/
data/standard/             STANDARD DATASET (UTF-8 CSV, WGS84, one file per entity type)
docs/                      data_dictionary, dataset_summary, cq_coverage, corrections_log, quality_report
```

## Sources (from the project's data list)

| Source | Content | Format | License |
|---|---|---|---|
| geoBoundaries (gbOpen MNG ADM1/ADM2) | 21 aimags + Ulaanbaatar, 339 soums (polygons) | GeoJSON | CC BY 4.0 |
| GeoNames MN dump | lakes, mountains, peaks, rivers, springs, settlements, monasteries | TSV | CC BY 4.0 |
| OpenStreetMap (Overpass API) | accommodation, attractions, restaurants, fuel, transport, natural features, protected areas, roads | JSON | ODbL 1.0 |
| Wikidata (SPARQL) | attractions, protected areas, natural landmarks, heritage sites | JSON | CC0 |
| Team sheet `placeandresort.csv` | 50 ger camps/resorts at 10 key destinations | CSV | team-collected, unverified |
| schema.org, GeoNames ontology, WGS84 vocabulary, OSM Map Features | vocabulary for attribute names and types (used in Language Definition) | – | – |

1212.mn (NSO tourism statistics) is not downloaded automatically because it has no stable open API. Export the tables by hand into `data/raw/nso/` if the project needs them.

## Standard dataset

| File | Entity (iTelos/ER) | Key | Main links |
|---|---|---|---|
| provinces.csv | Province (aimag) | province_id (ISO 3166-2) | – |
| soums.csv | SubProvince (soum) | soum_id | province_id (BELONGS_TO) |
| settlements.csv | City / settlement | settlement_id | province_id, soum_id |
| geographic_features.csv | GeographicFeature | feature_id | province_id, soum_id (LOCATED_IN) |
| destinations.csv | Destination | destination_id | province_id, soum_id |
| accommodations.csv | Accommodation / Resort | accommodation_id | province_id, near_destination_id |
| services.csv | Restaurant / TransportService | service_id | province_id, soum_id |
| roads.csv, road_routes.csv | Road | road_id / route_id | – |
| activities.csv, entity_activity.csv | Activity | activity_id | OFFERS / HAS_ACTIVITY |
| near_to.csv | NEAR_TO relation | from_id, to_id | distance_km |

Standardisation rules: UTF-8 CSV, WGS84 decimal lat/lon, controlled type vocabularies, ISO 3166-2 province codes, `name` (original), `name_en` (English or MNS-5217 transliteration) and `name_mn` (Cyrillic), provenance (`source`, `source_id`) on every row, cross-source de-duplication (same Wikidata QID, or same type within 0.3–2 km with matching name), province/soum assigned by point-in-polygon, `distance_from_ub_km` computed from Sükhbaatar Square.

Known limitations: activities are rule-based (derived from entity type), team phone numbers are unverified (`phone_unverified`), and OSM coverage of rural ger camps is incomplete.
