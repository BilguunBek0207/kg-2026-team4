"""Team 4 - Mongolian Tourism KG - Phase 4 Knowledge Definition.

Knowledge layer
  1. ER model -> OWL                    teleontology/Team4_ER_formalization.ttl
  2. alignment to the reference knowledge teleontologies (UKC upper level, schema.org, GeoNames, OSM, Wikidata)
                                         teleontology/Team4_Knowledge_Teleontology.owl/.ttl
  3. teleology (flat, leaf ETypes)      teleontology/Team4_Teleology.owl/.ttl
  4. revisit of the language definition language/Team4_Language_Resource_v1.1.xlsx/.csv/.ttl
Data layer
  5. dataset alignment                  ../Team4_Phase4_Aligned_Datasets/csv/<leaf etype>.csv + logs

Usage: python build_phase4.py [phase3_dir] [phase4_dir]
"""
import csv
import io
import re
import shutil
import sys
import zipfile
from collections import Counter, OrderedDict, defaultdict
from datetime import date
from pathlib import Path

import openpyxl
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

import spec

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:] if Path(sys.argv[0]).stem == "build_phase4" else []
PHASE4 = Path(ARGS[1]) if len(ARGS) > 1 else HERE.parents[1]
PHASE3 = Path(ARGS[0]) if ARGS else PHASE4.parent / "Phase3_Language_Definition"
LANG3 = PHASE3 / "Team4_Phase3_Language_Resources"
FILTERED_ZIP = PHASE3 / "Team4_Phase3_Filtered_Resources.zip"
KT = PHASE4 / "Team4_Phase4_Knowledge_Teleontology"
AD = PHASE4 / "Team4_Phase4_Aligned_Datasets"

sys.path.insert(0, str(LANG3 / "scripts"))
import mapping  # Phase 3 value -> concept mapping (reused unchanged)

ETG = Namespace("http://knowdive.disi.unitn.it/etype#")          # Protégé guidelines: single static IRI
LC = Namespace("https://w3id.org/kge-mn/tourism/concept/")        # Phase 3 language resource (SKOS)
TELEONT_IRI = URIRef("https://w3id.org/kge-mn/tourism/teleontology")
TELEOLOGY_IRI = URIRef("https://w3id.org/kge-mn/tourism/teleology")
XSD_OF = {"int": XSD.int, "float": XSD.float, "long": XSD.long, "string": XSD.string,
          "datetime": XSD.dateTime, "boolean": XSD.boolean}
TODAY = "2026-12-08"


# =========================================================================== language resource
def load_language():
    rows = list(csv.DictReader(open(LANG3 / "language" / "language_resource.csv", encoding="utf-8")))
    lang = OrderedDict()
    for r in rows:
        lang[r["KG name"]] = {
            "id": r["ConceptID"], "gid": r["UKC GID"], "en": r["Word-en"], "gloss_en": r["Gloss-en"],
            "mn": r["Word-mn"], "gloss_mn": r["Gloss-mn"], "option": r["Definition option"], "kind": r["Kind"],
            "row": r, "phase": "3"}
    for k, (cid, gid, en, gen, mn, gmn, mnlem, kind, why) in spec.NEW_CONCEPTS.items():
        lang[k] = {"id": cid, "gid": str(gid), "en": en, "gloss_en": gen, "mn": mn, "gloss_mn": gmn,
                   "option": "1 – UKC concept", "kind": kind, "mn_lemma": mnlem, "why": why, "phase": "4"}
    return rows, lang


def suffix(c):
    cid = c["id"]
    if cid.startswith("UKC-"):
        return f"GID-{c['gid']}"
    if cid.startswith("KGE25-"):
        return cid
    tag = cid.rsplit("/", 1)[-1].replace("Tag:", "").replace("Key:", "").replace("%3D", "-")
    return "OSM-" + tag


def first_word(s):
    s = re.sub(r"\s*\(UKC:[^)]*\)", "", s)
    return s.split(",")[0].strip()


def camel_words(s):
    return re.sub(r"([A-Z])", r" \1", s).lower().strip()


# =========================================================================== knowledge layer
class Model:
    def __init__(self, lang):
        self.lang = lang
        self.et = {e[0]: e for e in spec.ETYPES}
        self.children = defaultdict(list)
        for e in spec.ETYPES:
            if e[1]:
                self.children[e[1]].append(e[0])
        self.obj = {p[0]: p for p in spec.OBJ_PROPS}
        self.dat = {p[0]: p for p in spec.DATA_PROPS}

    # names ------------------------------------------------------------------
    def cname(self, n):
        return "Entity_GID_1" if n == "Entity" else f"{n}_{suffix(self.lang[n])}"

    def pname(self, n):
        key = (self.obj.get(n) or self.dat.get(n))[1]
        return f"has_{n}_{suffix(self.lang[key])}"

    def C(self, n):
        return ETG[self.cname(n)]

    def P(self, n):
        return ETG[self.pname(n)]

    def concept_ref(self, key):
        return f"{key}_{suffix(self.lang[key])}"

    # hierarchy ----------------------------------------------------------------
    def ancestors(self, n):
        out = []
        while self.et[n][1]:
            n = self.et[n][1]
            out.append(n)
        return out

    def leaves_under(self, n):
        """teleology leaves equal to or below n"""
        res = [n] if self.et[n][3] else []
        for c in self.children[n]:
            res += self.leaves_under(c)
        return res

    def leaves(self):
        return [e[0] for e in spec.ETYPES if e[3]]

    def props_of_leaf(self, leaf):
        scope = {leaf, *self.ancestors(leaf)}
        o = [p for p in spec.OBJ_PROPS if scope & set(p[2])]
        d = [p for p in spec.DATA_PROPS if scope & set(p[2])]
        return o, d


def annotate(g, s, c, label_en=None, label_mn=None):
    g.add((s, RDFS.label, Literal(label_en or first_word(c["en"]), lang="en")))
    if c.get("mn") or label_mn:
        g.add((s, RDFS.label, Literal(label_mn or first_word(c["mn"]), lang="mn")))
    if c["gloss_en"]:
        g.add((s, RDFS.comment, Literal(c["gloss_en"], lang="en")))
    if c["gloss_mn"]:
        g.add((s, RDFS.comment, Literal(c["gloss_mn"], lang="mn")))
    g.add((s, ETG.conceptId, Literal(c["id"])))
    if c["gid"]:
        g.add((s, ETG.ukcGID, Literal(int(c["gid"]), datatype=XSD.int)))
    g.add((s, ETG.definitionOption, Literal(c["option"])))


MATCH = {"exact": SKOS.exactMatch, "close": SKOS.closeMatch, "broad": SKOS.broadMatch}
INV_MN = {"contains": "агуулна", "offeredBy": "-аас санал болгосон", "ofActivity": "үйл ажиллагаа нь",
          "isStopOf": "-ын зогсоол болно"}


def header(g, iri, title, version, desc):
    for p, n in (("etg", ETG), ("owl", OWL), ("rdfs", RDFS), ("xsd", XSD), ("skos", SKOS), ("dcterms", DCTERMS)):
        g.bind(p, n, override=True)
    g.add((iri, RDF.type, OWL.Ontology))
    g.add((iri, OWL.versionInfo, Literal(version)))
    g.add((iri, DCTERMS.title, Literal(title, lang="en")))
    g.add((iri, DCTERMS.description, Literal(desc, lang="en")))
    for who in ("Baasansuren", "Bilguun"):
        g.add((iri, DCTERMS.creator, Literal(who)))
    g.add((iri, DCTERMS.created, Literal(TODAY, datatype=XSD.date)))
    g.add((iri, DCTERMS.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
    for ap, lab in ((ETG.isEtype, "is EType"), (ETG.conceptId, "concept identifier (language resource)"),
                    (ETG.ukcGID, "UKC global identifier"), (ETG.definitionOption, "language definition option"),
                    (ETG.focus, "Focus (Common / Core / Contextual)"), (ETG.unitConcept, "unit of measure (concept)"),
                    (ETG.generalETypes, "general ETypes dropped in the teleology"),
                    (SKOS.exactMatch, None), (SKOS.closeMatch, None), (SKOS.broadMatch, None),
                    (DCTERMS.title, None), (DCTERMS.description, None), (DCTERMS.creator, None),
                    (DCTERMS.created, None), (DCTERMS.license, None)):
        g.add((ap, RDF.type, OWL.AnnotationProperty))
        if lab:
            g.add((ap, RDFS.label, Literal(lab, lang="en")))


def union(g, classes):
    if len(classes) == 1:
        return classes[0]
    u = BNode()
    g.add((u, RDF.type, OWL.Class))
    lst = BNode()
    Collection(g, lst, classes)
    g.add((u, OWL.unionOf, lst))
    return u


def restriction(g, cls, prop, kind, target):
    r = BNode()
    g.add((r, RDF.type, OWL.Restriction))
    g.add((r, OWL.onProperty, prop))
    g.add((r, OWL.someValuesFrom if kind == "some" else OWL.allValuesFrom, target))
    g.add((cls, RDFS.subClassOf, r))


def add_class(g, m, n, parent, focus=None, matches=()):
    s = m.C(n)
    g.add((s, RDF.type, OWL.Class))
    g.add((s, ETG.isEtype, Literal(True, datatype=XSD.boolean)))
    annotate(g, s, m.lang[n], label_en=camel_words(n) if n in ("AbstractEntity", "BodyOfWater") else None)
    if parent:
        g.add((s, RDFS.subClassOf, m.C(parent)))
    if focus and focus != "-":
        g.add((s, ETG.focus, Literal(focus)))
    for kind, ref in matches:
        g.add((s, MATCH[kind], URIRef(ref)))
    return s


def add_props(g, m, domain_of, range_of, restrict):
    """domain_of(names)->[class IRIs]; range_of(name)->[class IRIs]; restrict(prop spec, kind, prop IRI, target)"""
    for name, key, dom, rng, chars, inv, matches, mand in spec.OBJ_PROPS:
        doms = domain_of(dom)
        if not doms:
            continue
        p = m.P(name)
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.domain, union(g, doms)))
        g.add((p, RDFS.range, union(g, range_of(rng))))
        if inv:
            annotate(g, p, m.lang[key], label_en=camel_words(name), label_mn=INV_MN.get(name))
            g.add((p, OWL.inverseOf, m.P(inv)))
        else:
            annotate(g, p, m.lang[key], label_en=camel_words(name))
        for ch in chars:
            g.add((p, RDF.type, OWL[ch + "Property"]))
        for kind, ref in matches:
            g.add((p, MATCH[kind], URIRef(ref)))
        restrict(dom, p, range_of(rng), mand)
    for name, key, dom, dt, func, unit, matches, mand in spec.DATA_PROPS:
        doms = domain_of(dom)
        if not doms:
            continue
        p = m.P(name)
        g.add((p, RDF.type, OWL.DatatypeProperty))
        g.add((p, RDFS.domain, union(g, doms)))
        g.add((p, RDFS.range, XSD_OF[dt]))
        label = camel_words(name).replace("in hours", "(hours)").replace("in days", "(days)")
        annotate(g, p, m.lang[key], label_en=label)
        if func:
            g.add((p, RDF.type, OWL.FunctionalProperty))
        if unit:
            g.add((p, ETG.unitConcept, Literal(m.concept_ref(unit))))
        for kind, ref in matches:
            g.add((p, MATCH[kind], URIRef(ref)))
        restrict(dom, p, [XSD_OF[dt]], mand)


def disjoint(g, m, groups, keep):
    for grp in groups:
        members = [m.C(n) for n in grp if n in keep]
        if len(members) < 2:
            continue
        b = BNode()
        g.add((b, RDF.type, OWL.AllDisjointClasses))
        lst = BNode()
        Collection(g, lst, members)
        g.add((b, OWL.members, lst))


def build_er_formalization(m):
    """Step 1: the purpose ER model (Section 5.6) written in OWL, before alignment (no upper level, no GIDs)."""
    g = Graph()
    ER = Namespace("https://w3id.org/kge-mn/tourism/er#")
    g.bind("er", ER)
    g.bind("owl", OWL)
    iri = URIRef("https://w3id.org/kge-mn/tourism/er")
    g.add((iri, RDF.type, OWL.Ontology))
    g.add((iri, RDFS.comment, Literal("Purpose ER model (IDEF1X, Figure 1) formalised in OWL; input of the schema alignment.", lang="en")))
    er_etypes = ["AdministrativeUnit", "TouristAttraction", "GeographicFeature", "Accommodation", "ServicePoint",
                 "Activity", "ActivityOffer", "TourRoute", "RouteStop"]
    for e in er_etypes:
        g.add((ER[e], RDF.type, OWL.Class))
        g.add((ER[e], RDFS.label, Literal(camel_words(e), lang="en")))
    rels = [("isPartOf", "AdministrativeUnit", "AdministrativeUnit"), ("isLocatedIn", None, "AdministrativeUnit"),
            ("isSituatedAt", "TouristAttraction", "GeographicFeature"), ("provides", "Accommodation", "ActivityOffer"),
            ("isOfferedAs", "Activity", "ActivityOffer"), ("consistsOf", "TourRoute", "RouteStop"),
            ("visits", "RouteStop", "TouristAttraction"), ("startsAt", "TourRoute", "AdministrativeUnit"),
            ("takesPlaceAt", "ActivityOffer", "GeographicFeature")]
    for n, d, r in rels:
        g.add((ER[n], RDF.type, OWL.ObjectProperty))
        if d:
            g.add((ER[n], RDFS.domain, ER[d]))
        g.add((ER[n], RDFS.range, ER[r]))
    attrs = {"AdministrativeUnit": ["unit_id", "name", "level", "code", "area_km2"],
             "TouristAttraction": ["attraction_id", "name", "attraction_type", "description", "latitude", "longitude", "entrance_fee"],
             "GeographicFeature": ["feature_id", "name", "feature_type", "latitude", "longitude", "elevation_m"],
             "Accommodation": ["accommodation_id", "name", "accommodation_type", "capacity", "latitude", "longitude", "phone", "open_season"],
             "ServicePoint": ["service_id", "name", "service_type", "opening_hours", "latitude", "longitude", "phone"],
             "Activity": ["activity_id", "name", "activity_category"],
             "ActivityOffer": ["season", "price", "duration_hours", "currency"],
             "TourRoute": ["route_id", "name", "duration_days"],
             "RouteStop": ["stop_order", "day_number"]}
    for e, cols in attrs.items():
        for c in cols:
            p = ER[f"{e}.{c}"]
            g.add((p, RDF.type, OWL.DatatypeProperty))
            g.add((p, RDFS.domain, ER[e]))
            g.add((p, RDFS.label, Literal(c)))
    return g


def build_teleontology(m):
    g = Graph()
    header(g, TELEONT_IRI, "Mongolian Tourism KG - Knowledge Teleontology (Team 4)", "1.1",
           "Purpose ER model aligned to the UKC upper level and to schema.org, GeoNames, OpenStreetMap and Wikidata. "
           "Every EType and property is named after its language-resource concept (Label_GID-<UKC GID>, or the "
           "KGE25-4-xxxx / OSM identifier when the concept is not in the UKC). KGE-MN 2025, Team 4, iTelos Phase 4.")
    names = [e[0] for e in spec.ETYPES]
    for n, parent, focus, _, matches, _, _ in spec.ETYPES:
        add_class(g, m, n, parent, focus, matches)
    disjoint(g, m, spec.DISJOINT, set(names))

    def restrict(dom, p, targets, mand):
        if mand:
            for d in dom:
                restriction(g, m.C(d), p, "some", union(g, targets))
    add_props(g, m, lambda dom: [m.C(d) for d in dom], lambda r: [m.C(r)], restrict)
    return g


def build_teleology(m):
    g = Graph()
    header(g, TELEOLOGY_IRI, "Mongolian Tourism KG - Teleology (Team 4)", "1.1",
           "Flat, purpose-specific schema of the Entity Graph: the leaf ETypes for which data exist, with the "
           "object and data properties inherited from their general ETypes. Compliant with the Team 4 knowledge "
           "teleontology (same IRIs). KGE-MN 2025, Team 4, iTelos Phase 4.")
    g.add((TELEOLOGY_IRI, RDFS.seeAlso, TELEONT_IRI))
    leaves = m.leaves()
    root = m.C("Entity")
    g.add((root, RDF.type, OWL.Class))
    g.add((root, ETG.isEtype, Literal(True, datatype=XSD.boolean)))
    annotate(g, root, m.lang["Entity"])
    for n in leaves:
        e = m.et[n]
        s = add_class(g, m, n, "Entity", e[2], e[4])
        anc = [a for a in m.ancestors(n) if a != "Entity"]
        if anc:
            g.add((s, ETG.generalETypes, Literal(", ".join(m.cname(a) for a in anc))))
    disjoint(g, m, [leaves], set(leaves))   # leaf ETypes are pairwise disjoint

    def dom_leaves(dom):
        out = []
        for d in dom:
            out += [l for l in m.leaves_under(d) if l not in out]
        return [m.C(l) for l in out]

    def rng_leaves(r):
        return [m.C(l) for l in m.leaves_under(r)]

    def restrict(dom, p, targets, mand):
        for d in dom:
            for leaf in m.leaves_under(d):
                restriction(g, m.C(leaf), p, "only", union(g, targets) if len(targets) > 1 else targets[0])
                if mand:
                    restriction(g, m.C(leaf), p, "some", union(g, targets) if len(targets) > 1 else targets[0])
    add_props(g, m, dom_leaves, rng_leaves, restrict)
    return g


def alignment_tables(m):
    out = KT / "alignment"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for n, parent, focus, leaf, matches, src, flt in spec.ETYPES:
        c = m.lang[n]
        rows.append({"teleontology_element": m.cname(n), "kind": "EType", "parent": m.cname(parent) if parent else "owl:Thing",
                     "in_teleology": "yes" if leaf else "no (general EType)", "focus": focus,
                     "concept_id": c["id"], "ukc_gid": c["gid"], "word_en": first_word(c["en"]), "word_mn": first_word(c["mn"]),
                     "er_element": n if n in spec.CQ_ETYPES else ("value of " + flt[0] if flt else "-"),
                     "exact_match": " ".join(r for k, r in matches if k == "exact"),
                     "close_match": " ".join(r for k, r in matches if k == "close"),
                     "broad_match": " ".join(r for k, r in matches if k == "broad"),
                     "source_dataset": f"{src}.csv" + (f" [{flt[0]}={flt[1]}]" if flt else "") if src else "-"})
    with open(out / "alignment_etypes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    prow = []
    for p in spec.OBJ_PROPS:
        name, key, dom, rng, chars, inv, matches, mand = p
        prow.append({"teleontology_element": m.pname(name), "kind": "ObjectProperty", "domain": " | ".join(m.cname(d) for d in dom),
                     "range": m.cname(rng), "characteristics": " ".join(chars + ([f"inverseOf {m.pname(inv)}"] if inv else [])),
                     "mandatory": mand, "concept_id": m.lang[key]["id"], "ukc_gid": m.lang[key]["gid"],
                     "exact_match": " ".join(r for k, r in matches if k == "exact"),
                     "close_match": " ".join(r for k, r in matches if k == "close"), "unit": ""})
    for p in spec.DATA_PROPS:
        name, key, dom, dt, func, unit, matches, mand = p
        prow.append({"teleontology_element": m.pname(name), "kind": "DataProperty", "domain": " | ".join(m.cname(d) for d in dom),
                     "range": "xsd:" + XSD_OF[dt].split("#")[1], "characteristics": "Functional" if func else "",
                     "mandatory": mand, "concept_id": m.lang[key]["id"], "ukc_gid": m.lang[key]["gid"],
                     "exact_match": " ".join(r for k, r in matches if k == "exact"),
                     "close_match": " ".join(r for k, r in matches if k == "close"),
                     "unit": m.concept_ref(unit) if unit else ""})
    with open(out / "alignment_properties.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(prow[0]))
        w.writeheader()
        w.writerows(prow)


# =========================================================================== language resource v1.1
def language_v11(rows3, m):
    out = KT / "language"
    out.mkdir(parents=True, exist_ok=True)
    src = LANG3 / "language" / "Team4_Language_Resource.xlsx"
    dst = out / "Team4_Language_Resource_v1.1.xlsx"
    shutil.copyfile(src, dst)
    wb = openpyxl.load_workbook(dst)
    ws = wb["Language resource"]
    used = defaultdict(list)   # concept key -> teleontology element names
    for n in [e[0] for e in spec.ETYPES]:
        used[n].append(m.cname(n))
    for p in spec.OBJ_PROPS + spec.DATA_PROPS:
        used[p[1]].append(m.pname(p[0]))
    for p in spec.DATA_PROPS:
        if p[5]:
            used[p[5]].append(f"unit of {m.pname(p[0])}")
    new_rows = []
    for k, c in m.lang.items():
        if c["phase"] != "4":
            continue
        r = [c["id"], c["en"], c["gloss_en"], c["mn"], c["gloss_mn"], f"{k}_{c['id']}", c["kind"], c["option"],
             int(c["gid"]), c["mn_lemma"], "Phase 4 – knowledge teleontology (" + c["why"] + ")",
             "; ".join(used[k]), k, f"https://ukc.datascientia.eu/concept (concept {c['id'][4:]}, GID {c['gid']}, queried {TODAY})"]
        ws.append(r)
        new_rows.append(r)
    ws.cell(row=1, column=15, value="Teleontology element(s) (Phase 4)")
    for i in range(2, ws.max_row + 1):
        key = ws.cell(row=i, column=13).value
        if key in used:
            ws.cell(row=i, column=15, value="; ".join(used[key]))
    s = wb["Summary"]
    s.append(["Version 1.1 (Phase 4, " + TODAY + ")", f"{len(new_rows)} concepts added for the knowledge teleontology "
              "(upper ETypes and the unit 'metre'); column O links every concept to its teleontology element(s)"])
    wb.save(dst)

    hdr = list(rows3[0].keys()) + ["Teleontology element(s) (Phase 4)"]
    with open(out / "language_resource_v1.1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for r in rows3:
            w.writerow(list(r.values()) + ["; ".join(used.get(r["KG name"], []))])
        for r in new_rows:
            w.writerow([str(x) for x in r] + [r[11]])

    g = Graph()
    g.parse(LANG3 / "language" / "language_resource.ttl", format="turtle")
    for k, c in m.lang.items():
        if c["phase"] != "4":
            continue
        s = LC[k]
        g.add((s, RDF.type, SKOS.Concept))
        g.add((s, SKOS.inScheme, LC.scheme))
        g.add((s, SKOS.notation, Literal(c["id"])))
        g.add((s, SKOS.prefLabel, Literal(first_word(c["en"]), lang="en")))
        g.add((s, SKOS.prefLabel, Literal(first_word(c["mn"]), lang="mn")))
        g.add((s, SKOS.definition, Literal(c["gloss_en"], lang="en")))
        g.add((s, SKOS.definition, Literal(c["gloss_mn"], lang="mn")))
        g.add((s, DCTERMS.type, Literal(c["kind"])))
    g.add((LC.scheme, DCTERMS.modified, Literal(TODAY)))
    g.serialize(out / "language_resource_v1.1.ttl", format="turtle")
    return new_rows, used


# =========================================================================== data layer: dataset alignment
def read_filtered():
    data = {}
    with zipfile.ZipFile(FILTERED_ZIP) as z:
        for n in z.namelist():
            if n.endswith(".csv") and "/csv/" in n:
                key = Path(n).stem
                data[key] = list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8")))
    return data


def snake(n):
    return re.sub(r"(?<!^)([A-Z])", r"_\1", n).lower()


def aligned_file(m, leaf):
    """aligned dataset file = the teleology EType it instantiates, e.g. Lake_GID-49734.csv"""
    return m.cname(leaf) + ".csv"


def conv(v, dt):
    if v is None or v == "":
        return ""
    if dt == "int":
        return str(int(float(v)))
    if dt == "float":
        x = float(v)
        return str(int(x)) + ".0" if x == int(x) else repr(round(x, 6))
    if dt == "boolean":
        return "true" if str(v).strip().lower() in ("true", "1", "yes") else "false"
    if dt == "datetime":
        return v if "T" in v else v + "T00:00:00"
    return str(v)


def align_datasets(m):
    data = read_filtered()
    (AD / "csv").mkdir(parents=True, exist_ok=True)
    for old in (AD / "csv").glob("*.csv"):
        old.unlink()
    dtype = {p[0]: p[3] for p in spec.DATA_PROPS}
    log = Counter()
    colmap_rows, summary, aligned = [], [], {}
    for leaf in m.leaves():
        _, _, focus, _, _, src, flt = m.et[leaf]
        cmap = spec.COLMAP[src]
        rows = [r for r in data.get(src, []) if not flt or r[flt[0]] == flt[1]]
        o, d = m.props_of_leaf(leaf)
        allowed = {p[0] for p in o + d}
        # output columns in teleology order
        cols = []
        for prop in ["identifier"] + [c for c in cmap.values() if c]:
            base = prop.split("@")[0]
            if base not in allowed:
                raise SystemExit(f"{src}: {prop} not a property of {leaf}")
            if prop not in cols:
                cols.append(prop)
        if src == "activity":
            cols.insert(3, "type")
        header_ = [m.pname(c.split("@")[0]) + ("@" + c.split("@")[1] if "@" in c else "") for c in cols]
        out_rows = []
        for r in rows:
            o_ = {c: "" for c in cols}
            for scol, prop in cmap.items():
                if scol not in r:
                    continue
                v = r[scol]
                if prop is None:
                    log[(leaf, scol, "column absorbed / removed", spec.DROPPED.get(scol, ""))] += 1
                    continue
                base = prop.split("@")[0]
                if (src, scol) in spec.VALUE_COLS and v:
                    key = mapping.VALUES[spec.VALUE_COLS[(src, scol)]][mapping.norm(v)]
                    nv = m.concept_ref(key)
                    log[(leaf, scol, "value -> concept reference", f"{v} -> {nv}")] += 1
                    v = nv
                elif base in dtype:
                    nv = conv(v, dtype[base])
                    if nv != v:
                        log[(leaf, scol, f"datatype -> xsd:{XSD_OF[dtype[base]].split('#')[1]}",
                             {"boolean": "True/False -> true/false", "datetime": "YYYY-MM-DD -> YYYY-MM-DDT00:00:00",
                              "int": "decimal notation -> integer", "float": "number normalised"}[dtype[base]])] += 1
                    v = nv
                o_[prop] = v
            if src == "activity":
                key = mapping.ACTIVITY[mapping.norm(r["name"])]
                o_["type"] = m.concept_ref(key)
                log[(leaf, "name", "activity name -> has_type concept reference", f"{r['name']} -> {o_['type']}")] += 1
                if not o_.get("name@mn"):   # the activity is itself a concept: its Mongolian word is the Mongolian name
                    o_["name@mn"] = first_word(m.lang[key]["mn"])
                    log[(leaf, "-", "Mongolian name added from the language resource", "Word-mn of the activity concept")] += 1
            if src == "activity_offer":
                o_["identifier"] = f"AO-{r['accommodation_id']}-{r['activity_id']}-{r['season']}"
                log[(leaf, "-", "identifier generated", "AO-<accommodation>-<activity>-<season> (ER primary key)")] += 1
            if src == "route_stop":
                o_["identifier"] = f"{r['route_id']}-S{int(r['stop_order']):02d}"
                log[(leaf, "-", "identifier generated", "<route_id>-S<stop_order> (ER primary key)")] += 1
            out_rows.append([o_[c] for c in cols])
        fname = aligned_file(m, leaf)
        with open(AD / "csv" / fname, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header_)
            w.writerows(out_rows)
        aligned[leaf] = (header_, out_rows)
        note = "empty in v0.9; populated by the OSM records of v1.0" if leaf in spec.EMPTY_IN_V09 else ""
        summary.append({"file": fname, "etype": m.cname(leaf), "focus": focus, "source_file": f"{src}.csv",
                        "filter": f"{flt[0]} = {flt[1]}" if flt else "-", "rows": len(out_rows), "columns": len(cols), "note": note})
        for scol, prop in cmap.items():
            if prop is None:
                colmap_rows.append({"aligned_file": fname, "aligned_column": "-", "teleology_property": "-", "datatype": "-",
                                    "source_file": f"{src}.csv", "source_column": scol, "decision": "removed",
                                    "reason": spec.DROPPED.get(scol, "")})
                continue
            base = prop.split("@")[0]
            hp = m.pname(base) + ("@" + prop.split("@")[1] if "@" in prop else "")
            if base in m.obj:
                dt_, how = "IRI of " + m.cname(m.obj[base][3]), "foreign key kept; header = object property"
            else:
                dt_ = "xsd:" + XSD_OF[dtype[base]].split("#")[1]
                how = "value -> concept reference" if (src, scol) in spec.VALUE_COLS else "renamed" + (", language tag " + prop.split("@")[1] if "@" in prop else "")
            colmap_rows.append({"aligned_file": fname, "aligned_column": hp, "teleology_property": m.pname(base), "datatype": dt_,
                                "source_file": f"{src}.csv", "source_column": scol, "decision": "aligned", "reason": how})
        if src == "activity":
            colmap_rows.append({"aligned_file": fname, "aligned_column": m.pname("type"), "teleology_property": m.pname("type"),
                                "datatype": "xsd:string", "source_file": "activity.csv", "source_column": "name",
                                "decision": "aligned", "reason": "activity concept of the name (Phase 3 value mapping)"})
        if src in ("activity_offer", "route_stop"):
            colmap_rows.append({"aligned_file": fname, "aligned_column": m.pname("identifier"), "teleology_property": m.pname("identifier"),
                                "datatype": "xsd:string", "source_file": f"{src}.csv", "source_column": "(primary key columns)",
                                "decision": "generated", "reason": "weak entity: identifier composed from its ER primary key"})

    def wcsv(path, rows):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    wcsv(AD / "aligned_summary.csv", summary)
    wcsv(AD / "column_mapping.csv", colmap_rows)
    wcsv(AD / "alignment_log.csv", [{"etype": m.cname(k[0]), "source_column": k[1], "action": k[2], "detail": k[3], "count": v}
                                     for k, v in sorted(log.items())])

    # referential check: every object-property value points to an entity of an allowed leaf EType
    ids = {leaf: {r[0] for r in rows} for leaf, (h, rows) in aligned.items()}
    issues = []
    for leaf, (h, rows) in aligned.items():
        for i, col in enumerate(h):
            name = next((p for p in m.obj if m.pname(p) == col), None)
            if not name:
                continue
            ok = set().union(*(ids.get(l, set()) for l in m.leaves_under(m.obj[name][3])))
            for r in rows:
                if r[i] and r[i] not in ok:
                    issues.append((m.cname(leaf), col, r[0], r[i]))
    with open(AD / "referential_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["etype", "property", "entity", "dangling_value"])
        w.writerows(issues)
    return summary, aligned, issues, log


# =========================================================================== main
def main():
    rows3, lang = load_language()
    m = Model(lang)
    missing = [k for k in [e[0] for e in spec.ETYPES] + [p[1] for p in spec.OBJ_PROPS + spec.DATA_PROPS]
               + [p[5] for p in spec.DATA_PROPS if p[5]] if k not in lang]
    if missing:
        raise SystemExit(f"concepts missing from the language resource: {missing}")
    tdir = KT / "teleontology"
    tdir.mkdir(parents=True, exist_ok=True)
    er = build_er_formalization(m)
    er.serialize(tdir / "Team4_ER_formalization.ttl", format="turtle")
    t = build_teleontology(m)
    t.serialize(tdir / "Team4_Knowledge_Teleontology.ttl", format="turtle")
    t.serialize(tdir / "Team4_Knowledge_Teleontology.owl", format="xml")
    tl = build_teleology(m)
    tl.serialize(tdir / "Team4_Teleology.ttl", format="turtle")
    tl.serialize(tdir / "Team4_Teleology.owl", format="xml")
    alignment_tables(m)
    new_rows, _ = language_v11(rows3, m)
    summary, aligned, issues, log = align_datasets(m)

    n = lambda g, c: len(set(g.subjects(RDF.type, c)))
    print(f"ER formalisation: {n(er, OWL.Class)} classes, {n(er, OWL.ObjectProperty)} object, {n(er, OWL.DatatypeProperty)} data properties")
    print(f"teleontology: {n(t, OWL.Class) - len([1 for s in t.subjects(RDF.type, OWL.Class) if isinstance(s, BNode)])} ETypes, "
          f"{n(t, OWL.ObjectProperty)} object, {n(t, OWL.DatatypeProperty)} data properties, {len(t)} triples")
    print(f"teleology: {len([s for s in tl.subjects(RDF.type, OWL.Class) if not isinstance(s, BNode)])} classes, "
          f"{n(tl, OWL.ObjectProperty)} object, {n(tl, OWL.DatatypeProperty)} data properties, {len(tl)} triples")
    print(f"language resource v1.1: +{len(new_rows)} concepts")
    print(f"aligned datasets: {len(summary)} files, {sum(s['rows'] for s in summary)} rows; dangling references: {len(issues)}")
    for s in summary:
        print(f"  {s['file']:<22}{s['etype']:<36}{s['rows']:>5}{s['columns']:>4}  {s['note']}")


if __name__ == "__main__":
    main()
