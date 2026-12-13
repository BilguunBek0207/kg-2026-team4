"""Team 4 - Phase 4 evaluation of the knowledge teleontology, the teleology and the aligned datasets.

1. Protégé / DI-platform guidelines (IRI, Entity_GID_1, isEtype, has_ prefix, allowed datatypes)
2. Language check: every teleology element has a language-resource concept (conceptId, labels en/mn, gloss)
3. Coverage (L20): teleontology vs CQs and vs the reference ontologies selected in Phase 1
4. Alignment test: aligned CSVs loaded as RDF with the teleology vocabulary, OWL 2 RL closure (owlrl),
   consistency checks, and the eight CQs as SPARQL queries
Outputs: ../evaluation/
Usage: python evaluate.py [path to owlrl package dir]
"""
import csv
import json
import sys
from pathlib import Path

if len(sys.argv) > 1:
    sys.path.insert(0, sys.argv[1])
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

import spec
from build_phase4 import AD, ETG, KT, Model, aligned_file, load_language, XSD_OF

EV = KT / "evaluation"
EV.mkdir(parents=True, exist_ok=True)
RES = Namespace("https://w3id.org/kge-mn/tourism/resource/")
ALLOWED_DT = {XSD.int, XSD.float, XSD.long, XSD.string, XSD.dateTime, XSD.boolean}
_, lang = load_language()
m = Model(lang)
TELEONT = Graph().parse(KT / "teleontology" / "Team4_Knowledge_Teleontology.owl", format="xml")
TELEOL = Graph().parse(KT / "teleontology" / "Team4_Teleology.owl", format="xml")
report = {}


# ------------------------------------------------------------------ 1 + 2. guideline and language checks
def checks(g, name):
    classes = [c for c in g.subjects(RDF.type, OWL.Class) if not isinstance(c, BNode)]
    props = [p for t in (OWL.ObjectProperty, OWL.DatatypeProperty) for p in g.subjects(RDF.type, t)]
    root = ETG["Entity_GID_1"]
    def under_root(c):
        seen = set()
        while c != root:
            sup = [s for s in g.objects(c, RDFS.subClassOf) if not isinstance(s, BNode)]
            if not sup or c in seen:
                return False
            seen.add(c)
            c = sup[0]
        return True
    res = {
        "classes": len(classes), "object properties": len(list(g.subjects(RDF.type, OWL.ObjectProperty))),
        "data properties": len(list(g.subjects(RDF.type, OWL.DatatypeProperty))),
        "elements in namespace etype#": sum(str(x).startswith(str(ETG)) for x in classes + props),
        "classes under Entity_GID_1": sum(under_root(c) for c in classes),
        "classes with isEtype=true^^xsd:boolean": sum((c, ETG.isEtype, Literal(True, datatype=XSD.boolean)) in g for c in classes),
        "properties named has_*": sum(str(p).split("#")[1].startswith("has_") for p in props),
        "data property ranges in allowed set": sum(all(r in ALLOWED_DT for r in g.objects(p, RDFS.range))
                                                   for p in g.subjects(RDF.type, OWL.DatatypeProperty)),
        "elements with conceptId": sum(bool(list(g.objects(x, ETG.conceptId))) for x in classes + props),
        "elements with UKC GID": sum(bool(list(g.objects(x, ETG.ukcGID))) for x in classes + props),
        "elements with label en+mn": sum({l.language for l in g.objects(x, RDFS.label)} >= {"en", "mn"} for x in classes + props),
        "elements with gloss en+mn": sum({l.language for l in g.objects(x, RDFS.comment)} >= {"en", "mn"} for x in classes + props),
        "elements with a reference match": sum(any(True for k in (SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch)
                                                   for _ in g.objects(x, k)) for x in classes + props),
    }
    res["total elements"] = len(classes) + len(props)
    report[name] = res
    return res


checks(TELEONT, "knowledge teleontology")
checks(TELEOL, "teleology")

# serialisations: the .owl (RDF/XML, for Protégé) and the .ttl must hold the same graph
from rdflib.compare import isomorphic
report["owl == ttl (graph isomorphism)"] = {
    f: isomorphic(Graph().parse(KT / "teleontology" / f"{f}.owl", format="xml"),
                  Graph().parse(KT / "teleontology" / f"{f}.ttl", format="turtle"))
    for f in ("Team4_Knowledge_Teleontology", "Team4_Teleology")}

# every EType concept of the language resource (Kind EType / SubType / GeneralEType) is an EType of the teleontology
lr_etypes = {k for k, c in lang.items() if c["kind"] in ("EType", "SubType", "GeneralEType")}
t_names = {e[0] for e in spec.ETYPES}
report["language resource EType concepts in the teleontology"] = {
    "covered": f"{len(lr_etypes & t_names)}/{len(lr_etypes)}",
    "not covered": sorted(lr_etypes - t_names)}
t_classes = [c for c in TELEONT.subjects(RDF.type, OWL.Class) if not isinstance(c, BNode)]
def depth(c):
    d = 0
    while c != ETG["Entity_GID_1"]:
        c = next(s for s in TELEONT.objects(c, RDFS.subClassOf) if not isinstance(s, BNode))
        d += 1
    return d

def satisfiability(g):
    """OWL 2 RL test of class satisfiability: one test individual per class, closure, then look for an
    individual that falls into two classes of the same AllDisjointClasses axiom (or into owl:Nothing)."""
    try:
        import owlrl
    except ImportError:
        return "owlrl not installed - skipped"
    from rdflib.collection import Collection
    t = Graph()
    for x in g:
        t.add(x)
    cls = [c for c in t.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)]
    TST = Namespace("urn:team4:test:")
    for i, c in enumerate(cls):
        t.add((TST[f"i{i}"], RDF.type, c))
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics, axiomatic_triples=False, datatype_axioms=False).expand(t)
    groups = [set(Collection(t, l)) for b in t.subjects(RDF.type, OWL.AllDisjointClasses) for l in t.objects(b, OWL.members)]
    bad = sorted({str(c).split("#")[1] for i, c in enumerate(cls)
                  if any(len(set(t.objects(TST[f"i{i}"], RDF.type)) & grp) > 1 for grp in groups)
                  or (TST[f"i{i}"], RDF.type, OWL.Nothing) in t})
    return {"classes tested": len(cls), "disjointness axioms": len(groups), "unsatisfiable classes": bad}


report["class satisfiability (OWL 2 RL)"] = {"knowledge teleontology": satisfiability(TELEONT),
                                             "teleology": satisfiability(TELEOL)}

report["hierarchy"] = {"max depth below Entity_GID_1": max(map(depth, t_classes)),
                       "general ETypes": sum(1 for e in spec.ETYPES if not e[3] and e[0] not in spec.SUBTYPE_NAMES),
                       "leaf ETypes in the teleology": len(m.leaves()),
                       "specific sub-ETypes (teleontology only)": len(spec.SUBTYPE_NAMES)}

# ------------------------------------------------------------------ 3. coverage
def matched(names, kinds=("exact", "close")):
    out = set()
    for n in names:
        e = next((x for x in spec.ETYPES if x[0] == n), None)
        p = next((x for x in spec.OBJ_PROPS + spec.DATA_PROPS if x[0] == n), None)
        ms = e[4] if e else p[6]
        out |= {ref for k, ref in ms if k in kinds}
    return out

T_E = {e[0] for e in spec.ETYPES}
T_P = {p[0] for p in spec.OBJ_PROPS + spec.DATA_PROPS}
cq_p = set().union(*map(set, spec.CQ_PROPS.values()))
ro_e_hit = set(spec.RO_ETYPES) & matched(T_E, ("exact", "close", "broad"))
ro_p_hit = set(spec.RO_PROPS) & matched(T_P, ("exact", "close", "broad"))
cov = [
    ("Teleontology vs CQs - ETypes", "Cov_E(CQ_E)", len(spec.CQ_ETYPES & T_E), len(spec.CQ_ETYPES)),
    ("Teleontology vs CQs - properties", "Cov_p(CQ_p)", len(cq_p & T_P), len(cq_p)),
    ("Teleontology vs reference ontologies - ETypes", "Cov_E(RO_E)", len(ro_e_hit), len(spec.RO_ETYPES)),
    ("Teleontology vs reference ontologies - properties", "Cov_p(RO_p)", len(ro_p_hit), len(spec.RO_PROPS)),
    ("ETypes with an exact/close reference match", "|T_E aligned| / |T_E|",
     sum(bool([1 for k, _ in e[4] if k in ("exact", "close")]) for e in spec.ETYPES), len(spec.ETYPES)),
    ("Properties with an exact/close reference match", "|T_p aligned| / |T_p|",
     sum(bool([1 for k, _ in p[6] if k in ("exact", "close")]) for p in spec.OBJ_PROPS + spec.DATA_PROPS), len(T_P)),
]
with open(EV / "coverage.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["measure", "formula", "matched", "total", "coverage"])
    for a, b, x, n in cov:
        w.writerow([a, b, x, n, f"{x / n:.2f}"])
report["coverage"] = {a: f"{x}/{n} = {x / n:.2f}" for a, b, x, n in cov}
report["RO ETypes not covered"] = sorted(set(spec.RO_ETYPES) - ro_e_hit)
report["RO properties not covered"] = sorted(set(spec.RO_PROPS) - ro_p_hit)

# ------------------------------------------------------------------ 4. alignment test (aligned CSV -> RDF)
inst = Graph()
inst.bind("etg", ETG)
inst.bind("res", RES)
pmap = {}
for p in spec.OBJ_PROPS:
    pmap[m.pname(p[0])] = ("obj", None)
for p in spec.DATA_PROPS:
    pmap[m.pname(p[0])] = ("dat", XSD_OF[p[3]])
for leaf in m.leaves():
    path = AD / "csv" / aligned_file(m, leaf)
    for r in csv.DictReader(open(path, encoding="utf-8")):
        s = RES[r[m.pname("identifier")]]
        inst.add((s, RDF.type, m.C(leaf)))
        for col, v in r.items():
            if not v:
                continue
            base, _, tag = col.partition("@")
            kind, dt = pmap[base]
            if kind == "obj":
                inst.add((s, ETG[base], RES[v]))
            elif tag:
                inst.add((s, ETG[base], Literal(v)))       # xsd:string range: the language is kept in the column name
                if tag == "en":
                    inst.add((s, RDFS.label, Literal(v, lang="en")))
            else:
                inst.add((s, ETG[base], Literal(v, datatype=dt)))
inst.serialize(EV / "alignment_check_instances.ttl", format="turtle")
asserted = len(inst)

closure = Graph()
for t in TELEOL:
    closure.add(t)
for t in inst:
    closure.add(t)
reasoning = {"asserted instance triples": asserted}
try:
    import owlrl
    before = len(closure)
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics, axiomatic_triples=False, datatype_axioms=False).expand(closure)
    reasoning["reasoner"] = "owlrl " + getattr(owlrl, "__version__", "") + " (OWL 2 RL)"
    reasoning["inferred triples"] = len(closure) - before
    leaves = [m.C(l) for l in m.leaves()]
    multi = [s for s in set(inst.subjects(RDF.type, None))
             if len([c for c in closure.objects(s, RDF.type) if c in leaves]) > 1]
    same = [(a, b) for a, b in closure.subject_objects(OWL.sameAs) if a != b and isinstance(a, URIRef)]
    nothing = list(closure.subjects(RDF.type, OWL.Nothing))
    reasoning["individuals in two disjoint leaf ETypes"] = len(multi)
    reasoning["owl:sameAs between distinct individuals (functional-property clash)"] = len(same)
    reasoning["instances of owl:Nothing"] = len(nothing)
    # range check: object-property values typed with a leaf inside the declared range
    bad = 0
    for p in spec.OBJ_PROPS:
        ok = {m.C(l) for l in m.leaves_under(p[3])}
        for s, o in inst.subject_objects(m.P(p[0])):
            if not ok & set(closure.objects(o, RDF.type)):
                bad += 1
    reasoning["object-property values outside the declared range"] = bad
    reasoning["consistent"] = not (multi or same or nothing or bad)
except ImportError:
    reasoning["reasoner"] = "owlrl not installed - closure skipped"
report["reasoning"] = reasoning

P = lambda n: "etg:" + m.pname(n)
C = lambda n: "etg:" + m.cname(n)
PFX = f"PREFIX etg: <{ETG}>\nPREFIX res: <{RES}>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n"
CQS = {
 "CQ1": ("Which tourist attractions are located in Khuvsgul aimag, and in which soums?", 1, f"""
SELECT ?attraction ?type ?soum WHERE {{
  ?a a {C('TouristAttraction')} ; rdfs:label ?attraction ; {P('type')} ?type ; {P('isLocatedIn')} ?u .
  ?u {P('isPartOf')}* res:MN-041 .
  OPTIONAL {{ ?u a {C('Soum')} ; rdfs:label ?soum . }}
}} ORDER BY ?attraction"""),
 "CQ2": ("Which ger camps and resorts are located near Khuvsgul Lake?", 5, f"""
SELECT DISTINCT ?accommodation ?class ?capacity ?season WHERE {{
  ?lake a {C('Lake')} ; rdfs:label "Khuvsgul Nuur"@en .
  ?attr {P('isSituatedAt')} ?lake .
  ?acc {P('listedNear')} ?attr ; rdfs:label ?accommodation ; a ?class .
  ?class rdfs:subClassOf etg:Entity_GID_1 . FILTER(?class != etg:Entity_GID_1)
  OPTIONAL {{ ?acc {P('capacity')} ?capacity }} OPTIONAL {{ ?acc {P('openSeason')} ?season }}
}} ORDER BY DESC(?capacity)"""),
 "CQ3": ("Which tour routes start in Ulaanbaatar, how many days do they take and which attractions do they visit, in order?", 21, f"""
SELECT ?route ?days ?order ?day ?attraction WHERE {{
  ?r a {C('TourRoute')} ; rdfs:label ?route ; {P('startsAt')} res:MN-1 ; {P('durationInDays')} ?days ; {P('consistsOf')} ?s .
  ?s {P('stopOrder')} ?order ; {P('day')} ?day ; {P('visits')} ?a .
  ?a rdfs:label ?attraction .
}} ORDER BY ?route ?order"""),
 "CQ4": ("Which restaurants, accommodations and fuel stations are near Terkhiin Tsagaan Lake, and what are their opening hours?", 5, f"""
SELECT DISTINCT ?name ?class ?hours WHERE {{
  ?attr rdfs:label "Khorgo-Terkhiin Tsagaan Nuur"@en .
  {{ ?x {P('listedNear')} ?attr ; rdfs:label ?name ; a ?class . ?class rdfs:subClassOf etg:Entity_GID_1 . FILTER(?class != etg:Entity_GID_1) }}
  UNION
  {{ VALUES ?class {{ {C('Restaurant')} {C('FuelStation')} }}
     ?x a ?class ; rdfs:label ?name ; {P('isLocatedIn')}/{P('isPartOf')}* ?aimag .
     ?attr {P('isLocatedIn')}/{P('isPartOf')}* ?aimag . ?aimag a {C('Aimag')} .
     OPTIONAL {{ ?x {P('openingHours')} ?hours }} }}
}}"""),
 "CQ5": ("Which other accommodations in the same soum as my camp (Toilogt) offer horse riding, and what is their capacity?", 2, f"""
SELECT DISTINCT ?other ?soum ?capacity WHERE {{
  ?mine rdfs:label "Toilogt Eco Ger Camp"@en ; {P('isLocatedIn')} ?u .
  ?u a {C('Soum')} ; rdfs:label ?soum .
  ?o {P('isLocatedIn')} ?u ; rdfs:label ?other ; {P('provides')} ?offer .
  ?offer {P('ofActivity')}/{P('type')} ?t . FILTER(str(?t) = "HorseRiding_GID-2319")
  OPTIONAL {{ ?o {P('capacity')} ?capacity }}
  FILTER(?o != ?mine)
}} ORDER BY DESC(?capacity)"""),
 "CQ6": ("How many lakes, mountains and rivers are recorded in each aimag?", 15, f"""
SELECT ?aimag ?class (COUNT(?f) AS ?n) WHERE {{
  VALUES ?class {{ {C('Lake')} {C('River')} {C('MountainRange')} {C('Desert')} {C('Plateau')} }}
  ?f a ?class ; {P('isLocatedIn')}/{P('isPartOf')}* ?a .
  ?a a {C('Aimag')} ; rdfs:label ?aimag .
}} GROUP BY ?aimag ?class ORDER BY ?aimag ?class"""),
 "CQ7": ("Which activities can be done at Khuvsgul Lake in summer, who offers them and at what price?", 9, f"""
SELECT ?activity ?provider ?price ?currency WHERE {{
  ?lake a {C('Lake')} ; rdfs:label "Khuvsgul Nuur"@en .
  ?o {P('takesPlaceAt')} ?lake ; {P('season')} ?season ; {P('ofActivity')}/rdfs:label ?activity ; {P('offeredBy')}/rdfs:label ?provider .
  FILTER(str(?season) = "Summer_GID-81167")
  OPTIONAL {{ ?o {P('price')} ?price ; {P('currency')} ?currency }}
}} ORDER BY ?activity ?provider"""),
 "CQ8": ("Which aimag has the largest number of accommodations and service points per tourist attraction?", 7, f"""
SELECT ?aimag (COUNT(DISTINCT ?acc) AS ?accommodations) (COUNT(DISTINCT ?sp) AS ?services) (COUNT(DISTINCT ?attr) AS ?attractions) WHERE {{
  ?a a {C('Aimag')} ; rdfs:label ?aimag .
  OPTIONAL {{ VALUES ?ac {{ {C('TouristCamp')} {C('Resort')} {C('Lodge')} {C('Homestay')} {C('Hotel')} }}
             ?acc a ?ac ; {P('isLocatedIn')}/{P('isPartOf')}* ?a . }}
  OPTIONAL {{ VALUES ?sc {{ {C('Restaurant')} {C('FuelStation')} }} ?sp a ?sc ; {P('isLocatedIn')}/{P('isPartOf')}* ?a . }}
  OPTIONAL {{ ?attr a {C('TouristAttraction')} ; {P('isLocatedIn')}/{P('isPartOf')}* ?a . }}
}} GROUP BY ?aimag HAVING (COUNT(DISTINCT ?acc) > 0) ORDER BY DESC(?accommodations)"""),
 # ---- CQ9-CQ14: added after the Phase 1 feedback (time, price, service points); no Phase 2 baseline
 "CQ9": ("Which ger camps and resorts near Khuvsgul Lake are still open in September, and how many guests can they host?", None, f"""
SELECT DISTINCT ?accommodation ?season ?capacity WHERE {{
  ?lake a {C('Lake')} ; rdfs:label "Khuvsgul Nuur"@en .
  ?attr {P('isSituatedAt')} ?lake .
  ?acc {P('listedNear')} ?attr ; rdfs:label ?accommodation ; {P('openSeason')} ?season .
  OPTIONAL {{ ?acc {P('capacity')} ?capacity }}
  FILTER(xsd:integer(SUBSTR(?season, 1, 2)) <= 9 && xsd:integer(SUBSTR(?season, 4, 2)) >= 9)
}} ORDER BY DESC(?capacity)"""),
 "CQ10": ("Which accommodations are open in winter, and which activities do they offer?", None, f"""
SELECT DISTINCT ?accommodation ?season ?activity WHERE {{
  ?acc {P('openSeason')} ?season ; rdfs:label ?accommodation .
  BIND(xsd:integer(SUBSTR(?season, 1, 2)) AS ?from) BIND(xsd:integer(SUBSTR(?season, 4, 2)) AS ?to)
  FILTER((?from <= 1 && ?to >= 12) || ?from > ?to)
  OPTIONAL {{ ?acc {P('provides')} ?o . ?o {P('season')} ?s ; {P('ofActivity')}/rdfs:label ?activity .
             FILTER(str(?s) = "Winter_GID-81169") }}
}} ORDER BY ?accommodation"""),
 "CQ11": ("For each activity offered at Khuvsgul Lake, what are the lowest and the highest prices, and in which currency?", None, f"""
SELECT ?activity ?currency (MIN(?price) AS ?lowest) (MAX(?price) AS ?highest) (COUNT(?o) AS ?offers) WHERE {{
  ?lake a {C('Lake')} ; rdfs:label "Khuvsgul Nuur"@en .
  ?o {P('takesPlaceAt')} ?lake ; {P('ofActivity')}/rdfs:label ?activity ; {P('price')} ?price ; {P('currency')} ?currency .
}} GROUP BY ?activity ?currency ORDER BY ?activity"""),
 "CQ12": ("Which activity offers in summer cost less than 10 USD, how long do they take and who offers them?", None, f"""
SELECT ?activity ?provider ?price ?hours WHERE {{
  ?o {P('season')} ?s ; {P('price')} ?price ; {P('currency')} ?cur ;
     {P('ofActivity')}/rdfs:label ?activity ; {P('offeredBy')}/rdfs:label ?provider .
  FILTER(str(?s) = "Summer_GID-81167" && str(?cur) = "Dollar_GID-72443" && ?price < 10)
  OPTIONAL {{ ?o {P('durationInHours')} ?hours }}
}} ORDER BY ?price ?activity"""),
 "CQ13": ("Which restaurants and fuel stations in the soum of Terkhiin Tsagaan Lake are open after 20:00?", None, f"""
SELECT DISTINCT ?name ?class ?hours WHERE {{
  ?attr rdfs:label "Khorgo-Terkhiin Tsagaan Nuur"@en ; {P('isLocatedIn')} ?soum .
  VALUES ?class {{ {C('Restaurant')} {C('FuelStation')} }}
  ?x a ?class ; rdfs:label ?name ; {P('isLocatedIn')} ?soum ; {P('openingHours')} ?hours .
  FILTER(CONTAINS(?hours, "24/7") || REGEX(?hours, "-(2[0-4]|00):"))
}}"""),
 "CQ14": ("Which soums with a tourist attraction have no fuel station and no medical point?", None, f"""
SELECT DISTINCT ?soum (COUNT(DISTINCT ?attr) AS ?attractions) WHERE {{
  ?attr a {C('TouristAttraction')} ; {P('isLocatedIn')} ?u .
  ?u a {C('Soum')} ; rdfs:label ?soum .
  FILTER NOT EXISTS {{ ?f a {C('FuelStation')} ; {P('isLocatedIn')} ?u }}
  FILTER NOT EXISTS {{ ?m a {C('MedicalPoint')} ; {P('isLocatedIn')} ?u }}
}} GROUP BY ?soum ORDER BY ?soum"""),
}
qg = closure if len(closure) > len(TELEOL) else TELEOL + inst
cq_out, md = [], ["# CQ check on the aligned datasets (teleology vocabulary)\n",
                  "Aligned CSVs loaded as RDF (`alignment_check_instances.ttl`) + teleology + OWL 2 RL closure. "
                  "Phase 2 row counts (ontology v0.8, same data) are given for comparison.\n"]
with open(EV / "cq_queries_teleology.rq", "w", encoding="utf-8") as fq:
    for cq, (q, exp, body) in CQS.items():
        fq.write(f"# {cq}: {q}\n{PFX}{body.strip()}\n\n")
        rows = list(qg.query(PFX + body))
        cq_out.append({"cq": cq, "question": q, "rows": len(rows), "phase2_rows": exp,
                       "status": ("new CQ (added after Phase 1 feedback)" if exp is None
                                  else "same as Phase 2" if len(rows) == exp else "differs")})
        md.append(f"\n## {cq}: {q}\n\nRows: {len(rows)} (Phase 2: {exp if exp is not None else 'new CQ'})\n")
        if rows:
            vars_ = [str(v) for v in rows[0].labels]
            md.append("| " + " | ".join(vars_) + " |\n|" + "---|" * len(vars_) + "\n")
            for r in rows[:12]:
                md.append("| " + " | ".join(str(r[v]).split("#")[-1] if r[v] is not None else "" for v in vars_) + " |\n")
            if len(rows) > 12:
                md.append(f"\n... {len(rows) - 12} more rows\n")
(EV / "cq_results_teleology.md").write_text("".join(md), encoding="utf-8")
with open(EV / "cq_results_teleology.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(cq_out[0]))
    w.writeheader()
    w.writerows(cq_out)
report["cq"] = cq_out
(EV / "evaluation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=1, default=str))
