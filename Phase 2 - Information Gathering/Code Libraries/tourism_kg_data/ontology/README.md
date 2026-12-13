# Mongolian Tourism KG – OWL ontology (v0.8)

| File | Content |
|---|---|
| `mntourism.ttl` | TBox: 26 classes, 15 object properties (incl. inverses), 30 datatype properties, alignment to schema.org, GeoNames, WGS84 and Wikidata |
| `mntourism-data.ttl` | ABox: 465 individuals generated from `data/standard/*.csv` (imports the TBox) |
| `mntourism-kg.ttl` / `.owl` | TBox and ABox in one file (Turtle and RDF/XML). **Open this one in Protégé.** |
| `mntourism_diagram.png` | Class and relationship diagram (blue = Common, green = Core, orange = Contextual Focus) |
| `cq/cq_queries.rq`, `cq/cq_results.md` | SPARQL queries for CQ1–CQ8 and their results on the current data |

Namespace: `mt: <https://w3id.org/kge-mn/tourism#>`. Individuals: `<https://w3id.org/kge-mn/tourism/resource/>`. The w3id address is a placeholder until it is registered.

## Design (from the Phase 1 ER model)

- ETypes become classes. Controlled values become subclasses: `level` gives Aimag, CapitalCity, Soum and District. `feature_type` gives Lake, River, MountainRange, Desert and Plateau. `accommodation_type` gives TouristCamp, Resort, Lodge, Homestay and Hotel. `service_type` gives Restaurant and FuelStation.
- ER relationships become object properties: isPartOf (transitive), isLocatedIn (functional), isSituatedAt, provides/offeredBy, isOfferedAs/ofActivity, consistsOf/isStopOf, visits, startsAt.
- Weak entities (ActivityOffer, RouteStop) have `someValuesFrom` restrictions, so every offer has an activity and a provider, and every stop has a route and an attraction.
- Top-level kinds and sibling subclasses are declared disjoint.
- Alignment: each class is `rdfs:subClassOf` a reference class (for example `schema:LodgingBusiness`, `schema:TouristAttraction`, `schema:LakeBodyOfWater`, `gn:Feature`, `geo:SpatialThing`). Properties are sub-properties of `schema:containedInPlace`, `geo:lat`, `geo:long`, `schema:name` and others. Wikidata links use `schema:sameAs`.
- Labels are in English and Mongolian (`@en`, `@mn`).

## Checks

- HermiT (OWL 2 DL reasoner): the ontology with all 465 individuals is **consistent**, with no unsatisfiable classes.
- SPARQL: CQ1, CQ2, CQ4, CQ6 and CQ8 return results. CQ3, CQ5 and CQ7 return 0 rows because TourRoute, RouteStop and ActivityOffer data have not been collected yet.

Rebuild with `python scripts/build_ontology.py`, then run `python scripts/run_cq_queries.py`.
