"""Step 4 - Wikidata (CC0) via SPARQL: tourism-relevant places in Mongolia with coordinates."""
import json

from common import RAW, http_get, log_retrieval

ENDPOINT = "https://query.wikidata.org/sparql"

# Wikidata class -> our destination/feature type
CLASSES = {
    "Q570116": "Tourist Attraction",
    "Q473972": "Protected Area",
    "Q46169": "National Park",
    "Q23397": "Lake",
    "Q8502": "Mountain",
    "Q4022": "River",
    "Q34038": "Waterfall",
    "Q177380": "Hot Spring",
    "Q8072": "Volcano",
    "Q35509": "Cave",
    "Q25391": "Sand Dune",
    "Q150784": "Canyon",
    "Q39816": "Valley",
    "Q44613": "Monastery",
    "Q160742": "Monastery",   # abbey
    "Q5393308": "Monastery",  # Buddhist temple
    "Q33506": "Museum",
    "Q839954": "Archaeological Site",
    "Q4989906": "Monument",
    "Q9259": "World Heritage Site",
}

QUERY = """
SELECT ?item ?itemLabel ?label_mn ?label_en ?class ?lat ?lon ?adminLabel ?elev ?enwiki ?heritageLabel WHERE {
  VALUES ?class { %s }
  ?item wdt:P17 wd:Q711 ;
        wdt:P31 ?class ;
        p:P625/psv:P625 [ wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon ] .
  OPTIONAL { ?item rdfs:label ?label_mn FILTER(LANG(?label_mn) = "mn") }
  OPTIONAL { ?item rdfs:label ?label_en FILTER(LANG(?label_en) = "en") }
  OPTIONAL { ?item wdt:P131 ?admin }
  OPTIONAL { ?item wdt:P2044 ?elev }
  OPTIONAL { ?item wdt:P1435 ?heritage }
  OPTIONAL { ?enwiki schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mn". }
}
"""


def main():
    out = RAW / "wikidata"
    out.mkdir(parents=True, exist_ok=True)
    q = QUERY % " ".join(f"wd:{c}" for c in CLASSES)
    (out / "wikidata_query.rq").write_text(q, encoding="utf-8")
    print("[wikidata] running SPARQL query")
    r = http_get(ENDPOINT, params={"query": q, "format": "json"},
                 headers={"Accept": "application/sparql-results+json"})
    data = r.json()
    f = out / "wikidata_places.json"
    f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    (out / "wikidata_classes.json").write_text(json.dumps(CLASSES, indent=2), encoding="utf-8")
    n = len(data["results"]["bindings"])
    print(f"[wikidata] {n} result rows")
    log_retrieval("Wikidata (SPARQL)", ENDPOINT, [f], rows=n)


if __name__ == "__main__":
    main()
