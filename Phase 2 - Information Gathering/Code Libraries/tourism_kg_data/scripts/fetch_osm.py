"""Step 3 - OpenStreetMap (ODbL) via the Overpass API.

One query per entity group; raw JSON responses are stored unchanged in data/raw/osm/.
Ways/relations are returned with their centre point (`out center`) so every element has a lat/lon.
"""
import json
import time

from common import RAW, http_post, log_retrieval

MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

HEAD = '[out:json][timeout:300];\narea["ISO3166-1"="MN"][admin_level=2]->.mn;\n'

QUERIES = {
    # Accommodation / Resort
    "accommodation": """(
  nwr["tourism"~"^(hotel|motel|guest_house|hostel|camp_site|chalet|alpine_hut|apartment|wilderness_hut)$"](area.mn);
  nwr["leisure"="resort"](area.mn);
);
out center tags;""",
    # Destinations / attractions
    "attractions": """(
  nwr["tourism"~"^(attraction|museum|viewpoint|gallery|zoo|theme_park|artwork)$"](area.mn);
  nwr["historic"~"^(monument|memorial|archaeological_site|ruins|castle|monastery|stone|tomb|city_gate|fort)$"](area.mn);
  nwr["amenity"="monastery"](area.mn);
  nwr["amenity"="place_of_worship"]["religion"="buddhist"](area.mn);
);
out center tags;""",
    # Restaurants / cafes
    "food": """(
  nwr["amenity"~"^(restaurant|cafe|fast_food|pub|bar)$"](area.mn);
);
out center tags;""",
    # Fuel + transport services
    "transport_services": """(
  nwr["amenity"~"^(fuel|bus_station|car_rental|taxi)$"](area.mn);
  nwr["aeroway"="aerodrome"](area.mn);
  nwr["railway"~"^(station|halt)$"](area.mn);
);
out center tags;""",
    # Named natural features
    "natural_features": """(
  nwr["natural"~"^(peak|volcano|spring|hot_spring|cave_entrance|glacier|dune|valley|gorge|cliff|rock|saddle)$"]["name"](area.mn);
  nwr["natural"="water"]["name"](area.mn);
  nwr["waterway"="waterfall"](area.mn);
  nwr["amenity"="spa"](area.mn);
);
out center tags;""",
    # Rivers (way segments, aggregated by name later)
    "rivers": """(
  way["waterway"="river"]["name"](area.mn);
);
out center tags;""",
    # Protected areas / national parks
    "protected_areas": """(
  nwr["boundary"~"^(protected_area|national_park)$"](area.mn);
  nwr["leisure"="nature_reserve"](area.mn);
);
out center tags;""",
    # Main road network: one derived row per way with its length in metres
    "roads": """way["highway"~"^(motorway|trunk|primary|secondary)$"](area.mn);
convert road ::id=id(), highway=t["highway"], ref=t["ref"], name=t["name"], name_en=t["name:en"],
  surface=t["surface"], length_m=length();
out;""",
}


def run(name, body):
    q = HEAD + body
    for url in MIRRORS:
        try:
            print(f"[osm] {name}: querying {url}")
            r = http_post(url, {"data": q}, retries=2)
            return r.json(), url
        except Exception as e:  # try next mirror
            print(f"[osm] {name}: mirror failed ({e})")
    raise RuntimeError(f"All Overpass mirrors failed for {name}")


def main(only=None):
    out = RAW / "osm"
    out.mkdir(parents=True, exist_ok=True)
    files, total = [], 0
    for name, body in QUERIES.items():
        if only and name not in only:
            continue
        f = out / f"osm_{name}.json"
        data, used = run(name, body)
        f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        (out / f"osm_{name}.overpassql").write_text(HEAD + body, encoding="utf-8")
        n = len(data.get("elements", []))
        total += n
        files.append(f)
        print(f"[osm] {name}: {n} elements")
        time.sleep(5)  # be polite to the public Overpass servers
    log_retrieval("OpenStreetMap (Overpass API)", MIRRORS[0], files, rows=total)


if __name__ == "__main__":
    main()
