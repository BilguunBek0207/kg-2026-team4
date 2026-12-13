"""Step 1b - Natural Earth 1:10m vector data (public domain), clipped to Mongolia.

Lakes, rivers, mountain ranges / deserts (geography regions), populated places, roads, airports.
"""
import json

from shapely.geometry import shape
from shapely.ops import unary_union

from common import RAW, http_get, log_retrieval

BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson"
LAYERS = ["ne_10m_lakes", "ne_10m_rivers_lake_centerlines", "ne_10m_geography_regions_polys",
          "ne_10m_populated_places_simple", "ne_10m_roads", "ne_10m_airports"]


def main():
    out = RAW / "naturalearth"
    out.mkdir(parents=True, exist_ok=True)
    adm1 = json.loads((RAW / "boundaries" / "geoBoundaries-MNG-ADM1_simplified.geojson").read_text())
    mn = unary_union([shape(f["geometry"]) for f in adm1["features"]])
    files, total = [], 0
    for layer in LAYERS:
        print(f"[naturalearth] {layer}")
        d = http_get(f"{BASE}/{layer}.geojson").json()
        feats = [f for f in d["features"] if f.get("geometry") and shape(f["geometry"]).intersects(mn)]
        if layer == "ne_10m_geography_regions_polys":  # drop continent-scale regions
            feats = [f for f in feats if f["properties"].get("NAME") not in ("ASIA", "SIBERIA")]
        f = out / f"{layer}_MN.geojson"
        f.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False), encoding="utf-8")
        files.append(f)
        total += len(feats)
        print(f"   {len(feats)} features in Mongolia")
    log_retrieval("Natural Earth 1:10m", BASE, files, rows=total)


if __name__ == "__main__":
    main()
