"""Step 6 - Export the Standard Dataset: one CSV per EType of the Phase-1 ER model.

ETypes (Purpose Formalization, Section 5): AdministrativeUnit, TouristAttraction, GeographicFeature,
Accommodation, ServicePoint, Activity, ActivityOffer, TourRoute, RouteStop.
Property names follow the ER model; extra columns (Mongolian name, provenance, quality flags) follow them.
Derived values (distances, counts) are NOT stored, as decided in the ER model.
"""
import numpy as np
import pandas as pd

from common import DOCS, ETYPE_DIR, RAW, STD, plain

ETYPE_DIR.mkdir(parents=True, exist_ok=True)


def rd(name):
    f = STD / f"{name}.csv"
    return pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else pd.DataFrame()


def loc_unit(df):
    soum = df.get("soum_id", pd.Series([""] * len(df)))
    prov = df.get("province_id", pd.Series([""] * len(df)))
    return [s if s else p for s, p in zip(soum, prov)]


def main():
    prov, soum = rd("provinces"), rd("soums")
    au = pd.concat([
        pd.DataFrame({"unit_id": prov["province_id"], "name": prov["name_en"].map(plain),
                      "level": np.where(prov["province_id"] == "MN-1", "capital", "aimag"),
                      "code": prov["province_id"], "area_km2": prov["area_km2"], "part_of_unit_id": "",
                      "name_mn": prov["name_mn"], "latitude": prov["lat"], "longitude": prov["lon"],
                      "source": prov["source"], "source_id": prov["source_id"]}),
        pd.DataFrame({"unit_id": soum["soum_id"], "name": soum["name_en"],
                      "level": np.where(soum["province_id"] == "MN-1", "district", "soum"),
                      "code": "", "area_km2": soum["area_km2"], "part_of_unit_id": soum["province_id"],
                      "name_mn": "", "latitude": soum["lat"], "longitude": soum["lon"],
                      "source": soum["source"], "source_id": soum["source_id"]}),
    ], ignore_index=True)

    gf = rd("geographic_features")
    feat = pd.DataFrame({"feature_id": gf["feature_id"], "name": gf["name_en"].map(plain), "feature_type": gf["feature_type"],
                         "latitude": gf["lat"], "longitude": gf["lon"], "elevation_m": gf["elevation_m"],
                         "located_in_unit_id": loc_unit(gf), "name_mn": gf["name_mn"],
                         "wikidata_qid": gf["wikidata_qid"], "note": gf.get("note", ""),
                         "source": gf["source"], "source_id": gf["source_id"]})

    ds = rd("destinations")
    near = rd("near_to")
    idmap = {d: f"ATR-{i:04d}" for i, d in enumerate(ds["destination_id"], 1)}
    sit = {}
    if not near.empty:
        n = near[(near["to_type"] == "GeographicFeature") & (pd.to_numeric(near["distance_km"]) <= 15)]
        sit = n.sort_values("distance_km").groupby("from_id")["to_id"].first().to_dict()
    attr = pd.DataFrame({"attraction_id": ds["destination_id"].map(idmap), "name": ds["name_en"].map(plain),
                         "attraction_type": ds["destination_type"], "description": ds["description"],
                         "latitude": ds["lat"], "longitude": ds["lon"], "entrance_fee": "",
                         "located_in_unit_id": loc_unit(ds),
                         "situated_at_feature_id": ds["destination_id"].map(sit).fillna(""),
                         "name_mn": ds["name_mn"], "elevation_m": ds["elevation_m"],
                         "coordinate_quality": np.where(ds["source"] == "Team (manual)", "approximate", "source"),
                         "source": ds["source"], "source_id": ds["source_id"]})

    ac = rd("accommodations")
    season = [f"{int(a):02d}-{int(b):02d}" if a and b else "" for a, b in zip(ac["open_month"], ac["close_month"])]
    acc = pd.DataFrame({"accommodation_id": ac["accommodation_id"], "name": ac["name"],
                        "accommodation_type": ac["accommodation_type"], "capacity": ac["capacity"],
                        "latitude": ac["lat"], "longitude": ac["lon"], "phone": ac["phone"],
                        "open_season": season, "located_in_unit_id": loc_unit(ac),
                        "accommodation_subtype": ac["accommodation_subtype"],
                        "listed_near_attraction_id": ac["near_destination_id"].map(idmap).fillna(""),
                        "phone_unverified": ac["phone_unverified"], "verified": ac["verified"],
                        "source": ac["source"], "source_id": ac["source_id"]})

    team = RAW / "team"
    locf = team / "accommodation_locations.csv"
    if locf.exists():  # soum stated by a public listing (address) -> more precise is located in
        loc = pd.read_csv(locf, dtype=str)
        m = dict(zip(loc["accommodation_name"], loc["soum_id"]))
        acc["located_in_unit_id"] = [m.get(n, u) for n, u in zip(acc["name"], acc["located_in_unit_id"])]
        acc["location_source"] = acc["name"].map(dict(zip(loc["accommodation_name"], loc["source"]))).fillna("")

    sv = rd("services")
    sv = sv[sv["service_type"].isin(["Restaurant", "Cafe", "Fast Food", "Bar", "Fuel Station"])] if not sv.empty else sv
    svc = pd.DataFrame({"service_id": sv.get("service_id", []), "name": sv.get("name", []),
                        "service_type": sv.get("service_type", []), "opening_hours": sv.get("opening_hours", []),
                        "latitude": sv.get("lat", []), "longitude": sv.get("lon", []), "phone": sv.get("phone", []),
                        "located_in_unit_id": loc_unit(sv) if not sv.empty else [],
                        "source": sv.get("source", []), "source_id": sv.get("source_id", [])})

    a = rd("activities")
    act = pd.DataFrame({"activity_id": a["activity_id"], "name": a["name_en"], "activity_category": a["category"]})

    acc_id = dict(zip(acc["name"], acc["accommodation_id"]))
    attr_id = dict(zip(attr["name"], attr["attraction_id"]))
    feat_id = dict(zip(feat["name"], feat["feature_id"]))
    of = pd.read_csv(team / "activity_offers.csv", dtype=str, keep_default_na=False)
    offer = pd.DataFrame({"accommodation_id": of["accommodation_name"].map(acc_id),
                          "activity_id": of["activity_id"], "season": of["season"], "price": of["price"],
                          "currency": of["currency"], "duration_hours": of["duration_hours"],
                          "feature_id": of["place_feature"].map(lambda x: feat_id.get(plain(x), "")),
                          "price_note": of["price_note"], "source": of["source"],
                          "collection_date": of["collection_date"]})
    tr = pd.read_csv(team / "tour_routes.csv", dtype=str, keep_default_na=False)
    route = tr[["route_id", "name", "duration_days", "start_unit_id", "operator", "source", "collection_date"]]
    rs = pd.read_csv(team / "route_stops.csv", dtype=str, keep_default_na=False)
    stop = pd.DataFrame({"route_id": rs["route_id"], "stop_order": rs["stop_order"], "day_number": rs["day_number"],
                         "attraction_id": rs["attraction_name"].map(attr_id), "source": rs["source"]})
    missing = stop[stop["attraction_id"].isna()]
    assert missing.empty, f"unresolved route stops: {missing}"
    assert offer["accommodation_id"].notna().all() and (offer["feature_id"] != "").all(), "unresolved offers"

    files = {"administrative_unit": au, "tourist_attraction": attr, "geographic_feature": feat,
             "accommodation": acc, "service_point": svc, "activity": act, "activity_offer": offer,
             "tour_route": route, "route_stop": stop}
    etype = {"administrative_unit": "AdministrativeUnit", "tourist_attraction": "TouristAttraction",
             "geographic_feature": "GeographicFeature", "accommodation": "Accommodation",
             "service_point": "ServicePoint", "activity": "Activity", "activity_offer": "ActivityOffer",
             "tour_route": "TourRoute", "route_stop": "RouteStop"}
    summary = []
    for n, df in files.items():
        df.to_csv(ETYPE_DIR / f"{n}.csv", index=False, encoding="utf-8")
        summary.append({"file": f"data/standard/{n}.csv", "etype": etype[n], "rows": len(df),
                        "columns": "; ".join(df.columns)})
        print(f"   {n}.csv: {len(df)} rows")
    pd.DataFrame(summary).to_csv(DOCS / "dataset_summary.csv", index=False)

    # data dictionary
    desc = {
        "unit_id": "Identifier: ISO 3166-2 code for aimags/capital, SUM-nnn for soums/districts",
        "level": "aimag | capital | soum | district", "code": "ISO 3166-2:MN code", "area_km2": "Approximate area (km2)",
        "part_of_unit_id": "is part of -> AdministrativeUnit", "name": "Name (English / Latin script)",
        "name_mn": "Name in Mongolian Cyrillic", "latitude": "WGS84 latitude (decimal degrees)",
        "longitude": "WGS84 longitude (decimal degrees)", "source": "Source dataset",
        "source_id": "Identifier in the source (geoBoundaries shapeID, Natural Earth id, team row ...)",
        "feature_id": "Identifier of the geographic feature", "feature_type": "Lake | River | Mountain Range | Desert | Plateau | ...",
        "elevation_m": "Elevation in metres", "located_in_unit_id": "is located in -> AdministrativeUnit (soum if known, else aimag)",
        "wikidata_qid": "Wikidata item", "note": "Data-quality note",
        "attraction_id": "Identifier of the tourist attraction", "attraction_type": "National Park | Lake | Monastery | ...",
        "description": "Short description (original label from the team sheet)", "entrance_fee": "Entrance fee (MNT) - not yet collected",
        "situated_at_feature_id": "is situated at -> GeographicFeature",
        "coordinate_quality": "approximate = coordinates added manually during cleaning",
        "accommodation_id": "Identifier of the accommodation", "accommodation_type": "Tourist Camp | Resort | Lodge | Homestay | Hotel ...",
        "capacity": "Number of guests", "phone": "Phone from a verifiable source", "open_season": "Open months, MM-MM (01-12 = all year)",
        "accommodation_subtype": "Original type label", "listed_near_attraction_id": "Attraction under which the team listed the camp (provenance)",
        "phone_unverified": "Phone from team sheet without recorded source", "verified": "False = not yet checked against a public source",
        "service_id": "Identifier of the service point", "service_type": "Restaurant | Cafe | Fuel Station | ...",
        "opening_hours": "Opening hours (OSM syntax)", "activity_id": "Identifier of the activity",
        "activity_category": "Outdoor | Water | Nature | Culture | Wellness | Leisure", "season": "summer | winter",
        "price": "Price", "currency": "ISO 4217 currency", "duration_hours": "Duration (hours)",
        "collection_date": "Date the record was collected", "route_id": "Identifier of the tour route",
        "duration_days": "Number of days", "start_unit_id": "starts at -> AdministrativeUnit",
        "feature_id": "takes place at -> GeographicFeature (for ActivityOffer) / identifier (GeographicFeature)",
        "price_note": "Price as published (range, unit)", "location_source": "Public listing stating the soum", "operator": "Tour operator",
        "stop_order": "Order of the stop in the route", "day_number": "Day of the route",
    }
    dd = []
    for n, df in files.items():
        for c in df.columns:
            ex = next((str(x) for x in df[c] if str(x) not in ("", "nan")), "") if len(df) else ""
            dd.append({"file": f"{n}.csv", "etype": etype[n], "property": c, "description": desc.get(c, ""),
                       "example": ex[:50]})
    pd.DataFrame(dd).to_csv(DOCS / "data_dictionary.csv", index=False)

    cq = [
        ("CQ1", "Attractions in Khuvsgul aimag and their soums", "tourist_attraction, administrative_unit",
         "Answered", "Khuvsgul Lake in Khankh soum; more attractions after OSM/Wikidata load"),
        ("CQ2", "Ger camps/resorts near Khuvsgul Lake", "accommodation, tourist_attraction, geographic_feature",
         "Answered", "5 camps via listedNearAttraction + isSituatedAt; 20 km filter needs camp coordinates (OSM)"),
        ("CQ3", "Tour routes from Ulaanbaatar, days and ordered stops", "tour_route, route_stop, tourist_attraction",
         "Answered", "2 published routes (20 and 10 days), 21 ordered stops"),
        ("CQ4", "Restaurants, accommodation, fuel stations near Terkhiin Tsagaan Lake", "service_point, accommodation",
         "Partial", "5 camps; service points require OSM"),
        ("CQ5", "Other accommodations in my soum offering horse riding, capacity", "accommodation, activity_offer, activity",
         "Answered", "Nature's Door (90) and Blue Pearl (60) in Alag-Erdene"),
        ("CQ6", "Number of lakes, mountains and rivers per aimag", "geographic_feature, administrative_unit",
         "Partial", "Major features only (Natural Earth); GeoNames will add minor features"),
        ("CQ7", "Activities at Khuvsgul Lake in summer, provider, price", "activity, activity_offer, accommodation",
         "Answered", "9 offers by 3 camps; prices published for Blue Pearl"),
        ("CQ8", "Aimag with most accommodations and service points per attraction", "administrative_unit, accommodation, service_point, tourist_attraction",
         "Partial", "Accommodation/attraction ratio available; service points require OSM"),
    ]
    pd.DataFrame(cq, columns=["cq_id", "question", "etype_files", "coverage", "comment"]).to_csv(
        DOCS / "cq_coverage.csv", index=False)

    lines = ["# Data quality report - standard dataset\n"]
    for n, df in files.items():
        lines.append(f"\n## {n}.csv ({etype[n]}) - {len(df)} rows\n")
        if not len(df):
            lines.append("Empty: schema prepared, data to be collected.")
            continue
        lines.append("| property | filled % |\n|---|---|")
        for c in df.columns:
            lines.append(f"| {c} | {df[c].replace('', np.nan).notna().mean() * 100:.0f} |")
    (DOCS / "quality_report.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
