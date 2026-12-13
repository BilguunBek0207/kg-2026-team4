"""Alignment of the standard dataset (data layer) to the language resource (concept layer).

COLUMNS: dataset column -> concept key (from concepts_spec) or None (= no concept -> filtered out).
VALUES : controlled-vocabulary columns -> {normalised value -> concept key}.
"""

def norm(v):
    return "".join(ch for ch in str(v).lower() if ch.isalnum())

# ---- column -> concept (None = drop, with reason) -------------------------------------------
ID = "identifier"
COLUMNS = {
    "administrative_unit": {
        "unit_id": ID, "name": "name", "name_mn": "name", "level": "level", "code": "code",
        "area_km2": "area", "part_of_unit_id": "isPartOf", "latitude": "latitude",
        "longitude": "longitude", "source": "source", "source_id": ID,
    },
    "tourist_attraction": {
        "attraction_id": ID, "name": "name", "name_mn": "name", "attraction_type": "type",
        "description": "description", "latitude": "latitude", "longitude": "longitude",
        "entrance_fee": "entranceFee", "located_in_unit_id": "isLocatedIn",
        "situated_at_feature_id": "isSituatedAt", "elevation_m": "elevation",
        "coordinate_quality": "coordinateQuality", "source": "source", "source_id": ID,
        "wikidata_qid": ID,
    },
    "geographic_feature": {
        "feature_id": ID, "name": "name", "name_mn": "name", "feature_type": "type",
        "latitude": "latitude", "longitude": "longitude", "elevation_m": "elevation",
        "located_in_unit_id": "isLocatedIn", "wikidata_qid": ID, "source": "source", "source_id": ID,
        "note": None,
    },
    "accommodation": {
        "accommodation_id": ID, "name": "name", "name_mn": "name", "accommodation_type": "type",
        "capacity": "capacity", "latitude": "latitude", "longitude": "longitude", "phone": "phone",
        "open_season": "openSeason", "located_in_unit_id": "isLocatedIn",
        "listed_near_attraction_id": "listedNear", "verified": "verified", "source": "source",
        "source_id": ID, "wikidata_qid": ID,
        "accommodation_subtype": None, "phone_unverified": None, "location_source": None,
    },
    "service_point": {
        "service_id": ID, "name": "name", "name_mn": "name", "service_type": "type",
        "opening_hours": "openingHours", "latitude": "latitude", "longitude": "longitude",
        "phone": "phone", "located_in_unit_id": "isLocatedIn", "source": "source", "source_id": ID,
        "wikidata_qid": ID,
    },
    "activity": {"activity_id": ID, "name": "name", "name_mn": "name", "activity_category": "category"},
    "activity_offer": {
        "accommodation_id": "provides", "activity_id": "isOfferedAs", "season": "season",
        "price": "price", "currency": "currency", "duration_hours": "duration",
        "feature_id": "takesPlaceAt", "price_note": "note", "source": "source",
        "collection_date": "date",
    },
    "tour_route": {
        "route_id": ID, "name": "name", "duration_days": "duration", "start_unit_id": "startsAt",
        "operator": "operator", "source": "source", "collection_date": "date",
    },
    "route_stop": {
        "route_id": "consistsOf", "stop_order": "stopOrder", "day_number": "day",
        "attraction_id": "visits", "source": "source",
    },
}

DROP_REASON = {
    "note": "free-text data-quality remark; not a property of the purpose ER model",
    "accommodation_subtype": "uncontrolled original label; replaced by accommodation_type (concept 'type')",
    "phone_unverified": "phone number without a verifiable source; no concept for unverified contact data",
    "location_source": "processing provenance used during integration; superseded by source",
}

# ---- controlled values -> concept ----------------------------------------------------------
def _m(d):
    return {norm(k): v for k, v in d.items()}

FEATURE = {
    "Lake": "Lake", "River": "River", "Mountain Range": "MountainRange", "Range": "MountainRange",
    "Desert": "Desert", "Gobi": "Desert", "Plateau": "Plateau", "Mountain": "Mountain", "Peak": "Mountain",
    "Mountain Pass": "MountainPass", "Pass": "MountainPass", "Volcano": "Volcano", "Cave": "Cave",
    "Spring": "Spring", "Hot Spring": "HotSpring", "Waterfall": "Waterfall", "Glacier": "Glacier",
    "Sand Dunes": "SandDunes", "Sand Dune": "SandDunes", "Dune": "SandDunes", "Valley": "Valley",
    "Wetland": "Wetland", "Canyon": "Canyon",
}
VALUES = {
    "level": _m({"aimag": "Aimag", "capital": "CapitalCity", "soum": "Soum", "district": "District"}),
    "feature_type": _m(FEATURE),
    "attraction_type": _m({**FEATURE,
        "National Park": "NationalPark", "Monastery": "Monastery", "Temple": "ReligiousSite",
        "Religious Site": "ReligiousSite", "Place of Worship": "ReligiousSite",
        "Natural Landmark": "NaturalLandmark", "Archaeological Site": "ArchaeologicalSite",
        "Museum": "Museum", "Protected Area": "ProtectedArea", "Nature Reserve": "ProtectedArea",
        "Historic Site": "HistoricSite", "Monument": "HistoricSite", "Memorial": "HistoricSite",
        "Viewpoint": "Viewpoint", "Park": "Park"}),
    "accommodation_type": _m({"Tourist Camp": "TouristCamp", "Ger Camp": "TouristCamp",
        "Camp Site": "TouristCamp", "Resort": "Resort", "Lodge": "Lodge", "Chalet": "Lodge",
        "Homestay": "Homestay", "Hotel": "Hotel", "Motel": "Hotel", "Guesthouse": "Guesthouse",
        "Guest House": "Guesthouse", "Hostel": "Hostel"}),
    "service_type": _m({"Restaurant": "Restaurant", "Cafe": "Restaurant", "Fast Food": "Restaurant",
        "Food Court": "Restaurant", "Fuel Station": "FuelStation", "Fuel": "FuelStation",
        "Gas Station": "FuelStation", "Medical Point": "MedicalPoint", "Hospital": "MedicalPoint",
        "Clinic": "MedicalPoint", "Pharmacy": "MedicalPoint", "Doctors": "MedicalPoint",
        "Shop": "Shop", "Supermarket": "Shop", "Convenience": "Shop", "Convenience Store": "Shop",
        "Transport Hub": "TransportHub", "Airport": "Airport", "Aerodrome": "Airport",
        "Bus Station": "BusStation", "Railway Station": "TransportHub", "Train Station": "TransportHub"}),
    "activity_category": _m({"Outdoor": "Outdoor", "Water": "Water", "Nature": "Nature",
        "Wellness": "Wellness", "Culture": "Culture", "Leisure": "Leisure"}),
    "season": _m({"summer": "Summer", "winter": "Winter", "spring": "SpringSeason", "autumn": "Autumn"}),
    "currency": _m({"USD": "Dollar", "MNT": "Tugrik"}),
}
# activity names (Activity.name) -> concept
ACTIVITY = _m({"Hiking": "Hiking", "Horse Riding": "HorseRiding", "Camel Riding": "CamelRiding",
    "Fishing": "Fishing", "Boating / Kayaking": "Boating", "Swimming": "Swimming", "Rafting": "Rafting",
    "Mountaineering": "Mountaineering", "Wildlife Watching": "WildlifeWatching",
    "Bird Watching": "BirdWatching", "Hot Spring Bathing": "HotSpringBathing",
    "Sandboarding": "Sandboarding", "Cultural / Religious Visit": "CulturalVisit",
    "Museum Visit": "MuseumVisit", "Photography / Sightseeing": "Sightseeing", "Camping": "Camping",
    "Caving": "Caving", "Fossil / Archaeology Tour": "ArchaeologyTour"})

TYPE_COL = {"administrative_unit": "level", "geographic_feature": "feature_type",
            "tourist_attraction": "attraction_type", "accommodation": "accommodation_type",
            "service_point": "service_type"}
ETYPE = {"administrative_unit": "AdministrativeUnit", "tourist_attraction": "TouristAttraction",
         "geographic_feature": "GeographicFeature", "accommodation": "Accommodation",
         "service_point": "ServicePoint", "activity": "Activity", "activity_offer": "ActivityOffer",
         "tour_route": "TourRoute", "route_stop": "RouteStop"}
# foreign keys checked after filtering: (table, column) -> (target table, target key)
FK = {
    ("administrative_unit", "part_of_unit_id"): ("administrative_unit", "unit_id"),
    ("tourist_attraction", "located_in_unit_id"): ("administrative_unit", "unit_id"),
    ("tourist_attraction", "situated_at_feature_id"): ("geographic_feature", "feature_id"),
    ("geographic_feature", "located_in_unit_id"): ("administrative_unit", "unit_id"),
    ("accommodation", "located_in_unit_id"): ("administrative_unit", "unit_id"),
    ("accommodation", "listed_near_attraction_id"): ("tourist_attraction", "attraction_id"),
    ("service_point", "located_in_unit_id"): ("administrative_unit", "unit_id"),
    ("activity_offer", "accommodation_id"): ("accommodation", "accommodation_id"),
    ("activity_offer", "activity_id"): ("activity", "activity_id"),
    ("activity_offer", "feature_id"): ("geographic_feature", "feature_id"),
    ("tour_route", "start_unit_id"): ("administrative_unit", "unit_id"),
    ("route_stop", "route_id"): ("tour_route", "route_id"),
    ("route_stop", "attraction_id"): ("tourist_attraction", "attraction_id"),
}
# FK columns whose loss makes the row meaningless (weak entities) -> drop row; others -> set empty
FK_REQUIRED = {("activity_offer", "accommodation_id"), ("activity_offer", "activity_id"),
               ("route_stop", "route_id"), ("route_stop", "attraction_id")}
