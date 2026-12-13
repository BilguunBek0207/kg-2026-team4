# Team 4 – Mongolian Tourism KG – Phase 4: Aligned datasets

The Phase 3 filtered resources (standard dataset v0.9) aligned to the teleology `Team4_Teleology.owl`.

| File | Content |
|---|---|
| `csv/<EType>.csv` | One UTF-8 file per leaf EType of the teleology, named after the EType it instantiates (e.g. `Lake_GID-49734.csv`; 21 files, 502 entities). The header row holds teleology property names (`has_name_GID-2@en`, `has_isLocatedIn_GID-113597`, …); the first column is `has_identifier_GID-39085`. |
| `column_mapping.csv` | Every source column → teleology property, data type and decision (aligned / removed / generated) with its reason. |
| `alignment_log.csv` | Every transformation with its count (type column absorbed by the EType, values → concept references, data types, generated identifiers). |
| `aligned_summary.csv` | Rows and columns per file, source file and filter. |
| `referential_check.csv` | Object-property values that do not point to an entity of the declared range (empty = 0 dangling references). |

Alignment rules
1. **EType** – rows are split by the value that selects the leaf EType (`level`, `feature_type`, `accommodation_type`, `service_type`); that column and `type_concept_id` are removed.
2. **Properties** – headers are teleology property names; FK columns keep the target identifier and are named after the object property (`has_offeredBy`, `has_isStopOf`, …). `@en` / `@mn` mark the language of names.
3. **Data types** – int, float, boolean (`true`/`false`), dateTime (`YYYY-MM-DDT00:00:00`), string.
4. **Values** – controlled values are replaced by the reference of their concept (`Summer_GID-81167`, `NationalPark_GID-46294`, `Dollar_GID-72443`); the activity concept is in `has_type`.
5. **Weak entities** – identifiers composed from the ER primary key: `AO-<accommodation>-<activity>-<season>`, `<route>-S<order>`.

`Hotel_GID-19355.csv`, `Restaurant_GID-22500.csv` and `FuelStation_GID-18641.csv` are empty in v0.9; they receive the OpenStreetMap records of v1.0 (same script and rules).
