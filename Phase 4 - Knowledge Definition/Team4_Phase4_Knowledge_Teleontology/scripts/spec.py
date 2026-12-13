"""Team 4 - Phase 4 Knowledge Definition: modelling decisions (knowledge layer).

Every element refers to a concept of the language resource by its 'KG name' (Phase 3, column "KG name").
Concepts added in Phase 4 (revisit of the language definition) are listed in NEW_CONCEPTS.
"""

# ------------------------------------------------------------------ concepts added in Phase 4
# key: (ConceptID, UKC GID, word-en, gloss-en (UKC), word-mn, gloss-mn, UKC mn lemma, kind, reason)
# UKC data retrieved 2026-12-03 from https://ukc.datascientia.eu (api/ukc/concepts, api/ukc/synsetsbyconceptid)
NEW_CONCEPTS = {
    "Entity": ("UKC-1", 1, "entity",
               "that which is perceived or known or inferred to have its own distinct existence (living or nonliving)",
               "биет, нэгж", "өөрийн гэсэн тодорхой оршихуйтай гэж мэдэгдэх, хүлээн авагдах эсвэл дүгнэгдэх зүйл (амьд ба амьгүй)",
               "нэгж", "GeneralEType", "root of the knowledge teleontology (Entity_GID_1, Protégé guidelines)"),
    "Location": ("UKC-50", 132, "location", "a point or extent in space",
                 "байршил", "орон зай дахь цэг буюу хэсэг", "байрлал", "GeneralEType",
                 "general EType of all located ETypes; replaces the Phase 3 concept 'place' (topographic point), whose UKC sense is too narrow"),
    "AbstractEntity": ("UKC-20", 102, "abstract entity", "an entity that exists only abstractly",
                       "хийсвэр биет", "зөвхөн хийсвэр байдлаар оршдог зүйл", "", "GeneralEType",
                       "general EType of offers, routes and route stops (schema:Intangible)"),
    "Event": ("UKC-56", 138, "event", "something that happens at a given place and time",
              "үйл явдал", "тодорхой газар, цаг хугацаанд болж буй зүйл", "хэрэг", "GeneralEType",
              "general EType of Act / Activity"),
    "Act": ("UKC-58", 140, "act, human action, human activity", "something that people do or cause to happen",
            "үйлдэл", "хүмүүсийн хийдэг эсвэл бий болгодог зүйл", "үйлдэл", "GeneralEType",
            "UKC hypernym of 'activity'"),
    "Facility": ("UKC-17619", 17982, "facility, installation",
                 "a building or place that provides a particular service or is used for a particular industry",
                 "байгууламж", "тодорхой үйлчилгээ үзүүлдэг эсвэл тодорхой үйл ажиллагаанд ашиглагддаг барилга, газар",
                 "барилга, газар, байгууламж", "GeneralEType",
                 "common parent of Accommodation and ServicePoint (both provide a service at a location)"),
    "BodyOfWater": ("UKC-45954", 49198, "body of water, water",
                    "the part of the earth's surface covered with water (such as a river or lake or ocean)",
                    "усан сан, усны биет", "дэлхийн гадаргын усаар хучигдсан хэсэг (гол, нуур, далай гэх мэт)",
                    "усны эх", "GeneralEType", "groups Lake and River as in schema.org (schema:BodyOfWater)"),
    "Meter": ("UKC-64740", 72431, "metre, meter, m",
              "the basic unit of length adopted under the Systeme International d'Unites (approximately 1.094 yards)",
              "метр", "Олон улсын нэгжийн системээр (SI) тогтоосон уртын үндсэн нэгж", "", "Value",
              "unit of has_elevation (elevation_m); missing in the Phase 3 resource"),
}

# ------------------------------------------------------------------ reference knowledge teleontologies
SDO = "https://schema.org/"
GN = "https://www.geonames.org/ontology#"
GEO = "http://www.w3.org/2003/01/geo/wgs84_pos#"
OSM = "https://wiki.openstreetmap.org/wiki/"
WD = "http://www.wikidata.org/entity/"
DCT = "http://purl.org/dc/terms/"

# ------------------------------------------------------------------ ETypes
# (KG name, parent KG name, focus, in teleology (leaf with data), [(match, reference IRI)], source file, filter (col, value))
# match: exact | close | broad (= the reference element is broader than ours)
ETYPES = [
    ("Entity", None, "-", False, [], None, None),
    ("Location", "Entity", "Common", False, [("close", SDO + "Place")], None, None),
    ("AbstractEntity", "Entity", "Common", False, [("close", SDO + "Intangible")], None, None),
    ("Event", "Entity", "Common", False, [("close", SDO + "Event")], None, None),
    ("Act", "Event", "Common", False, [("close", SDO + "Action")], None, None),

    ("AdministrativeUnit", "Location", "Common", False, [("exact", SDO + "AdministrativeArea")], None, None),
    ("Aimag", "AdministrativeUnit", "Common", True, [("close", GN + "A.ADM1")], "administrative_unit", ("level", "aimag")),
    ("CapitalCity", "AdministrativeUnit", "Common", True, [("broad", SDO + "City"), ("exact", GN + "P.PPLC")], "administrative_unit", ("level", "capital")),
    ("Soum", "AdministrativeUnit", "Common", True, [("close", GN + "A.ADM2")], "administrative_unit", ("level", "soum")),
    ("District", "AdministrativeUnit", "Common", True, [("close", GN + "A.ADM2")], "administrative_unit", ("level", "district")),

    ("GeographicFeature", "Location", "Common", False, [("exact", SDO + "Landform"), ("close", GN + "Feature")], None, None),
    ("BodyOfWater", "GeographicFeature", "Common", False, [("exact", SDO + "BodyOfWater")], None, None),
    ("Lake", "BodyOfWater", "Common", True, [("exact", SDO + "LakeBodyOfWater"), ("exact", GN + "H.LK"), ("exact", WD + "Q23397")], "geographic_feature", ("feature_type", "Lake")),
    ("River", "BodyOfWater", "Common", True, [("exact", SDO + "RiverBodyOfWater"), ("exact", GN + "H.STM"), ("exact", WD + "Q4022")], "geographic_feature", ("feature_type", "River")),
    ("MountainRange", "GeographicFeature", "Common", True, [("close", SDO + "Mountain"), ("exact", GN + "T.MTS"), ("exact", WD + "Q46831")], "geographic_feature", ("feature_type", "Mountain Range")),
    ("Desert", "GeographicFeature", "Common", True, [("broad", SDO + "Landform"), ("exact", GN + "T.DSRT"), ("exact", WD + "Q8514")], "geographic_feature", ("feature_type", "Desert")),
    ("Plateau", "GeographicFeature", "Common", True, [("broad", SDO + "Landform"), ("exact", GN + "T.PLAT"), ("exact", WD + "Q75520")], "geographic_feature", ("feature_type", "Plateau")),

    ("TouristAttraction", "Location", "Core", True, [("exact", SDO + "TouristAttraction"), ("exact", OSM + "Tag:tourism%3Dattraction")], "tourist_attraction", None),

    ("Facility", "Location", "Core", False, [("close", SDO + "LocalBusiness")], None, None),
    ("Accommodation", "Facility", "Core", False, [("exact", SDO + "LodgingBusiness")], None, None),
    ("TouristCamp", "Accommodation", "Core", True, [("close", SDO + "Campground"), ("close", OSM + "Tag:tourism%3Dcamp_site")], "accommodation", ("accommodation_type", "Tourist Camp")),
    ("Resort", "Accommodation", "Core", True, [("exact", SDO + "Resort"), ("exact", OSM + "Tag:leisure%3Dresort")], "accommodation", ("accommodation_type", "Resort")),
    ("Lodge", "Accommodation", "Core", True, [("broad", SDO + "LodgingBusiness"), ("close", OSM + "Tag:tourism%3Dchalet")], "accommodation", ("accommodation_type", "Lodge")),
    ("Homestay", "Accommodation", "Core", True, [("broad", SDO + "LodgingBusiness")], "accommodation", ("accommodation_type", "Homestay")),
    ("Hotel", "Accommodation", "Core", True, [("exact", SDO + "Hotel"), ("exact", OSM + "Tag:tourism%3Dhotel")], "accommodation", ("accommodation_type", "Hotel")),
    ("ServicePoint", "Facility", "Contextual", False, [("close", SDO + "LocalBusiness")], None, None),
    ("Restaurant", "ServicePoint", "Contextual", True, [("exact", SDO + "Restaurant"), ("exact", OSM + "Tag:amenity%3Drestaurant")], "service_point", ("service_type", "Restaurant")),
    ("FuelStation", "ServicePoint", "Contextual", True, [("exact", SDO + "GasStation"), ("exact", OSM + "Tag:amenity%3Dfuel")], "service_point", ("service_type", "Fuel Station")),

    ("Activity", "Act", "Core", True, [("broad", SDO + "Action")], "activity", None),
    ("ActivityOffer", "AbstractEntity", "Contextual", True, [("broad", SDO + "Offer")], "activity_offer", None),
    ("TourRoute", "AbstractEntity", "Contextual", True, [("exact", SDO + "TouristTrip")], "tour_route", None),
    ("RouteStop", "AbstractEntity", "Contextual", True, [("broad", SDO + "ListItem")], "route_stop", None),
]
# ------------------------------------------------------------------ specific sub-ETypes (teleontology only)
# The Phase 3 language resource defines 27 further sub-types (Kind = SubType) that are values of the type columns
# (feature_type, attraction_type, accommodation_type, service_type) but have no rows of their own in v0.9.
# They complete the general-to-specific hierarchy of the teleontology; in the teleology they are not classes
# (TouristAttraction keeps them as has_type values, the others have no data yet).
# (KG name, parent, [(match, reference IRI)], (type column, value))
SUB_ETYPES = [
    ("Mountain", "GeographicFeature", [("exact", SDO + "Mountain"), ("exact", GN + "T.MT"), ("exact", WD + "Q8502")], ("feature_type", "Mountain")),
    ("Volcano", "Mountain", [("exact", SDO + "Volcano"), ("exact", GN + "T.VLC"), ("exact", OSM + "Tag:natural%3Dvolcano")], ("feature_type", "Volcano")),
    ("MountainPass", "GeographicFeature", [("exact", GN + "T.PASS"), ("exact", OSM + "Tag:mountain_pass%3Dyes"), ("broad", SDO + "Landform")], ("feature_type", "Mountain Pass")),
    ("Cave", "GeographicFeature", [("close", OSM + "Tag:natural%3Dcave_entrance"), ("exact", WD + "Q35509"), ("broad", SDO + "Landform")], ("feature_type", "Cave")),
    ("Glacier", "GeographicFeature", [("exact", GN + "H.GLCR"), ("exact", OSM + "Tag:natural%3Dglacier"), ("broad", SDO + "Landform")], ("feature_type", "Glacier")),
    ("SandDunes", "GeographicFeature", [("exact", GN + "T.DUNE"), ("exact", OSM + "Tag:natural%3Ddune"), ("broad", SDO + "Landform")], ("feature_type", "Sand Dunes")),
    ("Valley", "GeographicFeature", [("exact", GN + "T.VAL"), ("exact", OSM + "Tag:natural%3Dvalley"), ("broad", SDO + "Landform")], ("feature_type", "Valley")),
    ("Canyon", "Valley", [("exact", GN + "T.CNYN"), ("exact", WD + "Q150784"), ("broad", SDO + "Landform")], ("feature_type", "Canyon")),
    ("Spring", "BodyOfWater", [("exact", GN + "H.SPNG"), ("exact", OSM + "Tag:natural%3Dspring"), ("broad", SDO + "BodyOfWater")], ("feature_type", "Spring")),
    ("HotSpring", "Spring", [("exact", GN + "H.SPNH"), ("exact", OSM + "Tag:natural%3Dhot_spring"), ("broad", SDO + "BodyOfWater")], ("feature_type", "Hot Spring")),
    ("Waterfall", "BodyOfWater", [("exact", SDO + "Waterfall"), ("exact", GN + "H.FLLS"), ("exact", OSM + "Tag:waterway%3Dwaterfall")], ("feature_type", "Waterfall")),
    ("Wetland", "BodyOfWater", [("exact", GN + "H.WTLD"), ("exact", OSM + "Tag:natural%3Dwetland"), ("broad", SDO + "BodyOfWater")], ("feature_type", "Wetland")),

    ("Museum", "TouristAttraction", [("exact", SDO + "Museum"), ("exact", GN + "S.MUS"), ("exact", OSM + "Tag:tourism%3Dmuseum")], ("attraction_type", "Museum")),
    ("ReligiousSite", "TouristAttraction", [("close", SDO + "PlaceOfWorship"), ("close", OSM + "Tag:amenity%3Dplace_of_worship")], ("attraction_type", "Religious Site")),
    ("Monastery", "ReligiousSite", [("exact", GN + "S.MSTY"), ("exact", OSM + "Tag:amenity%3Dmonastery"), ("exact", WD + "Q44613")], ("attraction_type", "Monastery")),
    ("ProtectedArea", "TouristAttraction", [("exact", OSM + "Tag:boundary%3Dprotected_area"), ("exact", WD + "Q473972")], ("attraction_type", "Protected Area")),
    ("NationalPark", "ProtectedArea", [("exact", OSM + "Tag:boundary%3Dnational_park"), ("exact", WD + "Q46169"), ("broad", SDO + "Park")], ("attraction_type", "National Park")),
    ("HistoricSite", "TouristAttraction", [("exact", GN + "S.HSTS"), ("close", SDO + "LandmarksOrHistoricalBuildings"), ("close", OSM + "Key:historic")], ("attraction_type", "Historic Site")),
    ("ArchaeologicalSite", "HistoricSite", [("exact", OSM + "Tag:historic%3Darchaeological_site"), ("exact", WD + "Q839954"), ("close", GN + "S.ANS")], ("attraction_type", "Archaeological Site")),
    ("Viewpoint", "TouristAttraction", [("exact", OSM + "Tag:tourism%3Dviewpoint")], ("attraction_type", "Viewpoint")),
    ("Park", "TouristAttraction", [("exact", SDO + "Park"), ("exact", GN + "L.PRK"), ("exact", OSM + "Tag:leisure%3Dpark")], ("attraction_type", "Park")),
    ("NaturalLandmark", "TouristAttraction", [("broad", SDO + "TouristAttraction")], ("attraction_type", "Natural Landmark")),

    ("Guesthouse", "Accommodation", [("exact", OSM + "Tag:tourism%3Dguest_house"), ("broad", SDO + "LodgingBusiness")], ("accommodation_type", "Guesthouse")),
    ("Hostel", "Accommodation", [("exact", SDO + "Hostel"), ("exact", OSM + "Tag:tourism%3Dhostel")], ("accommodation_type", "Hostel")),
    ("Ger", "Accommodation", [("broad", SDO + "Accommodation")], ("accommodation_type", "Ger")),

    ("MedicalPoint", "ServicePoint", [("close", SDO + "MedicalClinic"), ("close", OSM + "Tag:amenity%3Dclinic")], ("service_type", "Medical Point")),
    ("Shop", "ServicePoint", [("close", SDO + "Store"), ("close", OSM + "Key:shop")], ("service_type", "Shop")),
    ("TransportHub", "ServicePoint", [("broad", SDO + "CivicStructure")], ("service_type", "Transport Hub")),
    ("Airport", "TransportHub", [("exact", SDO + "Airport"), ("exact", GN + "S.AIRP"), ("exact", OSM + "Tag:aeroway%3Daerodrome")], ("service_type", "Airport")),
    ("BusStation", "TransportHub", [("exact", SDO + "BusStation"), ("exact", GN + "S.BUSTN"), ("exact", OSM + "Tag:amenity%3Dbus_station")], ("service_type", "Bus Station")),
]
_FOCUS = {e[0]: e[2] for e in ETYPES}
for _n, _p, _m, _flt in SUB_ETYPES:
    _FOCUS[_n] = _FOCUS[_p]
    ETYPES.append((_n, _p, _FOCUS[_p], False, _m, None, _flt))
SUBTYPE_NAMES = {s[0] for s in SUB_ETYPES}

# leaf ETypes kept in the teleology although the v0.9 filtered data has no row for them: they are required by
# CQ4/CQ8 and are populated by the OpenStreetMap records of standard dataset v1.0 (Section 6.7)
EMPTY_IN_V09 = {"Hotel", "Restaurant", "FuelStation"}

DISJOINT = [
    ["Location", "AbstractEntity", "Event"],
    ["AdministrativeUnit", "GeographicFeature", "Facility"],
    ["Aimag", "CapitalCity", "Soum", "District"],
    ["BodyOfWater", "MountainRange", "Mountain", "MountainPass", "Cave", "Glacier", "SandDunes", "Valley", "Desert", "Plateau"],
    ["Lake", "River", "Spring", "Waterfall", "Wetland"],
    ["Accommodation", "ServicePoint"],
    # Ger is left out: a ger is also the lodging unit of a tourist camp
    ["TouristCamp", "Resort", "Lodge", "Homestay", "Hotel", "Guesthouse", "Hostel"],
    ["Restaurant", "FuelStation", "MedicalPoint", "Shop", "TransportHub"],
    ["Airport", "BusStation"],
    # attraction sub-types are not disjoint: a monastery is also a historic site, a national park a natural landmark
    ["ActivityOffer", "TourRoute", "RouteStop"],
]

# ------------------------------------------------------------------ object properties
# (name, concept KG name, domain, range, characteristics, inverse-of, [(match, ref)], mandatory on domain)
OBJ_PROPS = [
    ("isPartOf", "isPartOf", ["AdministrativeUnit"], "AdministrativeUnit", ["Transitive"], None, [("close", SDO + "containedInPlace")], False),
    ("isLocatedIn", "isLocatedIn", ["Location"], "AdministrativeUnit", ["Functional"], None, [("close", SDO + "containedInPlace")], False),
    ("contains", "contains", ["AdministrativeUnit"], "Location", [], "isLocatedIn", [("close", SDO + "containsPlace")], False),
    ("isSituatedAt", "isSituatedAt", ["TouristAttraction"], "GeographicFeature", ["Functional"], None, [], False),
    ("listedNear", "listedNear", ["Accommodation"], "TouristAttraction", [], None, [], False),
    ("provides", "provides", ["Accommodation"], "ActivityOffer", ["InverseFunctional"], None, [("exact", SDO + "makesOffer")], False),
    ("offeredBy", "provides", ["ActivityOffer"], "Accommodation", ["Functional"], "provides", [("exact", SDO + "offeredBy")], True),
    ("isOfferedAs", "isOfferedAs", ["Activity"], "ActivityOffer", ["InverseFunctional"], None, [], False),
    ("ofActivity", "isOfferedAs", ["ActivityOffer"], "Activity", ["Functional"], "isOfferedAs", [("close", SDO + "itemOffered")], True),
    ("takesPlaceAt", "takesPlaceAt", ["ActivityOffer"], "GeographicFeature", ["Functional"], None, [("close", SDO + "availableAtOrFrom")], False),
    ("consistsOf", "consistsOf", ["TourRoute"], "RouteStop", ["InverseFunctional"], None, [("close", SDO + "itinerary")], False),
    ("isStopOf", "consistsOf", ["RouteStop"], "TourRoute", ["Functional"], "consistsOf", [], True),
    ("visits", "visits", ["RouteStop"], "TouristAttraction", ["Functional"], None, [("close", SDO + "item")], True),
    ("startsAt", "startsAt", ["TourRoute"], "AdministrativeUnit", ["Functional"], None, [], False),
]

# ------------------------------------------------------------------ data properties
# (name, concept KG name, domain, datatype, functional, unit concept, [(match, ref)], mandatory)
DATA_PROPS = [
    ("identifier", "identifier", ["Entity"], "string", True, None, [("close", SDO + "identifier"), ("close", DCT + "identifier")], True),
    ("name", "name", ["Location", "Activity", "TourRoute"], "string", False, None, [("exact", SDO + "name")], True),
    ("code", "code", ["AdministrativeUnit"], "string", True, None, [], False),
    ("area", "area", ["AdministrativeUnit"], "float", True, "kilometer", [], False),
    ("latitude", "latitude", ["Location"], "float", True, None, [("exact", GEO + "lat"), ("exact", SDO + "latitude")], False),
    ("longitude", "longitude", ["Location"], "float", True, None, [("exact", GEO + "long"), ("exact", SDO + "longitude")], False),
    ("elevation", "elevation", ["Location"], "float", True, "Meter", [("close", SDO + "elevation")], False),
    ("coordinateQuality", "coordinateQuality", ["Location"], "string", True, None, [], False),
    ("type", "type", ["TouristAttraction", "Activity"], "string", True, None, [("close", SDO + "additionalType")], False),
    ("description", "description", ["TouristAttraction"], "string", False, None, [("exact", SDO + "description")], False),
    ("entranceFee", "entranceFee", ["TouristAttraction"], "float", True, "Tugrik", [], False),
    ("phone", "phone", ["Facility"], "string", False, None, [("exact", SDO + "telephone")], False),
    ("capacity", "capacity", ["Accommodation"], "int", True, None, [("close", SDO + "maximumAttendeeCapacity")], False),
    ("openSeason", "openSeason", ["Accommodation"], "string", True, "month", [], False),
    ("verified", "verified", ["Accommodation"], "boolean", True, None, [], False),
    ("openingHours", "openingHours", ["ServicePoint"], "string", False, None, [("exact", SDO + "openingHours"), ("exact", OSM + "Key:opening_hours")], False),
    ("category", "category", ["Activity"], "string", True, None, [("close", SDO + "category")], False),
    ("season", "season", ["ActivityOffer"], "string", True, None, [], True),
    ("price", "price", ["ActivityOffer"], "float", True, None, [("exact", SDO + "price")], False),
    ("currency", "currency", ["ActivityOffer"], "string", True, None, [("close", SDO + "priceCurrency")], False),
    ("durationInHours", "duration", ["ActivityOffer"], "float", True, "hour", [("close", SDO + "duration")], False),
    ("durationInDays", "duration", ["TourRoute"], "int", True, "day", [("close", SDO + "duration")], False),
    ("operator", "operator", ["TourRoute"], "string", False, None, [("close", SDO + "provider")], False),
    ("stopOrder", "stopOrder", ["RouteStop"], "int", True, None, [("exact", SDO + "position")], True),
    ("day", "day", ["RouteStop"], "int", True, None, [], False),
    ("note", "note", ["ActivityOffer"], "string", False, None, [("close", SDO + "comment")], False),
    ("source", "source", ["Entity"], "string", False, None, [("close", DCT + "source")], False),
    ("sourceIdentifier", "identifier", ["Location"], "string", False, None, [], False),
    ("wikidataIdentifier", "identifier", ["Location"], "string", True, None, [("close", SDO + "sameAs")], False),
    ("date", "date", ["ActivityOffer", "TourRoute"], "datetime", True, None, [("close", DCT + "date")], False),
]

# ------------------------------------------------------------------ dataset alignment (data layer)
# source column -> teleology property (None = column absorbed by the EType / dropped; reason in DROPPED)
COLMAP = {
    "administrative_unit": {"unit_id": "identifier", "name": "name@en", "name_mn": "name@mn", "level": None,
        "type_concept_id": None, "code": "code", "area_km2": "area", "part_of_unit_id": "isPartOf",
        "latitude": "latitude", "longitude": "longitude", "source": "source", "source_id": "sourceIdentifier"},
    "geographic_feature": {"feature_id": "identifier", "name": "name@en", "name_mn": "name@mn", "feature_type": None,
        "type_concept_id": None, "latitude": "latitude", "longitude": "longitude", "elevation_m": "elevation",
        "located_in_unit_id": "isLocatedIn", "wikidata_qid": "wikidataIdentifier", "source": "source",
        "source_id": "sourceIdentifier"},
    "tourist_attraction": {"attraction_id": "identifier", "name": "name@en", "name_mn": "name@mn",
        "attraction_type": "type", "type_concept_id": None, "description": "description", "latitude": "latitude",
        "longitude": "longitude", "entrance_fee": "entranceFee", "located_in_unit_id": "isLocatedIn",
        "situated_at_feature_id": "isSituatedAt", "elevation_m": "elevation", "coordinate_quality": "coordinateQuality",
        "wikidata_qid": "wikidataIdentifier", "source": "source", "source_id": "sourceIdentifier"},
    "accommodation": {"accommodation_id": "identifier", "name": "name@en", "name_mn": "name@mn",
        "accommodation_type": None, "type_concept_id": None, "capacity": "capacity", "latitude": "latitude",
        "longitude": "longitude", "phone": "phone", "open_season": "openSeason", "located_in_unit_id": "isLocatedIn",
        "listed_near_attraction_id": "listedNear", "verified": "verified", "source": "source",
        "source_id": "sourceIdentifier", "wikidata_qid": "wikidataIdentifier"},
    "service_point": {"service_id": "identifier", "name": "name@en", "name_mn": "name@mn", "service_type": None,
        "type_concept_id": None, "opening_hours": "openingHours", "latitude": "latitude", "longitude": "longitude",
        "phone": "phone", "located_in_unit_id": "isLocatedIn", "source": "source", "source_id": "sourceIdentifier",
        "wikidata_qid": "wikidataIdentifier"},
    "activity": {"activity_id": "identifier", "name": "name@en", "name_mn": "name@mn", "activity_concept_id": None,
        "activity_category": "category"},
    "activity_offer": {"accommodation_id": "offeredBy", "activity_id": "ofActivity", "season": "season",
        "price": "price", "currency": "currency", "duration_hours": "durationInHours", "feature_id": "takesPlaceAt",
        "price_note": "note", "source": "source", "collection_date": "date"},
    "tour_route": {"route_id": "identifier", "name": "name@en", "duration_days": "durationInDays",
        "start_unit_id": "startsAt", "operator": "operator", "source": "source", "collection_date": "date"},
    "route_stop": {"route_id": "isStopOf", "stop_order": "stopOrder", "day_number": "day",
        "attraction_id": "visits", "source": "source"},
}
DROPPED = {
    "level": "absorbed by the EType: the value selects the leaf EType (Aimag, CapitalCity, Soum, District)",
    "feature_type": "absorbed by the EType: the value selects the leaf EType (Lake, River, MountainRange, Desert, Plateau)",
    "accommodation_type": "absorbed by the EType: the value selects the leaf EType (TouristCamp, Resort, Lodge, Homestay, Hotel)",
    "service_type": "absorbed by the EType: the value selects the leaf EType (Restaurant, FuelStation)",
    "type_concept_id": "Phase 3 helper column; the concept is now carried by the EType (class annotation conceptId/ukcGID)",
    "activity_concept_id": "Phase 3 helper column; the concept is now the value of has_type",
}
# controlled-vocabulary columns whose values are replaced by a language-resource concept reference
VALUE_COLS = {("tourist_attraction", "attraction_type"): "attraction_type",
              ("activity", "activity_category"): "activity_category",
              ("activity_offer", "season"): "season",
              ("activity_offer", "currency"): "currency"}

# ------------------------------------------------------------------ CQ requirements (Table 4 + SPARQL of Phase 2)
CQ_ETYPES = {"AdministrativeUnit", "TouristAttraction", "GeographicFeature", "Accommodation", "ServicePoint",
             "Activity", "ActivityOffer", "TourRoute", "RouteStop"}
CQ_PROPS = {
    "CQ1": ["name", "type", "isLocatedIn", "isPartOf"],
    "CQ2": ["name", "latitude", "longitude", "listedNear", "isSituatedAt", "capacity", "openSeason"],
    "CQ3": ["name", "startsAt", "durationInDays", "consistsOf", "stopOrder", "day", "visits"],
    "CQ4": ["name", "latitude", "longitude", "openingHours", "listedNear", "isLocatedIn"],
    "CQ5": ["name", "isLocatedIn", "provides", "ofActivity", "capacity"],
    "CQ6": ["isLocatedIn", "isPartOf"],
    "CQ7": ["name", "takesPlaceAt", "offeredBy", "ofActivity", "season", "price", "currency"],
    "CQ8": ["isLocatedIn", "isPartOf"],
    # added after the Phase 1 feedback (time, price, service points)
    "CQ9": ["name", "openSeason", "capacity", "listedNear", "isSituatedAt"],
    "CQ10": ["name", "openSeason", "provides", "season", "ofActivity"],
    "CQ11": ["name", "takesPlaceAt", "ofActivity", "price", "currency"],
    "CQ12": ["name", "season", "price", "currency", "durationInHours", "offeredBy", "ofActivity"],
    "CQ13": ["name", "openingHours", "isLocatedIn"],
    "CQ14": ["name", "isLocatedIn"],
}
# reference-ontology elements selected as reusable in Phase 1 (Table 1 of the report)
RO_ETYPES = [SDO + "TouristAttraction", SDO + "TouristDestination", SDO + "LodgingBusiness", SDO + "Campground",
             SDO + "Restaurant", SDO + "GasStation", SDO + "TouristTrip", SDO + "ItemList",
             GN + "H.LK", GN + "T.MT", GN + "H.STM", GN + "Feature"]
RO_PROPS = [GN + "parentADM1", GN + "parentADM2", GEO + "lat", GEO + "long",
            SDO + "containedInPlace", SDO + "name", SDO + "telephone", SDO + "openingHours", SDO + "price"]
