"""Phase 3-4 - OWL ontology (TBox) for the Mongolian Tourism KG and its population (ABox) from the
standard dataset.

Outputs (ontology/):
  mntourism.ttl        TBox: classes, object/datatype properties, alignment to schema.org, GeoNames, WGS84, Wikidata
  mntourism-data.ttl   ABox: individuals generated from data/standard/*.csv
  mntourism-kg.ttl     TBox + ABox in one file (open this in Protege)
  mntourism-kg.owl     same graph in RDF/XML
"""
import re
from datetime import date

import pandas as pd
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

from common import ETYPE_DIR, ROOT

OUT = ROOT / "ontology"
OUT.mkdir(exist_ok=True)

BASE = "https://w3id.org/kge-mn/tourism"
MT = Namespace(BASE + "#")
RES = Namespace(BASE + "/resource/")
SDO = Namespace("https://schema.org/")
GEO = Namespace("http://www.w3.org/2003/01/geo/wgs84_pos#")
GN = Namespace("https://www.geonames.org/ontology#")
WD = Namespace("http://www.wikidata.org/entity/")
VANN = Namespace("http://purl.org/vocab/vann/")

ONT = URIRef(BASE)


def bind(g):
    for p, n in (("mt", MT), ("res", RES), ("schema", SDO), ("geo", GEO), ("gn", GN), ("wd", WD), ("owl", OWL),
                 ("rdfs", RDFS), ("xsd", XSD), ("dcterms", DCTERMS), ("skos", SKOS), ("vann", VANN)):
        g.bind(p, n, replace=True, override=True)


# ----------------------------------------------------------------------------------------- TBox
CLASSES = [
    # (name, parent, en label, mn label, definition, external equivalents/superclasses)
    ("Place", None, "Place", "Газар", "Any located entity of the Mongolian tourism domain.", [SDO.Place, GEO.SpatialThing]),
    ("AdministrativeUnit", "Place", "Administrative unit", "Засаг захиргааны нэгж",
     "An aimag, soum, district or the capital city of Mongolia.", [SDO.AdministrativeArea]),
    ("Aimag", "AdministrativeUnit", "Aimag (province)", "Аймаг", "First-level administrative division of Mongolia.", []),
    ("CapitalCity", "AdministrativeUnit", "Capital city", "Нийслэл", "Ulaanbaatar, administered at the same level as an aimag.", [SDO.City]),
    ("Soum", "AdministrativeUnit", "Soum (district of an aimag)", "Сум", "Second-level administrative division of an aimag.", []),
    ("District", "AdministrativeUnit", "District of the capital", "Дүүрэг", "Administrative district of Ulaanbaatar.", []),
    ("GeographicFeature", "Place", "Geographic feature", "Газарзүйн объект", "A natural feature such as a lake, mountain or river.", [GN.Feature]),
    ("Lake", "GeographicFeature", "Lake", "Нуур", "A body of standing water.", [SDO.LakeBodyOfWater, WD.Q23397]),
    ("River", "GeographicFeature", "River", "Гол", "A natural flowing watercourse.", [SDO.RiverBodyOfWater, WD.Q4022]),
    ("MountainRange", "GeographicFeature", "Mountain range", "Нуруу", "A series of connected mountains.", [SDO.Mountain, WD.Q46831]),
    ("Desert", "GeographicFeature", "Desert", "Цөл, говь", "An arid region.", [WD.Q8514]),
    ("Plateau", "GeographicFeature", "Plateau", "Тэгш өндөрлөг", "An elevated flat area.", [WD.Q75520]),
    ("TouristAttraction", "Place", "Tourist attraction", "Аялал жуулчлалын үзвэр газар",
     "A place visited by tourists (monument, monastery, national park, natural site).", [SDO.TouristAttraction]),
    ("Accommodation", "Place", "Accommodation", "Байрлах газар", "A ger camp, resort, lodge, hotel or guesthouse.", [SDO.LodgingBusiness]),
    ("TouristCamp", "Accommodation", "Tourist ger camp", "Жуулчны бааз", "Accommodation in gers (yurts).", [SDO.Campground]),
    ("Resort", "Accommodation", "Resort", "Амралтын газар", "Resort or spa-resort.", [SDO.Resort]),
    ("Lodge", "Accommodation", "Lodge", "Лодж", "Lodge or eco-lodge.", []),
    ("Homestay", "Accommodation", "Homestay", "Айлын буудал", "Accommodation in a local family.", []),
    ("Hotel", "Accommodation", "Hotel", "Зочид буудал", "Hotel or motel.", [SDO.Hotel]),
    ("ServicePoint", "Place", "Service point", "Үйлчилгээний цэг", "A tourist-relevant service: restaurant, fuel station, shop or medical point.", [SDO.LocalBusiness]),
    ("Restaurant", "ServicePoint", "Restaurant", "Ресторан", "Food service.", [SDO.Restaurant]),
    ("FuelStation", "ServicePoint", "Fuel station", "Шатахуун түгээх станц", "Fuel service.", [SDO.GasStation]),
    ("Activity", None, "Activity", "Үйл ажиллагаа", "A type of tourist activity (horse riding, kayaking, hiking ...).", [SKOS.Concept]),
    ("ActivityOffer", None, "Activity offer", "Үйл ажиллагааны санал",
     "An activity offered by a specific accommodation in a season, with price and duration.", [SDO.Offer]),
    ("TourRoute", None, "Tour route", "Аяллын маршрут", "A predefined multi-day itinerary offered by tour operators.", [SDO.TouristTrip]),
    ("RouteStop", None, "Route stop", "Маршрутын зогсоол", "One ordered stop of a tour route.", [SDO.ListItem]),
]

OBJ_PROPS = [
    # (name, domain, range, en, mn, superprop, characteristics, inverse)
    ("isPartOf", "AdministrativeUnit", "AdministrativeUnit", "is part of", "-ийн бүрэлдэхүүнд багтана",
     SDO.containedInPlace, [OWL.TransitiveProperty], "hasPart"),
    ("isLocatedIn", "Place", "AdministrativeUnit", "is located in", "-д байрлана", SDO.containedInPlace, [], "contains"),
    ("isSituatedAt", "TouristAttraction", "GeographicFeature", "is situated at", "-д оршино", None, [], None),
    ("provides", "Accommodation", "ActivityOffer", "provides", "санал болгоно", SDO.makesOffer, [OWL.InverseFunctionalProperty], "offeredBy"),
    ("isOfferedAs", "Activity", "ActivityOffer", "is offered as", "-аар санал болгогдоно", None, [OWL.InverseFunctionalProperty], "ofActivity"),
    ("consistsOf", "TourRoute", "RouteStop", "consists of", "-аас бүрдэнэ", SDO.itinerary, [OWL.InverseFunctionalProperty], "isStopOf"),
    ("visits", "RouteStop", "TouristAttraction", "visits", "очно", SDO.item, [OWL.FunctionalProperty], "isVisitedAt"),
    ("startsAt", "TourRoute", "AdministrativeUnit", "starts at", "-аас эхэлнэ", None, [OWL.FunctionalProperty], None),
    ("takesPlaceAt", "ActivityOffer", "GeographicFeature", "takes place at", "-д явагдана", None,
     [OWL.FunctionalProperty], "hostsOffer"),
    ("listedNearAttraction", "Accommodation", "TouristAttraction", "listed near attraction",
     "үзвэр газрын ойролцоо бүртгэгдсэн", None, [], None),
]
FUNCTIONAL_OBJ = {"isPartOf", "isLocatedIn", "isSituatedAt"}

DATA_PROPS = [
    # (name, domain, range, en, mn, superprop, functional)
    ("name", None, None, "name", "нэр", SDO.name, False),
    ("level", "AdministrativeUnit", XSD.string, "level", "түвшин", None, True),
    ("code", "AdministrativeUnit", XSD.string, "ISO 3166-2 code", "код", GN.countryCode, True),
    ("areaKm2", "AdministrativeUnit", XSD.decimal, "area (km2)", "талбай (км2)", None, True),
    ("latitude", "Place", XSD.decimal, "latitude", "өргөрөг", GEO.lat, True),
    ("longitude", "Place", XSD.decimal, "longitude", "уртраг", GEO.long, True),
    ("elevationM", "Place", XSD.decimal, "elevation (m)", "өндөр (м)", None, True),
    ("featureType", "GeographicFeature", XSD.string, "feature type", "объектын төрөл", None, True),
    ("attractionType", "TouristAttraction", XSD.string, "attraction type", "үзвэрийн төрөл", None, True),
    ("description", None, None, "description", "тайлбар", SDO.description, False),
    ("entranceFee", "TouristAttraction", XSD.decimal, "entrance fee (MNT)", "орох төлбөр", None, True),
    ("accommodationType", "Accommodation", XSD.string, "accommodation type", "байрны төрөл", None, True),
    ("capacity", "Accommodation", XSD.integer, "capacity (guests)", "багтаамж", SDO.maximumAttendeeCapacity, True),
    ("openSeason", "Accommodation", XSD.string, "open season (MM-MM)", "ажиллах улирал", None, True),
    ("openMonth", "Accommodation", XSD.integer, "first open month", "нээх сар", None, True),
    ("closeMonth", "Accommodation", XSD.integer, "last open month", "хаах сар", None, True),
    ("phone", None, XSD.string, "phone", "утас", SDO.telephone, False),
    ("serviceType", "ServicePoint", XSD.string, "service type", "үйлчилгээний төрөл", None, True),
    ("openingHours", "ServicePoint", XSD.string, "opening hours", "ажиллах цаг", SDO.openingHours, False),
    ("activityCategory", "Activity", XSD.string, "activity category", "ангилал", None, True),
    ("season", "ActivityOffer", XSD.string, "season", "улирал", None, True),
    ("price", "ActivityOffer", XSD.decimal, "price", "үнэ", SDO.price, True),
    ("currency", "ActivityOffer", XSD.string, "currency (ISO 4217)", "валют", SDO.priceCurrency, True),
    ("durationHours", "ActivityOffer", XSD.decimal, "duration (hours)", "үргэлжлэх хугацаа (цаг)", None, True),
    ("durationDays", "TourRoute", XSD.integer, "duration (days)", "хоног", None, True),
    ("operator", "TourRoute", XSD.string, "tour operator", "аялал зохион байгуулагч", None, False),
    ("stopOrder", "RouteStop", XSD.integer, "stop order", "дараалал", SDO.position, True),
    ("dayNumber", "RouteStop", XSD.integer, "day number", "өдөр", None, True),
    ("verified", None, XSD.boolean, "verified", "баталгаажсан", None, True),
    ("coordinateQuality", "Place", XSD.string, "coordinate quality", "координатын чанар", None, True),
    ("sourceId", None, XSD.string, "source identifier", "эх сурвалжийн ID", DCTERMS.identifier, False),
]

# controlled values -> subclass
FEATURE_CLASS = {"Lake": "Lake", "River": "River", "Mountain Range": "MountainRange", "Desert": "Desert", "Plateau": "Plateau"}
ACC_CLASS = {"Tourist Camp": "TouristCamp", "Resort": "Resort", "Lodge": "Lodge", "Homestay": "Homestay",
             "Hotel": "Hotel", "Motel": "Hotel"}
LEVEL_CLASS = {"aimag": "Aimag", "capital": "CapitalCity", "soum": "Soum", "district": "District"}
SERVICE_CLASS = {"Restaurant": "Restaurant", "Cafe": "Restaurant", "Fast Food": "Restaurant", "Fuel Station": "FuelStation"}


def tbox():
    g = Graph()
    bind(g)
    g.add((ONT, RDF.type, OWL.Ontology))
    g.add((ONT, OWL.versionInfo, Literal("0.8")))
    g.add((ONT, DCTERMS.title, Literal("Mongolian Tourism Knowledge Graph ontology", lang="en")))
    g.add((ONT, DCTERMS.title, Literal("Монголын аялал жуулчлалын мэдлэгийн графын онтологи", lang="mn")))
    g.add((ONT, DCTERMS.description, Literal(
        "Ontology of tourist attractions, geographic features, accommodation, services, activities, tour routes and "
        "administrative units of Mongolia. Built with the iTelos methodology from the purpose ER model (KGE-MN 2025, Team 4).",
        lang="en")))
    for who in ("Baasansuren", "Bilguun"):
        g.add((ONT, DCTERMS.creator, Literal(who)))
    g.add((ONT, DCTERMS.created, Literal(date.today().isoformat(), datatype=XSD.date)))
    g.add((ONT, DCTERMS.license, URIRef("https://creativecommons.org/licenses/by/4.0/")))
    g.add((ONT, VANN.preferredNamespacePrefix, Literal("mt")))
    g.add((ONT, VANN.preferredNamespaceUri, Literal(str(MT))))

    for name, parent, en, mn, defi, ext in CLASSES:
        c = MT[name]
        g.add((c, RDF.type, OWL.Class))
        g.add((c, RDFS.label, Literal(en, lang="en")))
        g.add((c, RDFS.label, Literal(mn, lang="mn")))
        g.add((c, SKOS.definition, Literal(defi, lang="en")))
        if parent:
            g.add((c, RDFS.subClassOf, MT[parent]))
        for e in ext:  # alignment: our class is a specialisation of the reference class
            g.add((c, RDFS.subClassOf, e))
            g.add((e, RDF.type, OWL.Class))

    # disjointness among top-level kinds and among subclasses
    def all_disjoint(names):
        b = BNode()
        g.add((b, RDF.type, OWL.AllDisjointClasses))
        lst = BNode()
        Collection(g, lst, [MT[n] for n in names])
        g.add((b, OWL.members, lst))
    all_disjoint(["AdministrativeUnit", "GeographicFeature", "Accommodation", "ServicePoint", "Activity",
                  "ActivityOffer", "TourRoute", "RouteStop"])
    all_disjoint(["Aimag", "CapitalCity", "Soum", "District"])
    all_disjoint(["Lake", "River", "MountainRange", "Desert", "Plateau"])
    all_disjoint(["TouristCamp", "Resort", "Lodge", "Homestay", "Hotel"])

    for name, dom, rng, en, mn, sup, chars, inv in OBJ_PROPS:
        p = MT[name]
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.domain, MT[dom]))
        g.add((p, RDFS.range, MT[rng]))
        g.add((p, RDFS.label, Literal(en, lang="en")))
        g.add((p, RDFS.label, Literal(mn, lang="mn")))
        if sup is not None:
            g.add((p, RDFS.subPropertyOf, sup))
            g.add((sup, RDF.type, OWL.ObjectProperty))
        for ch in chars:
            g.add((p, RDF.type, ch))
        if name in FUNCTIONAL_OBJ:
            g.add((p, RDF.type, OWL.FunctionalProperty))
        if inv:
            q = MT[inv]
            g.add((q, RDF.type, OWL.ObjectProperty))
            g.add((q, OWL.inverseOf, p))
            g.add((q, RDFS.label, Literal(re.sub(r"([A-Z])", r" \1", inv).lower(), lang="en")))
    g.remove((MT.isPartOf, RDF.type, OWL.FunctionalProperty))  # transitive => cannot also be functional in OWL DL

    for name, dom, rng, en, mn, sup, func in DATA_PROPS:
        p = MT[name]
        g.add((p, RDF.type, OWL.DatatypeProperty))
        if dom:
            g.add((p, RDFS.domain, MT[dom]))
        if rng is not None:
            g.add((p, RDFS.range, rng))
        g.add((p, RDFS.label, Literal(en, lang="en")))
        g.add((p, RDFS.label, Literal(mn, lang="mn")))
        if sup is not None:
            g.add((p, RDFS.subPropertyOf, sup))
            g.add((sup, RDF.type, OWL.DatatypeProperty))
        if func:
            g.add((p, RDF.type, OWL.FunctionalProperty))

    # provenance / linking annotation properties
    for ap, lab in ((DCTERMS.source, "source"), (SDO.sameAs, "same as (Wikidata)"), (DCTERMS.date, "collection date")):
        g.add((ap, RDF.type, OWL.AnnotationProperty))
        g.add((ap, RDFS.label, Literal(lab, lang="en")))
    for ap in (SKOS.definition, DCTERMS.title, DCTERMS.description, DCTERMS.creator, DCTERMS.created,
               DCTERMS.license, VANN.preferredNamespacePrefix, VANN.preferredNamespaceUri):
        g.add((ap, RDF.type, OWL.AnnotationProperty))

    # key restrictions from the ER model (every entity must be located)
    def some(cls, prop, target):
        r = BNode()
        g.add((r, RDF.type, OWL.Restriction))
        g.add((r, OWL.onProperty, MT[prop]))
        g.add((r, OWL.someValuesFrom, MT[target]))
        g.add((MT[cls], RDFS.subClassOf, r))
    some("Soum", "isPartOf", "Aimag")
    some("District", "isPartOf", "CapitalCity")
    some("ActivityOffer", "ofActivity", "Activity")
    some("ActivityOffer", "offeredBy", "Accommodation")
    some("RouteStop", "isStopOf", "TourRoute")
    some("RouteStop", "visits", "TouristAttraction")
    some("ActivityOffer", "takesPlaceAt", "GeographicFeature")
    some("TourRoute", "startsAt", "AdministrativeUnit")
    return g


# ----------------------------------------------------------------------------------------- ABox
def lit(v, dt):
    if v is None or v == "" or (isinstance(v, float) and pd.isna(v)):
        return None
    if dt == XSD.integer:
        return Literal(int(float(v)), datatype=XSD.integer)
    if dt == XSD.decimal:
        return Literal(str(round(float(v), 6)), datatype=XSD.decimal)
    if dt == XSD.boolean:
        return Literal(str(v).lower() == "true", datatype=XSD.boolean)
    return Literal(str(v))


def iri(entity_id):
    return RES[re.sub(r"[^A-Za-z0-9_\-]", "_", entity_id)]


def abox():
    g = Graph()
    bind(g)
    rd = lambda n: pd.read_csv(ETYPE_DIR / f"{n}.csv", dtype=str, keep_default_na=False)

    def common(s, r, cls):
        g.add((s, RDF.type, MT[cls]))
        g.add((s, RDF.type, OWL.NamedIndividual))
        if r.get("name"):
            g.add((s, RDFS.label, Literal(r["name"], lang="en")))
            g.add((s, MT.name, Literal(r["name"], lang="en")))
        if r.get("name_mn"):
            g.add((s, RDFS.label, Literal(r["name_mn"], lang="mn")))
            g.add((s, MT.name, Literal(r["name_mn"], lang="mn")))
        for col, prop, dt in (("latitude", MT.latitude, XSD.decimal), ("longitude", MT.longitude, XSD.decimal),
                              ("elevation_m", MT.elevationM, XSD.decimal), ("source_id", MT.sourceId, XSD.string),
                              ("coordinate_quality", MT.coordinateQuality, XSD.string)):
            v = lit(r.get(col), dt)
            if v is not None:
                g.add((s, prop, v))
        if r.get("source"):
            g.add((s, DCTERMS.source, Literal(r["source"])))
        if r.get("wikidata_qid"):
            g.add((s, SDO.sameAs, WD[r["wikidata_qid"]]))
        if r.get("located_in_unit_id"):
            g.add((s, MT.isLocatedIn, iri(r["located_in_unit_id"])))

    for r in rd("administrative_unit").to_dict("records"):
        s = iri(r["unit_id"])
        common(s, r, LEVEL_CLASS[r["level"]])
        g.add((s, MT.level, Literal(r["level"])))
        if r["code"]:
            g.add((s, MT.code, Literal(r["code"])))
        if r["area_km2"]:
            g.add((s, MT.areaKm2, lit(r["area_km2"], XSD.decimal)))
        if r["part_of_unit_id"]:
            g.add((s, MT.isPartOf, iri(r["part_of_unit_id"])))

    for r in rd("geographic_feature").to_dict("records"):
        s = iri(r["feature_id"])
        common(s, r, FEATURE_CLASS.get(r["feature_type"], "GeographicFeature"))
        g.add((s, MT.featureType, Literal(r["feature_type"])))
        if r["note"]:
            g.add((s, RDFS.comment, Literal(r["note"], lang="en")))

    for r in rd("tourist_attraction").to_dict("records"):
        s = iri(r["attraction_id"])
        common(s, r, "TouristAttraction")
        g.add((s, MT.attractionType, Literal(r["attraction_type"])))
        if r["description"]:
            g.add((s, MT.description, Literal(r["description"], lang="en")))
        if r["entrance_fee"]:
            g.add((s, MT.entranceFee, lit(r["entrance_fee"], XSD.decimal)))
        if r["situated_at_feature_id"]:
            g.add((s, MT.isSituatedAt, iri(r["situated_at_feature_id"])))

    for r in rd("accommodation").to_dict("records"):
        s = iri(r["accommodation_id"])
        common(s, r, ACC_CLASS.get(r["accommodation_type"], "Accommodation"))
        g.add((s, MT.accommodationType, Literal(r["accommodation_type"])))
        if r["accommodation_subtype"]:
            g.add((s, MT.description, Literal(r["accommodation_subtype"], lang="en")))
        if r["capacity"]:
            g.add((s, MT.capacity, lit(r["capacity"], XSD.integer)))
        if r["open_season"]:
            g.add((s, MT.openSeason, Literal(r["open_season"])))
            a, b = r["open_season"].split("-")
            g.add((s, MT.openMonth, Literal(int(a), datatype=XSD.integer)))
            g.add((s, MT.closeMonth, Literal(int(b), datatype=XSD.integer)))
        if r["phone"]:
            g.add((s, MT.phone, Literal(r["phone"])))
        if r["listed_near_attraction_id"]:
            g.add((s, MT.listedNearAttraction, iri(r["listed_near_attraction_id"])))
        g.add((s, MT.verified, lit(r["verified"], XSD.boolean)))

    for r in rd("service_point").to_dict("records"):
        s = iri(r["service_id"])
        common(s, r, SERVICE_CLASS.get(r["service_type"], "ServicePoint"))
        g.add((s, MT.serviceType, Literal(r["service_type"])))
        if r.get("opening_hours"):
            g.add((s, MT.openingHours, Literal(r["opening_hours"])))

    for r in rd("activity").to_dict("records"):
        s = iri(r["activity_id"])
        common(s, r, "Activity")
        g.add((s, SKOS.prefLabel, Literal(r["name"], lang="en")))
        g.add((s, MT.activityCategory, Literal(r["activity_category"])))

    for r in rd("activity_offer").to_dict("records"):
        s = iri(f"OFFER-{r['accommodation_id']}-{r['activity_id']}-{r['season']}")
        g.add((s, RDF.type, MT.ActivityOffer))
        g.add((iri(r["accommodation_id"]), MT.provides, s))
        g.add((iri(r["activity_id"]), MT.isOfferedAs, s))
        g.add((s, RDF.type, OWL.NamedIndividual))
        g.add((s, RDFS.label, Literal(f"{r['activity_id']} offer by {r['accommodation_id']} ({r['season']})", lang="en")))
        for col, prop, dt in (("season", MT.season, XSD.string), ("price", MT.price, XSD.decimal),
                              ("currency", MT.currency, XSD.string), ("duration_hours", MT.durationHours, XSD.decimal)):
            v = lit(r.get(col), dt)
            if v is not None:
                g.add((s, prop, v))
        if r.get("feature_id"):
            g.add((s, MT.takesPlaceAt, iri(r["feature_id"])))
        if r.get("price_note"):
            g.add((s, RDFS.comment, Literal(r["price_note"], lang="en")))
        if r.get("source"):
            g.add((s, DCTERMS.source, URIRef(r["source"])))
        if r.get("collection_date"):
            g.add((s, DCTERMS.date, Literal(r["collection_date"], datatype=XSD.date)))

    for r in rd("tour_route").to_dict("records"):
        s = iri(r["route_id"])
        g.add((s, RDF.type, MT.TourRoute))
        g.add((s, RDF.type, OWL.NamedIndividual))
        g.add((s, RDFS.label, Literal(r["name"], lang="en")))
        if r["duration_days"]:
            g.add((s, MT.durationDays, lit(r["duration_days"], XSD.integer)))
        if r["start_unit_id"]:
            g.add((s, MT.startsAt, iri(r["start_unit_id"])))
        if r["operator"]:
            g.add((s, MT.operator, Literal(r["operator"])))
        g.add((s, DCTERMS.source, URIRef(r["source"])))
        g.add((s, DCTERMS.date, Literal(r["collection_date"], datatype=XSD.date)))
    for r in rd("route_stop").to_dict("records"):
        s = iri(f"{r['route_id']}-STOP-{r['stop_order']}")
        g.add((s, RDF.type, MT.RouteStop))
        g.add((s, RDF.type, OWL.NamedIndividual))
        g.add((s, RDFS.label, Literal(f"{r['route_id']} stop {r['stop_order']} (day {r['day_number']})", lang="en")))
        g.add((iri(r["route_id"]), MT.consistsOf, s))
        g.add((s, MT.stopOrder, lit(r["stop_order"], XSD.integer)))
        g.add((s, MT.dayNumber, lit(r["day_number"], XSD.integer)))
        g.add((s, MT.visits, iri(r["attraction_id"])))
    return g


def main():
    t = tbox()
    a = abox()
    t.serialize(OUT / "mntourism.ttl", format="turtle")
    data_ont = URIRef(BASE + "/data")
    a.add((data_ont, RDF.type, OWL.Ontology))
    a.add((data_ont, OWL.imports, ONT))
    a.serialize(OUT / "mntourism-data.ttl", format="turtle")
    kg = t + a
    bind(kg)
    kg.remove((data_ont, None, None))
    kg.serialize(OUT / "mntourism-kg.ttl", format="turtle")
    kg.serialize(OUT / "mntourism-kg.owl", format="xml")
    print(f"TBox triples: {len(t)}  ABox triples: {len(a)}  KG triples: {len(kg)}")
    n = lambda q: len(list(t.subjects(RDF.type, q)))
    print(f"classes: {n(OWL.Class)}  object props: {n(OWL.ObjectProperty)}  datatype props: {n(OWL.DatatypeProperty)}")
    print(f"individuals: {len(set(a.subjects(RDF.type, OWL.NamedIndividual)))}")


if __name__ == "__main__":
    main()
