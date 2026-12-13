# Data quality report (auto-generated)


## provinces.csv - 22 rows

| column | non-empty % |
|---|---|
| province_id | 100.0 |
| name_en | 100.0 |
| name_mn | 100.0 |
| source_name | 100.0 |
| type | 100.0 |
| lat | 100.0 |
| lon | 100.0 |
| area_km2 | 100.0 |
| source | 100.0 |
| source_id | 100.0 |
| soum_count | 100.0 |

Rows by source: geoBoundaries: 22

## soums.csv - 339 rows

| column | non-empty % |
|---|---|
| soum_id | 100.0 |
| name_en | 100.0 |
| source_name | 100.0 |
| province_id | 100.0 |
| lat | 100.0 |
| lon | 100.0 |
| area_km2 | 100.0 |
| source | 100.0 |
| source_id | 100.0 |

Rows by source: geoBoundaries: 339

## settlements.csv - 24 rows

| column | non-empty % |
|---|---|
| settlement_id | 100.0 |
| name_en | 100.0 |
| name_mn | 0.0 |
| settlement_type | 100.0 |
| population | 100.0 |
| lat | 100.0 |
| lon | 100.0 |
| elevation_m | 0.0 |
| wikidata_qid | 0.0 |
| source | 100.0 |
| source_id | 100.0 |
| province_id | 100.0 |
| soum_id | 100.0 |
| distance_from_ub_km | 100.0 |

Rows by source: Natural Earth: 24

## geographic_features.csv - 24 rows

| column | non-empty % |
|---|---|
| feature_id | 100.0 |
| name | 100.0 |
| name_en | 100.0 |
| name_mn | 0.0 |
| feature_type | 100.0 |
| lat | 100.0 |
| lon | 100.0 |
| elevation_m | 0.0 |
| wikidata_qid | 70.8 |
| source | 100.0 |
| source_id | 100.0 |
| note | 20.8 |
| province_id | 100.0 |
| soum_id | 100.0 |
| distance_from_ub_km | 100.0 |

Rows by source: Natural Earth: 24

## destinations.csv - 17 rows

| column | non-empty % |
|---|---|
| destination_id | 100.0 |
| name | 100.0 |
| name_en | 100.0 |
| name_mn | 100.0 |
| destination_type | 100.0 |
| description | 58.8 |
| lat | 100.0 |
| lon | 100.0 |
| elevation_m | 58.8 |
| wikidata_qid | 0.0 |
| heritage | 0.0 |
| source | 100.0 |
| source_id | 100.0 |
| province_id | 100.0 |
| soum_id | 100.0 |
| distance_from_ub_km | 100.0 |

Rows by source: Team (manual): 17

## accommodations.csv - 50 rows

| column | non-empty % |
|---|---|
| accommodation_id | 100.0 |
| name | 100.0 |
| name_en | 100.0 |
| name_mn | 0.0 |
| accommodation_type | 100.0 |
| accommodation_subtype | 100.0 |
| capacity | 100.0 |
| stars | 0.0 |
| phone | 0.0 |
| phone_unverified | 100.0 |
| website | 0.0 |
| open_month | 100.0 |
| close_month | 100.0 |
| lat | 0.0 |
| lon | 0.0 |
| province_id | 100.0 |
| near_destination_id | 100.0 |
| wikidata_qid | 0.0 |
| source | 100.0 |
| source_id | 100.0 |
| verified | 100.0 |
| soum_id | 0.0 |
| distance_from_ub_km | 0.0 |

Rows by source: Team (manual): 50

## services.csv - 1 rows

| column | non-empty % |
|---|---|
| service_id | 100.0 |
| name | 100.0 |
| name_en | 100.0 |
| name_mn | 0.0 |
| service_type | 100.0 |
| service_category | 100.0 |
| brand | 0.0 |
| cuisine | 0.0 |
| opening_hours | 0.0 |
| phone | 0.0 |
| iata | 100.0 |
| lat | 100.0 |
| lon | 100.0 |
| source | 100.0 |
| source_id | 100.0 |
| province_id | 100.0 |
| soum_id | 100.0 |
| distance_from_ub_km | 100.0 |

Rows by source: Natural Earth: 1

## roads.csv - 242 rows

| column | non-empty % |
|---|---|
| road_id | 100.0 |
| ref | 0.0 |
| name | 0.0 |
| highway_class | 100.0 |
| surface | 0.0 |
| length_km | 100.0 |
| source | 100.0 |
| source_id | 0.0 |

Rows by source: Natural Earth: 242

## road_connections.csv - 231 rows

| column | non-empty % |
|---|---|
| from_settlement_id | 100.0 |
| from_name | 100.0 |
| to_settlement_id | 100.0 |
| to_name | 100.0 |
| road_distance_km | 100.0 |
| basis | 100.0 |

## activities.csv - 18 rows

| column | non-empty % |
|---|---|
| activity_id | 100.0 |
| name_en | 100.0 |
| category | 100.0 |

## entity_activity.csv - 161 rows

| column | non-empty % |
|---|---|
| entity_id | 100.0 |
| activity_id | 100.0 |
| basis | 100.0 |

## near_to.csv - 65 rows

| column | non-empty % |
|---|---|
| from_id | 100.0 |
| to_id | 100.0 |
| to_type | 100.0 |
| distance_km | 23.1 |