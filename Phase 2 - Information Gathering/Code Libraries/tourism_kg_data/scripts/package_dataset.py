"""Step 7 - Package the Standard Dataset for submission in several formats.

dist/Team4_Standard_Dataset/
  csv/       one CSV per EType (UTF-8)
  json/      same records as JSON arrays
  geojson/   spatial ETypes (aimag/soum polygons, attraction and feature points)
  metadata/  datapackage.json (Frictionless), data_dictionary, sources, cq_coverage, corrections, quality report
  README.md
"""
import json
import shutil
from datetime import date

import pandas as pd
from shapely.geometry import mapping, shape

from common import DOCS, ETYPE_DIR, RAW, ROOT

OUT = ROOT / "dist" / "Team4_Standard_Dataset"
ETYPES = {
    "administrative_unit": ("AdministrativeUnit", "unit_id", "Aimags, the capital, soums and districts of Mongolia"),
    "tourist_attraction": ("TouristAttraction", "attraction_id", "Places visited by tourists"),
    "geographic_feature": ("GeographicFeature", "feature_id", "Natural features: lakes, rivers, ranges, deserts"),
    "accommodation": ("Accommodation", "accommodation_id", "Ger camps, resorts, lodges, hotels"),
    "service_point": ("ServicePoint", "service_id", "Restaurants, cafes, fuel stations"),
    "activity": ("Activity", "activity_id", "Types of tourist activity"),
    "activity_offer": ("ActivityOffer", None, "Activity offered by an accommodation in a season (weak entity)"),
    "tour_route": ("TourRoute", "route_id", "Predefined multi-day tour routes"),
    "route_stop": ("RouteStop", None, "Ordered stops of a tour route (weak entity)"),
}
PK = {"activity_offer": ["accommodation_id", "activity_id", "season"], "route_stop": ["route_id", "stop_order"]}
FK = {
    "administrative_unit": [("part_of_unit_id", "administrative_unit", "unit_id")],
    "tourist_attraction": [("located_in_unit_id", "administrative_unit", "unit_id"),
                           ("situated_at_feature_id", "geographic_feature", "feature_id")],
    "geographic_feature": [("located_in_unit_id", "administrative_unit", "unit_id")],
    "accommodation": [("located_in_unit_id", "administrative_unit", "unit_id")],
    "service_point": [("located_in_unit_id", "administrative_unit", "unit_id")],
    "activity_offer": [("accommodation_id", "accommodation", "accommodation_id"), ("activity_id", "activity", "activity_id"),
                       ("feature_id", "geographic_feature", "feature_id")],
    "tour_route": [("start_unit_id", "administrative_unit", "unit_id")],
    "route_stop": [("route_id", "tour_route", "route_id"), ("attraction_id", "tourist_attraction", "attraction_id")],
}
NUMERIC = {"area_km2", "latitude", "longitude", "elevation_m", "capacity", "price", "duration_hours", "duration_days",
           "stop_order", "day_number", "entrance_fee"}


def ftype(col, s):
    if col in NUMERIC:
        return "number" if col not in ("capacity", "stop_order", "day_number", "duration_days") else "integer"
    if col == "verified":
        return "boolean"
    return "string"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    for d in ("csv", "json", "geojson", "metadata"):
        (OUT / d).mkdir(parents=True)
    dd = pd.read_csv(DOCS / "data_dictionary.csv", dtype=str, keep_default_na=False)
    desc = {(r.file.replace(".csv", ""), r.property): r.description for r in dd.itertuples()}

    resources = []
    tables = {}
    for name, (etype, pk, title) in ETYPES.items():
        df = pd.read_csv(ETYPE_DIR / f"{name}.csv", dtype=str, keep_default_na=False)
        tables[name] = df
        shutil.copy(ETYPE_DIR / f"{name}.csv", OUT / "csv" / f"{name}.csv")
        recs = []
        for r in df.to_dict("records"):
            o = {}
            for k, v in r.items():
                if v == "":
                    o[k] = None
                elif k in NUMERIC:
                    o[k] = float(v) if "." in v else int(v)
                elif k == "verified":
                    o[k] = v == "True"
                else:
                    o[k] = v
            recs.append(o)
        (OUT / "json" / f"{name}.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
        schema = {"fields": [{"name": c, "type": ftype(c, df[c]), "description": desc.get((name, c), "")}
                             for c in df.columns],
                  "primaryKey": PK.get(name, [pk])}
        if name in FK:
            schema["foreignKeys"] = [{"fields": f, "reference": {"resource": r, "fields": k}} for f, r, k in FK[name]]
        resources.append({"name": name, "title": etype, "description": title, "path": f"csv/{name}.csv",
                          "format": "csv", "encoding": "utf-8", "rows": len(df), "schema": schema})

    # GeoJSON: administrative units with polygons, point layers
    polys = {}
    for lvl in ("ADM1", "ADM2"):
        g = json.loads((RAW / "boundaries" / f"geoBoundaries-MNG-{lvl}_simplified.geojson").read_text())
        for f in g["features"]:
            polys[f["properties"]["shapeID"]] = f["geometry"]
    au = tables["administrative_unit"]
    feats = [{"type": "Feature", "geometry": polys.get(r["source_id"]),
              "properties": {k: (v or None) for k, v in r.items() if k not in ("latitude", "longitude")}}
             for r in au.to_dict("records")]
    (OUT / "geojson" / "administrative_unit.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False), encoding="utf-8")
    for name in ("tourist_attraction", "geographic_feature", "accommodation", "service_point"):
        df = tables[name]
        df = df[(df["latitude"] != "") & (df["longitude"] != "")] if len(df) else df
        if not len(df):
            continue
        fs = [{"type": "Feature",
               "geometry": {"type": "Point", "coordinates": [float(r["longitude"]), float(r["latitude"])]},
               "properties": {k: (v or None) for k, v in r.items() if k not in ("latitude", "longitude")}}
              for r in df.to_dict("records")]
        (OUT / "geojson" / f"{name}.geojson").write_text(
            json.dumps({"type": "FeatureCollection", "features": fs}, ensure_ascii=False), encoding="utf-8")

    sources = [
        {"name": "geoBoundaries gbOpen MNG ADM1/ADM2", "path": "https://www.geoboundaries.org", "license": "CC BY 4.0",
         "used_for": "AdministrativeUnit"},
        {"name": "Natural Earth 1:10m", "path": "https://www.naturalearthdata.com", "license": "Public domain",
         "used_for": "GeographicFeature"},
        {"name": "Team 4 data production (placeandresort.csv)", "path": "team-produced", "license": "CC BY 4.0 (team)",
         "used_for": "Accommodation, TouristAttraction"},
        {"name": "OpenStreetMap via Overpass API (script ready)", "path": "https://www.openstreetmap.org", "license": "ODbL 1.0",
         "used_for": "Accommodation, ServicePoint, TouristAttraction, GeographicFeature"},
        {"name": "GeoNames MN dump (script ready)", "path": "https://www.geonames.org", "license": "CC BY 4.0",
         "used_for": "GeographicFeature"},
        {"name": "Wikidata SPARQL (script ready)", "path": "https://www.wikidata.org", "license": "CC0",
         "used_for": "TouristAttraction, GeographicFeature"},
    ]
    pd.DataFrame(sources).to_csv(OUT / "metadata" / "sources.csv", index=False)
    pkg = {"profile": "tabular-data-package", "name": "mongolian-tourism-kg-standard-dataset",
           "title": "Mongolian Tourism Knowledge Graph - Standard Dataset (Phase 2, Information Gathering)",
           "version": "0.8", "created": date.today().isoformat(),
           "contributors": [{"title": "Baasansuren", "role": "Project Manager, Data Scientist"},
                            {"title": "Bilguun", "role": "Domain Expert, Knowledge Engineer"}],
           "licenses": [{"name": "ODC-ODbL-1.0", "title": "Open Database License (inherits OSM/ODbL when OSM data are added)"}],
           "sources": [{"title": s["name"], "path": s["path"]} for s in sources],
           "resources": resources}
    (OUT / "metadata" / "datapackage.json").write_text(json.dumps(pkg, indent=1, ensure_ascii=False), encoding="utf-8")
    for f in ("data_dictionary.csv", "dataset_summary.csv", "cq_coverage.csv", "corrections_log.csv", "quality_report.md"):
        shutil.copy(DOCS / f, OUT / "metadata" / f)
    shutil.copy(RAW / "retrieval_log.json", OUT / "metadata" / "retrieval_log.json")
    print(f"packaged -> {OUT}")


if __name__ == "__main__":
    main()
