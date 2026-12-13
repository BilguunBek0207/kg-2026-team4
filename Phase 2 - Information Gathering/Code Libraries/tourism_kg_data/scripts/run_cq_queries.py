"""Run the competency-question SPARQL queries on the KG and save queries + results (ontology/cq/)."""
from rdflib import Graph

from common import ROOT

OUT = ROOT / "ontology" / "cq"
OUT.mkdir(parents=True, exist_ok=True)
PFX = """PREFIX mt: <https://w3id.org/kge-mn/tourism#>
PREFIX res: <https://w3id.org/kge-mn/tourism/resource/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

Q = {
    "CQ1": ("Which tourist attractions are located in Khuvsgul aimag, and in which soums?",
            "Khuvsgul Lake, located in a soum of Khuvsgul aimag (MN-041)", """
SELECT ?attraction ?type ?soum WHERE {
  ?a a mt:TouristAttraction ; rdfs:label ?attraction ; mt:attractionType ?type ; mt:isLocatedIn ?u .
  ?u mt:isPartOf* res:MN-041 .
  OPTIONAL { ?u a mt:Soum ; rdfs:label ?soum . }
  FILTER(lang(?attraction) = "en")
} ORDER BY ?attraction"""),
    "CQ2": ("Which ger camps and resorts are located near Khuvsgul Lake?",
            "The 5 camps the team listed at the lake (Toilogt, Nature's Door, Ashihai, Blue Pearl, Khuvsgul Eco Tour)", """
SELECT ?accommodation ?type ?capacity ?season WHERE {
  ?lake a mt:Lake ; rdfs:label "Khuvsgul Nuur"@en .
  ?attr mt:isSituatedAt ?lake .
  ?acc mt:listedNearAttraction ?attr ; rdfs:label ?accommodation ; mt:accommodationType ?type .
  OPTIONAL { ?acc mt:capacity ?capacity } OPTIONAL { ?acc mt:openSeason ?season }
  FILTER(lang(?accommodation) = "en")
} ORDER BY DESC(?capacity)"""),
    "CQ3": ("Which tour routes start in Ulaanbaatar, how many days do they take and which attractions do they visit, in order?",
            "TR-01 (20 days, 16 stops from Amarbayasgalant to Terelj) and TR-02 (10 days, 5 stops from Terelj to Erdene Zuu)", """
SELECT ?route ?days ?order ?day ?attraction WHERE {
  ?r a mt:TourRoute ; rdfs:label ?route ; mt:startsAt res:MN-1 ; mt:durationDays ?days ; mt:consistsOf ?s .
  ?s mt:stopOrder ?order ; mt:dayNumber ?day ; mt:visits ?a .
  ?a rdfs:label ?attraction . FILTER(lang(?attraction) = "en")
} ORDER BY ?route ?order"""),
    "CQ4": ("Which restaurants, accommodations and fuel stations are near Terkhiin Tsagaan Lake?",
            "Camps at the lake (5) plus restaurants and fuel stations in the area", """
SELECT ?name ?kind WHERE {
  ?attr rdfs:label "Khorgo-Terkhiin Tsagaan Nuur"@en .
  { ?x mt:listedNearAttraction ?attr ; mt:accommodationType ?kind ; rdfs:label ?name . FILTER(lang(?name) = "en") }
  UNION
  { ?x a mt:ServicePoint ; mt:serviceType ?kind ; rdfs:label ?name ; mt:isLocatedIn/mt:isPartOf* ?aimag .
    ?attr mt:isLocatedIn/mt:isPartOf* ?aimag . ?aimag a mt:Aimag . }
}"""),
    "CQ5": ("Which other accommodations in the same soum as Toilogt camp offer horse riding, and what is their capacity?",
            "Nature's Door Camp (90) and Blue Pearl Ger Camp (60), both in Alag-Erdene soum", """
SELECT ?other ?soum ?capacity WHERE {
  ?mine rdfs:label "Toilogt Eco Ger Camp"@en ; mt:isLocatedIn ?u .
  ?u a mt:Soum ; rdfs:label ?soum .
  ?o a mt:Accommodation ; mt:isLocatedIn ?u ; rdfs:label ?other ; mt:provides ?offer .
  ?offer mt:ofActivity/rdfs:label "Horse Riding"@en .
  OPTIONAL { ?o mt:capacity ?capacity }
  FILTER(?o != ?mine && lang(?other) = "en")
} ORDER BY DESC(?capacity)"""),
    "CQ6": ("How many lakes, mountains and rivers are recorded in each aimag?",
            "A count per aimag and feature type (e.g. Uvs: 4 lakes)", """
SELECT ?aimag ?featureType (COUNT(?f) AS ?n) WHERE {
  ?f a mt:GeographicFeature ; mt:featureType ?featureType ; mt:isLocatedIn/mt:isPartOf* ?a .
  ?a a mt:Aimag ; rdfs:label ?aimag . FILTER(lang(?aimag) = "en")
} GROUP BY ?aimag ?featureType ORDER BY ?aimag ?featureType"""),
    "CQ7": ("Which activities can be done at Khuvsgul Lake in summer, who offers them and at what price?",
            "Horse riding (Blue Pearl 8 USD/h; Toilogt; Nature's Door), boating/kayaking (Blue Pearl 12 USD; Toilogt; Nature's Door), fishing and hiking", """
SELECT ?activity ?provider ?price ?currency WHERE {
  ?lake a mt:Lake ; rdfs:label "Khuvsgul Nuur"@en .
  ?o mt:takesPlaceAt ?lake ; mt:season "summer" ; mt:ofActivity/rdfs:label ?activity ; mt:offeredBy ?acc .
  ?acc rdfs:label ?provider .
  OPTIONAL { ?o mt:price ?price ; mt:currency ?currency }
  FILTER(lang(?activity) = "en" && lang(?provider) = "en")
} ORDER BY ?activity ?provider"""),
    "CQ8": ("Which aimag has the largest number of accommodations and service points per tourist attraction?",
            "Umnugovi has the most accommodations (14); a ratio per attraction for each aimag", """
SELECT ?aimag (COUNT(DISTINCT ?acc) AS ?accommodations) (COUNT(DISTINCT ?sp) AS ?services)
       (COUNT(DISTINCT ?attr) AS ?attractions) WHERE {
  ?a a mt:Aimag ; rdfs:label ?aimag . FILTER(lang(?aimag) = "en")
  OPTIONAL { ?acc a mt:Accommodation ; mt:isLocatedIn/mt:isPartOf* ?a . }
  OPTIONAL { ?sp a mt:ServicePoint ; mt:isLocatedIn/mt:isPartOf* ?a . }
  OPTIONAL { ?attr a mt:TouristAttraction ; mt:isLocatedIn/mt:isPartOf* ?a . }
} GROUP BY ?aimag HAVING (COUNT(DISTINCT ?acc) > 0) ORDER BY DESC(?accommodations)"""),
}


def main():
    g = Graph()
    g.parse(ROOT / "ontology" / "mntourism-kg.ttl")
    # materialise subclass typing (RDFS) so that mt:Accommodation matches TouristCamp etc.
    g.update(PFX + """INSERT { ?x a ?sup } WHERE { ?x a ?c . ?c rdfs:subClassOf+ ?sup . FILTER(isIRI(?sup)) }""")
    # materialise inverse properties (owl:inverseOf) used in the queries
    g.update(PFX + """PREFIX owl: <http://www.w3.org/2002/07/owl#>
INSERT { ?o ?inv ?s } WHERE { ?inv owl:inverseOf ?p . ?s ?p ?o }""")
    allq = [PFX]
    summary = ["# Competency-question queries and results\n"]
    import json
    out = {}
    for cq, (text, expected, q) in Q.items():
        res = list(g.query(PFX + q))
        out[cq] = {"question": text, "expected": expected, "rows": [[None if v is None else str(v) for v in r] for r in res],
                   "columns": [str(v) for v in res[0].labels] if res else []}
        allq.append(f"# {cq}: {text}\n# Expected: {expected}{q}\n")
        summary.append(f"\n## {cq}: {text}\n\nExpected: {expected}\n\nActual rows: {len(res)}\n")
        if res:
            cols = [str(v) for v in res[0].labels]
            summary.append("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols))
            for row in res[:15]:
                summary.append("| " + " | ".join("" if v is None else str(v) for v in row) + " |")
            if len(res) > 15:
                summary.append(f"\n... {len(res) - 15} more rows")
        print(f"{cq}: {len(res)} rows")
    (OUT / "cq_queries.rq").write_text("\n".join(allq), encoding="utf-8")
    (OUT / "cq_results.md").write_text("\n".join(summary), encoding="utf-8")
    (OUT / "cq_results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
