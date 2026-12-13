# Team 4 - Mongolian Tourism Knowledge Graph: standard dataset v1.0

KGE-MN 2025, Phase 2 - Information Gathering. Created 19 November 2026.
Authors: Baasansuren D. (Project Manager, Data Scientist), Bilguun (Domain Expert, Knowledge Engineer).

One file per EType of the ER model, in three formats (csv/, json/, geojson/ for located ETypes) plus
metadata/ (datapackage.json with primary and foreign keys, data dictionary, CQ coverage, corrections and
integration logs).

| file | rows | by source |
|---|---|---|
| administrative_unit.csv | 361 | geoBoundaries 361 |
| tourist_attraction.csv | 1651 | OpenStreetMap 1452, Wikidata 182, Team / tour sites 17 |
| geographic_feature.csv | 3137 | Wikidata 1752, OpenStreetMap 1361, Natural Earth 24 |
| accommodation.csv | 1479 | OpenStreetMap 1394, Team / tour sites 50, Wikidata 35 |
| service_point.csv | 7672 | OpenStreetMap 7580, Wikidata 92 |
| activity.csv | 18 |  |
| activity_offer.csv | 9 | Team / tour sites 9 |
| tour_route.csv | 2 | Team / tour sites 2 |
| route_stop.csv | 21 | Team / tour sites 21 |

Total: 14350 records.

## Sources
- geoBoundaries ADM1/ADM2 (CC BY 4.0) - 21 aimags, the capital, 330 soums, 9 districts; point-in-polygon for every record.
- Natural Earth 1:10m (public domain) - major lakes, rivers, mountain ranges, deserts, roads.
- Wikidata (CC0) - every item with coordinates in the Mongolia bounding box (SPARQL, 19.11.2026):
  natural features, museums, monasteries, protected areas, archaeological sites, monuments, hotels, airports, stations.
- OpenStreetMap (ODbL, (c) OpenStreetMap contributors) via Overpass (19.11.2026): accommodation, restaurants,
  cafes, fuel stations, hospitals, clinics, pharmacies, supermarkets, attractions, historic sites, places of worship,
  named natural features, airports, railway and bus stations.
- Team data - placeandresort.csv (camps), routes and stops from TravelLocal / kimkim, activity offers from camp websites.

## Integration (scripts/integrate_bulk.py)
15026 candidate records -> 14964 inside Mongolia -> 1116 merged as duplicates
(same Wikidata QID, or same normalised name within a type-dependent radius: 150 m for shops/camps, 5 km for sites,
15-150 km for lakes, ranges and deserts) -> new records: attractions 1634, features 3113,
accommodations 1429, service points 7672.
Priority: team > Wikidata (with Wikipedia article) > Wikidata > OpenStreetMap. Names: English/Latin + Mongolian
Cyrillic; Cyrillic-only names transliterated with MNS 5217. Every merge is listed in metadata/integration_log.csv.
Derived links: 62 attraction -> feature (same name within 10 km); 1002
accommodation -> attraction "listed near" (within 5 km of a lake shore or 15 km of a major attraction; column near_basis).

## Licence
Derived data: ODbL 1.0 (because of OpenStreetMap content); attribution: (c) OpenStreetMap contributors, Wikidata,
geoBoundaries, Natural Earth.
