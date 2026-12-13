"""Step 5 - Clean, integrate and standardise all raw sources into the Standard Dataset.

Output (data/standard/):
  provinces.csv, soums.csv, settlements.csv, geographic_features.csv, destinations.csv,
  accommodations.csv, services.csv, roads.csv, road_routes.csv, activities.csv,
  entity_activity.csv, near_to.csv
and metadata (docs/): data_dictionary.csv, dataset_summary.csv, cq_coverage.csv,
  corrections_log.csv, quality_report.md

Every missing raw source is skipped with a warning, so the script always runs.
"""
import json
import re

import numpy as np
import pandas as pd
from shapely.geometry import Point, shape
from shapely.strtree import STRtree

from common import DOCS, RAW, STD, UB_LAT, UB_LON, gb_romanize, plain, translit

STD.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------------------------------------------
# 0. Controlled vocabularies
# --------------------------------------------------------------------------------------
PROVINCES = [  # ISO 3166-2, English (standard), Mongolian
    ("MN-1", "Ulaanbaatar", "Улаанбаатар"), ("MN-073", "Arkhangai", "Архангай"),
    ("MN-071", "Bayan-Ölgii", "Баян-Өлгий"), ("MN-069", "Bayankhongor", "Баянхонгор"),
    ("MN-067", "Bulgan", "Булган"), ("MN-065", "Govi-Altai", "Говь-Алтай"),
    ("MN-064", "Govisümber", "Говьсүмбэр"), ("MN-063", "Dornogovi", "Дорноговь"),
    ("MN-061", "Dornod", "Дорнод"), ("MN-059", "Dundgovi", "Дундговь"),
    ("MN-057", "Zavkhan", "Завхан"), ("MN-055", "Övörkhangai", "Өвөрхангай"),
    ("MN-053", "Ömnögovi", "Өмнөговь"), ("MN-051", "Sükhbaatar", "Сүхбаатар"),
    ("MN-049", "Selenge", "Сэлэнгэ"), ("MN-047", "Töv", "Төв"),
    ("MN-046", "Uvs", "Увс"), ("MN-043", "Khovd", "Ховд"),
    ("MN-041", "Khövsgöl", "Хөвсгөл"), ("MN-039", "Khentii", "Хэнтий"),
    ("MN-037", "Darkhan-Uul", "Дархан-Уул"), ("MN-035", "Orkhon", "Орхон"),
]
PROVINCE_ALIASES = {  # spellings found in team data / other sources -> ISO
    "khuvsgul": "MN-041", "hovsgel": "MN-041", "khovsgol": "MN-041", "tuv": "MN-047", "tov": "MN-047",
    "umnugovi": "MN-053", "omnogovi": "MN-053", "uvurkhangai": "MN-055", "ovorkhangai": "MN-055",
    "arkhangai": "MN-073", "bayan-ulgii": "MN-071", "bayan-olgii": "MN-071", "dundgovi": "MN-059",
}

ACC_TYPES = {  # OSM tag / team label -> standard accommodation_type
    "hotel": "Hotel", "motel": "Motel", "guest_house": "Guest House", "hostel": "Hostel",
    "camp_site": "Tourist Camp", "chalet": "Chalet", "alpine_hut": "Mountain Hut",
    "wilderness_hut": "Mountain Hut", "apartment": "Apartment", "resort": "Resort",
    "ger camp": "Tourist Camp", "tented ger camp": "Tourist Camp", "tourist resort": "Resort",
    "resort": "Resort", "resort camp": "Resort", "resort & ger camp": "Resort", "luxury resort": "Resort",
    "eco resort": "Resort", "hot spring resort": "Resort", "eco lodge": "Lodge",
    "luxury eco lodge": "Lodge", "homestay / ger camp": "Homestay",
}

GEONAMES_FEATURES = {  # GeoNames feature_code -> standard feature_type
    "LK": "Lake", "LKS": "Lake", "LKI": "Lake", "LKO": "Lake", "LKN": "Salt Lake", "LKNI": "Salt Lake",
    "LKSN": "Salt Lake", "LKSI": "Lake", "LKC": "Lake", "RSV": "Reservoir",
    "MT": "Mountain", "MTS": "Mountain", "PK": "Peak", "PKS": "Peak", "HLL": "Hill", "HLLS": "Hill",
    "VLC": "Volcano", "RDGE": "Ridge", "PASS": "Pass", "STM": "River", "STMS": "River",
    "STMI": "River", "STMX": "River", "SPNG": "Spring", "SPNS": "Spring", "SPNT": "Hot Spring",
    "DUNE": "Sand Dune", "ERG": "Sand Dune", "VAL": "Valley", "VALS": "Valley", "GRGE": "Canyon",
    "CNYN": "Canyon", "CAVE": "Cave", "CAVES": "Cave", "FLLS": "Waterfall", "GLCR": "Glacier",
    "DSRT": "Desert", "ISL": "Island",
}
GEONAMES_DEST = {"MSTY": "Monastery", "TMPL": "Monastery", "MUS": "Museum", "RUIN": "Archaeological Site",
                 "ANS": "Archaeological Site", "MNMT": "Monument", "HSTS": "Historical Site",
                 "PRK": "Protected Area", "RESN": "Protected Area", "RESW": "Protected Area"}
GEONAMES_ACC = {"RSRT": "Resort", "HTL": "Hotel", "CMP": "Tourist Camp"}
OSM_NATURAL = {"peak": "Peak", "volcano": "Volcano", "spring": "Spring", "hot_spring": "Hot Spring",
               "cave_entrance": "Cave", "glacier": "Glacier", "dune": "Sand Dune", "valley": "Valley",
               "gorge": "Canyon", "cliff": "Cliff", "rock": "Rock Formation", "saddle": "Pass"}
NATURAL_WD = {"Lake", "Mountain", "River", "Waterfall", "Hot Spring", "Volcano", "Cave", "Sand Dune",
              "Canyon", "Valley"}

ACTIVITIES = {  # activity_id -> (name, category)
    "ACT-01": ("Hiking", "Outdoor"), "ACT-02": ("Horse Riding", "Outdoor"),
    "ACT-03": ("Camel Riding", "Outdoor"), "ACT-04": ("Fishing", "Outdoor"),
    "ACT-05": ("Boating / Kayaking", "Water"), "ACT-06": ("Swimming", "Water"),
    "ACT-07": ("Rafting", "Water"), "ACT-08": ("Mountaineering", "Outdoor"),
    "ACT-09": ("Wildlife Watching", "Nature"), "ACT-10": ("Bird Watching", "Nature"),
    "ACT-11": ("Hot Spring Bathing", "Wellness"), "ACT-12": ("Sandboarding", "Outdoor"),
    "ACT-13": ("Cultural / Religious Visit", "Culture"), "ACT-14": ("Museum Visit", "Culture"),
    "ACT-15": ("Photography / Sightseeing", "Leisure"), "ACT-16": ("Camping", "Outdoor"),
    "ACT-17": ("Caving", "Outdoor"), "ACT-18": ("Fossil / Archaeology Tour", "Culture"),
}
TYPE_ACTIVITIES = {  # rule base: entity type -> activities (documented as derived, not observed)
    "Lake": ["ACT-04", "ACT-05", "ACT-06", "ACT-10", "ACT-15", "ACT-16"],
    "Salt Lake": ["ACT-10", "ACT-15"], "Reservoir": ["ACT-04", "ACT-05"],
    "Mountain": ["ACT-01", "ACT-02", "ACT-15", "ACT-16"], "Peak": ["ACT-01", "ACT-08", "ACT-15"],
    "Mountain Massif": ["ACT-01", "ACT-08", "ACT-02", "ACT-16"],
    "River": ["ACT-04", "ACT-07", "ACT-16"], "Hot Spring": ["ACT-11"], "Spring": ["ACT-15"],
    "Sand Dune": ["ACT-03", "ACT-12", "ACT-15", "ACT-16"], "Valley": ["ACT-01", "ACT-02", "ACT-16"],
    "Canyon": ["ACT-01", "ACT-15"], "Waterfall": ["ACT-01", "ACT-15"], "Cave": ["ACT-17"],
    "Volcano": ["ACT-01", "ACT-15"], "Glacier": ["ACT-08", "ACT-15"],
    "Monastery": ["ACT-13", "ACT-15"], "Museum": ["ACT-14"], "Monument": ["ACT-13", "ACT-15"],
    "Archaeological Site": ["ACT-18", "ACT-13"], "Historical Site": ["ACT-13", "ACT-15"],
    "Protected Area": ["ACT-09", "ACT-01", "ACT-16"], "National Park": ["ACT-09", "ACT-01", "ACT-16", "ACT-02"],
    "Viewpoint": ["ACT-15"], "Mountain Range": ["ACT-01", "ACT-02", "ACT-16", "ACT-09"],
    "Desert": ["ACT-03", "ACT-15", "ACT-16", "ACT-18"], "Plateau": ["ACT-02", "ACT-15"], "Tourist Attraction": ["ACT-15"], "Natural Landmark": ["ACT-01", "ACT-15"],
}

corrections = []


def warn(msg):
    print(f"   [warn] {msg}")


def clean_str(s):
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return ""
    return re.sub(r"\s+", " ", str(s)).strip()


def best_names(tags):
    name = clean_str(tags.get("name"))
    mn = clean_str(tags.get("name:mn")) or (name if re.search("[А-Яа-яӨөҮү]", name) else "")
    en = clean_str(tags.get("name:en")) or clean_str(tags.get("int_name"))
    if not en and name:
        en = translit(name) if re.search("[А-Яа-яӨөҮү]", name) else name
    return name or en, en, mn


# --------------------------------------------------------------------------------------
# 1. Administrative units + spatial index
# --------------------------------------------------------------------------------------
def build_admin():
    b = RAW / "boundaries"
    a1 = json.loads((b / "geoBoundaries-MNG-ADM1_simplified.geojson").read_text())
    a2 = json.loads((b / "geoBoundaries-MNG-ADM2_simplified.geojson").read_text())
    pmeta = {iso: (en, mn) for iso, en, mn in PROVINCES}

    prov_geoms, prov_ids, prov_rows = [], [], []
    for f in a1["features"]:
        iso = f["properties"]["shapeISO"]
        g = shape(f["geometry"])
        en, mn = pmeta.get(iso, (f["properties"]["shapeName"], ""))
        c = g.representative_point()
        prov_geoms.append(g)
        prov_ids.append(iso)
        prov_rows.append({"province_id": iso, "name_en": plain(en), "name_mn": mn,
                          "source_name": f["properties"]["shapeName"],
                          "type": "Capital City" if iso == "MN-1" else "Aimag",
                          "lat": round(c.y, 5), "lon": round(c.x, 5),
                          "area_km2": round(g.area * 111.32 ** 2 * np.cos(np.radians(c.y)), 0),
                          "source": "geoBoundaries", "source_id": f["properties"]["shapeID"]})
    prov_tree = STRtree(prov_geoms)

    def province_of(pt):
        for i in prov_tree.query(pt, predicate="intersects"):
            return prov_ids[i]
        # outside every polygon (simplified borders): nearest province
        return prov_ids[prov_tree.nearest(pt)]

    soum_geoms, soum_ids, soum_rows = [], [], []
    feats = sorted(a2["features"], key=lambda f: (f["properties"]["shapeName"], f["properties"]["shapeID"]))
    for i, f in enumerate(feats, 1):
        g = shape(f["geometry"])
        c = g.representative_point()
        sid = f"SUM-{i:03d}"
        soum_geoms.append(g)
        soum_ids.append(sid)
        nm = f["properties"]["shapeName"]
        soum_rows.append({"soum_id": sid, "name_en": gb_romanize(nm), "source_name": nm, "province_id": province_of(c),
                          "lat": round(c.y, 5), "lon": round(c.x, 5),
                          "area_km2": round(g.area * 111.32 ** 2 * np.cos(np.radians(c.y)), 0),
                          "source": "geoBoundaries", "source_id": f["properties"]["shapeID"]})
    soum_tree = STRtree(soum_geoms)
    soum_prov = {r["soum_id"]: r["province_id"] for r in soum_rows}

    def locate(lat, lon):
        if pd.isna(lat) or pd.isna(lon):
            return "", ""
        pt = Point(lon, lat)
        hits = soum_tree.query(pt, predicate="intersects")
        if len(hits):
            s = soum_ids[hits[0]]
            return soum_prov[s], s
        return province_of(pt), ""

    provinces = pd.DataFrame(prov_rows).sort_values("province_id")
    soums = pd.DataFrame(soum_rows)
    provinces["soum_count"] = provinces["province_id"].map(soums["province_id"].value_counts()).fillna(0).astype(int)
    return provinces, soums, locate


def add_location(df, locate):
    if df is None or df.empty:
        return df
    loc = [locate(a, b) for a, b in zip(df["lat"], df["lon"])]
    df["province_id"] = [p for p, _ in loc]
    df["soum_id"] = [s for _, s in loc]
    df["distance_from_ub_km"] = haversine_vec(df["lat"].astype(float), df["lon"].astype(float), UB_LAT, UB_LON).round(1)
    return df


def haversine_vec(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(a))


# --------------------------------------------------------------------------------------
# 2. Source readers
# --------------------------------------------------------------------------------------
def osm_elements(name):
    f = RAW / "osm" / f"osm_{name}.json"
    if not f.exists():
        warn(f"OSM {name} not downloaded - skipped")
        return []
    out = []
    for e in json.loads(f.read_text(encoding="utf-8")).get("elements", []):
        lat = e.get("lat", e.get("center", {}).get("lat"))
        lon = e.get("lon", e.get("center", {}).get("lon"))
        out.append({"osm_id": f"{e['type']}/{e['id']}", "lat": lat, "lon": lon, "tags": e.get("tags", {})})
    return out


def read_geonames():
    f = RAW / "geonames" / "geonames_MN.csv"
    if not f.exists():
        warn("GeoNames not downloaded - skipped")
        return pd.DataFrame()
    g = pd.read_csv(f, dtype=str, keep_default_na=False)
    g["lat"] = g["latitude"].astype(float)
    g["lon"] = g["longitude"].astype(float)
    g["mn_alt"] = g["alternatenames"].apply(
        lambda s: next((x for x in s.split(",") if re.search("[А-Яа-яӨөҮү]", x)), ""))
    return g


def read_wikidata():
    f = RAW / "wikidata" / "wikidata_places.json"
    if not f.exists():
        warn("Wikidata not downloaded - skipped")
        return pd.DataFrame()
    classes = json.loads((RAW / "wikidata" / "wikidata_classes.json").read_text())
    rows = []
    for b in json.loads(f.read_text(encoding="utf-8"))["results"]["bindings"]:
        v = {k: x["value"] for k, x in b.items()}
        rows.append({"qid": v["item"].rsplit("/", 1)[-1], "label": v.get("itemLabel", ""),
                     "name_mn": v.get("label_mn", ""), "name_en": v.get("label_en", ""),
                     "type": classes.get(v["class"].rsplit("/", 1)[-1], "Tourist Attraction"),
                     "lat": float(v["lat"]), "lon": float(v["lon"]),
                     "elevation_m": v.get("elev", ""), "wikipedia_en": v.get("enwiki", ""),
                     "heritage": v.get("heritageLabel", "")})
    wd = pd.DataFrame(rows)
    if wd.empty:
        return wd
    # one row per item (several classes / admin values) - keep the most specific type
    prio = {t: i for i, t in enumerate(["World Heritage Site", "National Park", "Protected Area", "Monastery",
                                        "Museum", "Archaeological Site", "Monument"])}
    wd["p"] = wd["type"].map(prio).fillna(50)
    wd = wd.sort_values("p").groupby("qid", as_index=False).agg({
        "label": "first", "name_mn": "first", "name_en": "first", "type": "first", "lat": "first",
        "lon": "first", "elevation_m": "first", "wikipedia_en": "first",
        "heritage": lambda s: "; ".join(sorted({x for x in s if x}))})
    return wd


def read_ne(layer):
    f = RAW / "naturalearth" / f"{layer}_MN.geojson"
    if not f.exists():
        warn(f"Natural Earth {layer} not downloaded - skipped")
        return []
    return json.loads(f.read_text(encoding="utf-8"))["features"]


_MN = None


def mongolia_shape():
    global _MN
    if _MN is None:
        from shapely.ops import unary_union
        a1 = json.loads((RAW / "boundaries" / "geoBoundaries-MNG-ADM1_simplified.geojson").read_text())
        _MN = unary_union([shape(f["geometry"]) for f in a1["features"]])
    return _MN


def geo_len_km(geom):
    """Approximate geodesic length of a (multi)line in km (equirectangular per segment)."""
    lines = getattr(geom, "geoms", [geom])
    tot = 0.0
    for ln in lines:
        c = np.asarray(ln.coords)
        if len(c) > 1:
            tot += haversine_vec(c[:-1, 1], c[:-1, 0], c[1:, 1], c[1:, 0]).sum()
    return float(tot)


def ne_point_in_mn(geom):
    inter = geom.intersection(mongolia_shape())
    g = inter if not inter.is_empty else geom
    if g.geom_type in ("LineString", "MultiLineString"):
        g2 = max(getattr(g, "geoms", [g]), key=lambda x: x.length)
        return g2.interpolate(0.5, normalized=True)
    return g.representative_point()


# --------------------------------------------------------------------------------------
# 3. Entity builders
# --------------------------------------------------------------------------------------
def build_settlements(gn):
    ne_rows = []
    kind = {"Admin-0 capital": "Capital", "Admin-1 capital": "Aimag Centre"}
    for f in read_ne("ne_10m_populated_places_simple"):
        p = f["properties"]
        ne_rows.append({"settlement_id": f"SET-NE{p.get('ne_id') or len(ne_rows) + 1}", "name_en": p["name"],
                        "name_mn": "", "settlement_type": kind.get(p["featurecla"], "Settlement"),
                        "population": int(p.get("pop_max") or 0), "lat": p["latitude"], "lon": p["longitude"],
                        "elevation_m": np.nan, "wikidata_qid": p.get("wikidataid") or "",
                        "source": "Natural Earth", "source_id": str(p.get("ne_id", ""))})
    ne = pd.DataFrame(ne_rows)
    if gn.empty:
        return ne
    s = gn[gn["feature_code"].isin(["PPLC", "PPLA", "PPLA2", "PPL", "PPLA3"])].copy()
    # GeoNames available: it supersedes Natural Earth places
    ne = None
    s = s[(s["feature_code"] != "PPL") | (s["population"].astype(int) >= 1000)]
    kind = {"PPLC": "Capital", "PPLA": "Aimag Centre", "PPLA2": "Soum Centre", "PPLA3": "Settlement",
            "PPL": "Settlement"}
    return pd.DataFrame({
        "settlement_id": "SET-" + s["geonameid"], "name_en": s["name"], "name_mn": s["mn_alt"],
        "settlement_type": s["feature_code"].map(kind), "population": s["population"].astype(int),
        "lat": s["lat"], "lon": s["lon"], "elevation_m": s["dem"].replace("", np.nan), "wikidata_qid": "",
        "source": "GeoNames", "source_id": s["geonameid"]})


def build_features(gn, wd):
    rows = []
    if not gn.empty:
        g = gn[gn["feature_code"].isin(GEONAMES_FEATURES)]
        for r in g.itertuples():
            elev = r.elevation or r.dem
            rows.append({"name": r.name, "name_en": r.name, "name_mn": r.mn_alt,
                         "feature_type": GEONAMES_FEATURES[r.feature_code], "lat": r.lat, "lon": r.lon,
                         "elevation_m": elev if elev not in ("", "-9999") else np.nan,
                         "wikidata_qid": "", "source": "GeoNames", "source_id": r.geonameid})
    gn_rows = len(rows)

    osm = osm_elements("natural_features")
    for e in osm:
        t = e["tags"]
        if t.get("natural") == "water":
            wt = t.get("water", "lake")
            ftype = {"lake": "Lake", "reservoir": "Reservoir", "river": None, "pond": "Pond",
                     "oxbow": "Lake", "lagoon": "Lake"}.get(wt, "Lake")
        elif t.get("waterway") == "waterfall":
            ftype = "Waterfall"
        elif t.get("amenity") == "spa":
            ftype = "Hot Spring" if "рашаан" in t.get("name", "").lower() else None
        else:
            ftype = OSM_NATURAL.get(t.get("natural"))
            if ftype == "Spring" and ("hot" in t.get("name:en", "").lower() or "халуун" in t.get("name", "").lower()):
                ftype = "Hot Spring"
        if not ftype or e["lat"] is None:
            continue
        name, en, mn = best_names(t)
        rows.append({"name": name, "name_en": en, "name_mn": mn, "feature_type": ftype,
                     "lat": e["lat"], "lon": e["lon"], "elevation_m": t.get("ele", np.nan),
                     "wikidata_qid": t.get("wikidata", ""), "source": "OpenStreetMap", "source_id": e["osm_id"]})

    # rivers: aggregate way segments by name
    riv = osm_elements("rivers")
    if riv:
        rv = pd.DataFrame([{"name": e["tags"].get("name"), "en": e["tags"].get("name:en", ""),
                            "qid": e["tags"].get("wikidata", ""), "lat": e["lat"], "lon": e["lon"],
                            "id": e["osm_id"]} for e in riv if e["lat"] is not None])
        for nm, grp in rv.groupby("name"):
            mid = grp.iloc[len(grp) // 2]
            rows.append({"name": nm, "name_en": grp["en"].max() or translit(nm), "name_mn": nm,
                         "feature_type": "River", "lat": mid["lat"], "lon": mid["lon"], "elevation_m": np.nan,
                         "wikidata_qid": grp["qid"].max(), "source": "OpenStreetMap",
                         "source_id": f"{len(grp)} ways, e.g. {mid['id']}"})

    ne_types = {"Range/mtn": "Mountain Range", "Desert": "Desert", "Plateau": "Plateau"}
    for layer, ftype in (("ne_10m_lakes", "Lake"), ("ne_10m_rivers_lake_centerlines", "River"),
                         ("ne_10m_geography_regions_polys", None)):
        seen = set()
        for f in read_ne(layer):
            p = {k.lower(): v for k, v in f["properties"].items()}
            nm = p.get("name") or p.get("name_en")
            if not nm or nm in seen:
                continue
            seen.add(nm)
            ft = ftype or ne_types.get(p.get("featurecla"), "Landform")
            pt = ne_point_in_mn(shape(f["geometry"]))
            g = shape(f["geometry"])
            inside = g.intersection(mongolia_shape())
            poly = not g.geom_type.endswith("LineString")
            if poly and inside.area < 0.3 * g.area:
                continue  # mostly outside Mongolia (e.g. Sayan, Khingan ranges)
            note = "partly outside Mongolia" if poly and inside.area < 0.99 * g.area else ""
            rows.append({"name": nm, "name_en": p.get("name_en") or nm, "name_mn": "", "feature_type": ft,
                         "lat": round(pt.y, 5), "lon": round(pt.x, 5), "elevation_m": np.nan,
                         "wikidata_qid": p.get("wikidataid") or "", "source": "Natural Earth",
                         "source_id": f"{layer}:{p.get('ne_id', nm)}", "note": note})

    if not wd.empty:
        for r in wd[wd["type"].isin(NATURAL_WD)].itertuples():
            rows.append({"name": r.name_en or r.label, "name_en": r.name_en or r.label, "name_mn": r.name_mn,
                         "feature_type": r.type, "lat": r.lat, "lon": r.lon, "elevation_m": r.elevation_m or np.nan,
                         "wikidata_qid": r.qid, "source": "Wikidata", "source_id": r.qid})

    f = pd.DataFrame(rows)
    if f.empty:
        return f
    f["elevation_m"] = pd.to_numeric(f["elevation_m"].astype(str).str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    before = len(f)
    f = dedupe(f, "feature_type", km=2.0)
    print(f"   features: {before} raw rows (GeoNames {gn_rows}) -> {len(f)} after de-duplication")
    return f


def dedupe(df, type_col, km=1.0):
    """Remove cross-source duplicates: same wikidata QID, or same type within `km` with similar name."""
    df = df.reset_index(drop=True)
    order = {"Wikidata": 0, "GeoNames": 1, "Natural Earth": 2, "OpenStreetMap": 3, "Team (manual)": -1}
    df = df.sort_values("source", key=lambda s: s.map(order).fillna(3)).reset_index(drop=True)
    keep = np.ones(len(df), bool)
    seen_q = {}
    for i, q in enumerate(df["wikidata_qid"].fillna("")):
        if q:
            if q in seen_q:
                keep[i] = False
            else:
                seen_q[q] = i
    key = lambda s: re.sub(r"[^a-z]", "", translit(str(s)).lower())[:6]
    df["_k"] = df["name_en"].map(key)
    lat, lon = df["lat"].to_numpy(float), df["lon"].to_numpy(float)
    for t, idx in df.groupby(type_col).groups.items():
        idx = np.array(sorted(idx))
        for j, i in enumerate(idx):
            if not keep[i]:
                continue
            rest = idx[j + 1:]
            rest = rest[keep[rest]]
            if not len(rest):
                continue
            d = haversine_vec(lat[i], lon[i], lat[rest], lon[rest])
            close = rest[(d <= km) & ((df["_k"].to_numpy()[rest] == df["_k"].iat[i]) | (d <= 0.2))]
            keep[close] = False
    return df[keep].drop(columns="_k").reset_index(drop=True)


TEAM_DEST_COORDS = {  # approximate coordinates added during cleaning (to verify against Wikidata)
    "Khuvsgul Lake": (51.10, 100.48, "Lake", "Хөвсгөл нуур"),
    "Terelj Valley & Granite Rocks": (47.99, 107.46, "National Park", "Тэрэлж"),
    "Khongoryn Els": (43.78, 102.25, "Sand Dune", "Хонгорын элс"),
    "Orkhon Valley & Waterfall": (46.785, 101.95, "Waterfall", "Орхоны хүрхрээ"),
    "Khorgo-Terkhiin Tsagaan Nuur": (48.17, 99.85, "National Park", "Хорго-Тэрхийн Цагаан нуур"),
    "Altai Tavan Bogd Massif": (49.15, 87.82, "National Park", "Алтай Таван Богд"),
    "Bayanzag (Flaming Cliffs)": (44.14, 103.73, "Archaeological Site", "Баянзаг"),
    "Hustai Mountains": (47.70, 105.88, "National Park", "Хустай"),
    "Tsagaan Suvarga (White Stupa)": (44.58, 105.80, "Natural Landmark", "Цагаан суварга"),
    "Yolyn Am (Vulture Gorge)": (43.49, 104.07, "Canyon", "Ёлын ам"),
    "Tsenkher Hot Spring": (47.32, 101.66, "Hot Spring", "Цэнхэрийн халуун рашаан"),
    "Ongi Monastery": (45.34, 104.00, "Monastery", "Онгийн хийд"),
}
TEAM_FIXES = {  # accommodation name -> (correct province alias, correct destination)
    "Tsenkher Hot Spring Resort": ("arkhangai", "Tsenkher Hot Spring",
                                   "Tsenkher hot spring is in Tsenkher soum, Arkhangai - not Övörkhangai/Orkhon Valley"),
    "Secret of Ongi / Khongor Camp": ("dundgovi", "Ongi Monastery",
                                      "Secret of Ongi camp is beside Ongi Monastery (Saikhan-Ovoo soum, Dundgovi), not Khongoryn Els (Ömnögovi)"),
}


def team_data():
    f = RAW / "team" / "placeandresort.csv"
    if not f.exists():
        warn("team CSV missing - skipped")
        return pd.DataFrame(), pd.DataFrame()
    t = pd.read_csv(f, dtype=str).apply(lambda c: c.map(clean_str))
    months = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep",
                                          "oct", "nov", "dec"], 1)}
    dest_rows, acc_rows = {}, []
    for i, r in t.iterrows():
        prov_alias, dest = r["province_name"].lower(), r["name_geographic_feature"]
        if r["name_accommodation"] in TEAM_FIXES:
            prov_alias, dest, why = TEAM_FIXES[r["name_accommodation"]]
            corrections.append({"dataset": "placeandresort.csv", "row": i + 2, "entity": r["name_accommodation"],
                                "field": "province_name / name_geographic_feature",
                                "old_value": f"{r['province_name']} / {r['name_geographic_feature']}",
                                "new_value": f"{prov_alias} / {dest}", "reason": why})
        lat, lon, dtype, mn = TEAM_DEST_COORDS[dest]
        did = "DST-T" + re.sub(r"[^A-Z]", "", dest.upper())[:10]
        if dest not in dest_rows:
            orig_ft = r["feature_type"] if r["name_geographic_feature"] == dest else ""
            dest_rows[dest] = {"destination_id": did, "name": dest, "name_en": dest, "name_mn": mn,
                               "destination_type": dtype, "description": orig_ft, "lat": lat, "lon": lon,
                               "elevation_m": float(r["elevation_m"]) if r["name_geographic_feature"] == dest else np.nan,
                               "wikidata_qid": "", "heritage": "", "source": "Team (manual)",
                               "source_id": "placeandresort.csv"}
        season = r["open_season"].lower()
        if "year" in season:
            om, cm = 1, 12
        else:
            a, b = [x.strip()[:3] for x in season.split("-")]
            om, cm = months[a], months[b]
        sub = r["accommodation_type"]
        acc_rows.append({"name": r["name_accommodation"], "name_en": r["name_accommodation"], "name_mn": "",
                         "accommodation_type": ACC_TYPES.get(sub.lower(), "Other"), "accommodation_subtype": sub,
                         "capacity": int(r["capacity"]), "stars": np.nan, "phone": "",
                         "phone_unverified": r["phone"], "website": "", "open_month": om, "close_month": cm,
                         "lat": np.nan, "lon": np.nan, "province_id": PROVINCE_ALIASES[prov_alias],
                         "near_destination_id": did, "wikidata_qid": "", "source": "Team (manual)",
                         "source_id": f"placeandresort.csv:row{i + 2}", "verified": False})
    ex = RAW / "team" / "extra_attractions.csv"
    if ex.exists():  # attractions visited by the collected tour routes (team data production)
        for r in pd.read_csv(ex, dtype=str).itertuples():
            did = "DST-T" + re.sub(r"[^A-Z]", "", r.name.upper())[:10]
            dest_rows[r.name] = {"destination_id": did, "name": r.name, "name_en": r.name, "name_mn": r.name_mn,
                                 "destination_type": r.attraction_type, "description": "", "lat": float(r.lat),
                                 "lon": float(r.lon), "elevation_m": np.nan, "wikidata_qid": "", "heritage": "",
                                 "source": "Team (manual)", "source_id": r.source}
    corrections.append({"dataset": "placeandresort.csv", "row": "all", "entity": "all", "field": "phone",
                        "old_value": "phone", "new_value": "phone_unverified",
                        "reason": "Phone numbers have no recorded source; moved to phone_unverified until checked"})
    corrections.append({"dataset": "placeandresort.csv", "row": "all", "entity": "all", "field": "open_season",
                        "old_value": "'May - Oct' text", "new_value": "open_month / close_month (1-12)",
                        "reason": "Machine-readable season"})
    corrections.append({"dataset": "placeandresort.csv", "row": "all", "entity": "all", "field": "accommodation_type",
                        "old_value": "12 free-text labels", "new_value": "controlled accommodation_type + original as subtype",
                        "reason": "Controlled vocabulary"})
    corrections.append({"dataset": "placeandresort.csv", "row": "all", "entity": "all",
                        "field": "structure", "old_value": "accommodation + feature in one row",
                        "new_value": "split into destinations.csv and accommodations.csv (near_destination_id link)",
                        "reason": "One file per entity type (normalisation)"})
    return pd.DataFrame(dest_rows.values()), pd.DataFrame(acc_rows)


def build_destinations(gn, wd, team_dest):
    rows = []
    for e in osm_elements("attractions"):
        t = e["tags"]
        if e["lat"] is None:
            continue
        name, en, mn = best_names(t)
        if not name:
            continue
        if t.get("tourism") in ("museum", "gallery"):
            dt = "Museum"
        elif t.get("tourism") == "viewpoint":
            dt = "Viewpoint"
        elif t.get("amenity") in ("monastery", "place_of_worship") or t.get("historic") == "monastery":
            dt = "Monastery"
        elif t.get("historic") in ("archaeological_site", "ruins", "stone", "tomb", "fort"):
            dt = "Archaeological Site"
        elif t.get("historic") in ("monument", "memorial", "city_gate", "castle"):
            dt = "Monument"
        elif t.get("tourism") in ("zoo", "theme_park"):
            dt = "Leisure Park"
        else:
            dt = "Tourist Attraction"
        rows.append({"name": name, "name_en": en, "name_mn": mn, "destination_type": dt,
                     "description": clean_str(t.get("description", ""))[:200], "lat": e["lat"], "lon": e["lon"],
                     "elevation_m": t.get("ele", np.nan), "wikidata_qid": t.get("wikidata", ""), "heritage": "",
                     "website": t.get("website", t.get("contact:website", "")), "opening_hours": t.get("opening_hours", ""),
                     "source": "OpenStreetMap", "source_id": e["osm_id"]})
    for e in osm_elements("protected_areas"):
        t = e["tags"]
        name, en, mn = best_names(t)
        if not name or e["lat"] is None:
            continue
        dt = "National Park" if (t.get("boundary") == "national_park" or "national park" in en.lower()
                                 or "байгалийн цогцолбор" in name.lower()) else "Protected Area"
        rows.append({"name": name, "name_en": en, "name_mn": mn, "destination_type": dt,
                     "description": clean_str(t.get("protection_title", "")), "lat": e["lat"], "lon": e["lon"],
                     "elevation_m": np.nan, "wikidata_qid": t.get("wikidata", ""), "heritage": "",
                     "website": t.get("website", ""), "opening_hours": "", "source": "OpenStreetMap",
                     "source_id": e["osm_id"]})
    if not wd.empty:
        for r in wd[~wd["type"].isin(NATURAL_WD)].itertuples():
            rows.append({"name": r.name_en or r.label, "name_en": r.name_en or r.label, "name_mn": r.name_mn,
                         "destination_type": "Protected Area" if r.type == "World Heritage Site" else r.type,
                         "description": r.wikipedia_en, "lat": r.lat, "lon": r.lon,
                         "elevation_m": r.elevation_m or np.nan, "wikidata_qid": r.qid, "heritage": r.heritage,
                         "website": "", "opening_hours": "", "source": "Wikidata", "source_id": r.qid})
    if not gn.empty:
        for r in gn[gn["feature_code"].isin(GEONAMES_DEST)].itertuples():
            rows.append({"name": r.name, "name_en": r.name, "name_mn": r.mn_alt,
                         "destination_type": GEONAMES_DEST[r.feature_code], "description": "", "lat": r.lat,
                         "lon": r.lon, "elevation_m": np.nan, "wikidata_qid": "", "heritage": "", "website": "",
                         "opening_hours": "", "source": "GeoNames", "source_id": r.geonameid})
    d = pd.DataFrame(rows)
    if not team_dest.empty:
        d = pd.concat([team_dest, d], ignore_index=True)
    d["elevation_m"] = pd.to_numeric(d["elevation_m"].astype(str).str.extract(r"(-?\d+\.?\d*)")[0], errors="coerce")
    before = len(d)
    d = dedupe(d, "destination_type", km=1.0)
    print(f"   destinations: {before} raw rows -> {len(d)} after de-duplication")
    return d


def build_accommodations(gn, team_acc):
    rows = []
    for e in osm_elements("accommodation"):
        t = e["tags"]
        if e["lat"] is None:
            continue
        name, en, mn = best_names(t)
        raw_type = t.get("tourism") or t.get("leisure")
        rows.append({"name": name, "name_en": en, "name_mn": mn,
                     "accommodation_type": ACC_TYPES.get(raw_type, "Other"), "accommodation_subtype": raw_type,
                     "capacity": pd.to_numeric(t.get("beds", t.get("capacity")), errors="coerce"),
                     "stars": pd.to_numeric(t.get("stars"), errors="coerce"),
                     "phone": t.get("phone", t.get("contact:phone", "")), "phone_unverified": "",
                     "website": t.get("website", t.get("contact:website", "")), "open_month": np.nan,
                     "close_month": np.nan, "lat": e["lat"], "lon": e["lon"], "near_destination_id": "",
                     "wikidata_qid": t.get("wikidata", ""), "source": "OpenStreetMap", "source_id": e["osm_id"],
                     "verified": True})
    if not gn.empty:
        for r in gn[gn["feature_code"].isin(GEONAMES_ACC)].itertuples():
            rows.append({"name": r.name, "name_en": r.name, "name_mn": r.mn_alt,
                         "accommodation_type": GEONAMES_ACC[r.feature_code], "accommodation_subtype": r.feature_code,
                         "capacity": np.nan, "stars": np.nan, "phone": "", "phone_unverified": "", "website": "",
                         "open_month": np.nan, "close_month": np.nan, "lat": r.lat, "lon": r.lon,
                         "near_destination_id": "", "wikidata_qid": "", "source": "GeoNames",
                         "source_id": r.geonameid, "verified": True})
    a = pd.DataFrame(rows)
    a = pd.concat([team_acc, a], ignore_index=True) if not team_acc.empty else a
    a = a[a["name"].astype(str).str.len() > 0].reset_index(drop=True)
    if a["lat"].notna().any():
        geo = a[a["lat"].notna()]
        geo = dedupe(geo, "accommodation_type", km=0.3)
        a = pd.concat([a[a["lat"].isna()], geo], ignore_index=True)
    return a


def build_services():
    stype = {"restaurant": "Restaurant", "cafe": "Cafe", "fast_food": "Fast Food", "pub": "Bar", "bar": "Bar",
             "fuel": "Fuel Station", "bus_station": "Bus Station", "car_rental": "Car Rental", "taxi": "Taxi"}
    rows = []
    for grp in ("food", "transport_services"):
        for e in osm_elements(grp):
            t = e["tags"]
            if e["lat"] is None:
                continue
            if t.get("aeroway") == "aerodrome":
                st = "Airport"
            elif t.get("railway") in ("station", "halt"):
                st = "Railway Station"
            else:
                st = stype.get(t.get("amenity"), "Other")
            name, en, mn = best_names(t)
            rows.append({"name": name, "name_en": en, "name_mn": mn, "service_type": st,
                         "service_category": "Food & Drink" if grp == "food" else "Transport",
                         "brand": t.get("brand", t.get("operator", "")), "cuisine": t.get("cuisine", ""),
                         "opening_hours": t.get("opening_hours", ""),
                         "phone": t.get("phone", t.get("contact:phone", "")),
                         "iata": t.get("iata", ""), "lat": e["lat"], "lon": e["lon"],
                         "source": "OpenStreetMap", "source_id": e["osm_id"]})
    if not any(r["service_type"] == "Airport" for r in rows):
        for f in read_ne("ne_10m_airports"):
            p = f["properties"]
            g = shape(f["geometry"])
            rows.append({"name": p["name"], "name_en": p.get("name_en") or p["name"], "name_mn": "",
                         "service_type": "Airport", "service_category": "Transport", "brand": "", "cuisine": "",
                         "opening_hours": "", "phone": "", "iata": p.get("iata_code", ""), "lat": g.y, "lon": g.x,
                         "source": "Natural Earth", "source_id": p.get("wikidataid", "")})
    return pd.DataFrame(rows)


def build_ne_roads(settlements):
    """Natural Earth main roads clipped to Mongolia + road-network distances between settlements."""
    import networkx as nx
    feats = read_ne("ne_10m_roads")
    if not feats:
        return pd.DataFrame(), pd.DataFrame()
    mn = mongolia_shape()
    G = nx.Graph()
    rows = []
    snap = lambda x, y: (round(x, 3), round(y, 3))
    for i, f in enumerate(feats, 1):
        g = shape(f["geometry"]).intersection(mn.buffer(0.02))
        if g.is_empty:
            continue
        p = f["properties"]
        km = geo_len_km(g)
        for ln in getattr(g, "geoms", [g]):
            if ln.geom_type != "LineString":
                continue
            c = list(ln.coords)
            for (x1, y1), (x2, y2) in zip(c[:-1], c[1:]):
                d = float(haversine_vec(y1, x1, y2, x2))
                G.add_edge(snap(x1, y1), snap(x2, y2), weight=d)
        rows.append({"road_id": f"ROAD-NE{i:03d}", "ref": "", "name": p.get("name") or "",
                     "highway_class": p.get("type") or "Road", "surface": "", "length_km": round(km, 1),
                     "source": "Natural Earth", "source_id": str(p.get("ne_id", ""))})
    roads = pd.DataFrame(rows)
    # attach settlements to nearest road node (<= 15 km) and compute shortest road distances
    nodes = np.array(list(G.nodes))
    conn = []
    if settlements is not None and not settlements.empty and len(nodes):
        att = {}
        for r in settlements.itertuples():
            d = haversine_vec(r.lat, r.lon, nodes[:, 1], nodes[:, 0])
            j = int(np.argmin(d))
            if d[j] <= 15:
                att[r.settlement_id] = (tuple(nodes[j]), float(d[j]), r.name_en)
        ids = list(att)
        for i, a in enumerate(ids):
            dist = nx.single_source_dijkstra_path_length(G, att[a][0], weight="weight")
            for b in ids[i + 1:]:
                if att[b][0] in dist:
                    conn.append({"from_settlement_id": a, "from_name": att[a][2], "to_settlement_id": b,
                                 "to_name": att[b][2],
                                 "road_distance_km": round(dist[att[b][0]] + att[a][1] + att[b][1], 1),
                                 "basis": "shortest path on Natural Earth road network"})
    return roads, pd.DataFrame(conn)


def build_roads():
    f = RAW / "osm" / "osm_roads.json"
    if not f.exists():
        warn("OSM roads not downloaded - skipped")
        return pd.DataFrame(), pd.DataFrame()
    rows = []
    for e in json.loads(f.read_text(encoding="utf-8")).get("elements", []):
        t = e.get("tags", {})
        rows.append({"road_id": f"ROAD-{t.get('id', e.get('id'))}", "ref": clean_str(t.get("ref")),
                     "name": clean_str(t.get("name")), "name_en": clean_str(t.get("name_en")) or translit(t.get("name", "")),
                     "highway_class": t.get("highway"), "surface": t.get("surface", ""),
                     "length_km": round(float(t.get("length_m") or 0) / 1000, 3),
                     "source": "OpenStreetMap", "source_id": f"way/{t.get('id', e.get('id'))}"})
    roads = pd.DataFrame(rows)
    routes = (roads[roads["ref"] != ""].groupby("ref")
              .agg(name=("name", lambda s: s.mode().iat[0] if len(s.mode()) else ""),
                   highway_class=("highway_class", lambda s: s.mode().iat[0]),
                   total_length_km=("length_km", "sum"), segments=("road_id", "count"))
              .reset_index().sort_values("total_length_km", ascending=False))
    routes["total_length_km"] = routes["total_length_km"].round(1)
    routes.insert(0, "route_id", ["RTE-" + re.sub(r"\W", "", r) for r in routes["ref"]])
    return roads, routes


def assign_ids(df, prefix, col):
    if df.empty:
        return df
    if col in df.columns and df[col].astype(str).str.len().gt(0).all():
        return df
    ids = [f"{prefix}-{i:05d}" for i in range(1, len(df) + 1)]
    if col in df.columns:
        df[col] = [x if isinstance(x, str) and x else y for x, y in zip(df[col], ids)]
    else:
        df.insert(0, col, ids)
    return df


def near_to(src, src_id, tgt, tgt_id, tgt_kind, km, k=15):
    if src.empty or tgt.empty:
        return []
    tgt = tgt[tgt["lat"].notna()]
    tl, tn, ti = tgt["lat"].to_numpy(float), tgt["lon"].to_numpy(float), tgt[tgt_id].to_numpy()
    out = []
    for r in src[src["lat"].notna()].itertuples():
        d = haversine_vec(r.lat, r.lon, tl, tn)
        idx = np.where(d <= km)[0]
        idx = idx[np.argsort(d[idx])][:k]
        out += [{"from_id": getattr(r, src_id), "to_id": ti[j], "to_type": tgt_kind,
                 "distance_km": round(float(d[j]), 2)} for j in idx if ti[j] != getattr(r, src_id)]
    return out


# --------------------------------------------------------------------------------------
# 4. Main
# --------------------------------------------------------------------------------------
def main():
    print("[build] administrative units")
    provinces, soums, locate = build_admin()
    gn, wd = read_geonames(), read_wikidata()

    print("[build] team data cleaning")
    team_dest, team_acc = team_data()

    print("[build] entities")
    settlements = build_settlements(gn)
    features = build_features(gn, wd)
    destinations = build_destinations(gn, wd, team_dest)
    accommodations = build_accommodations(gn, team_acc)
    services = build_services()
    roads, routes = build_roads()
    settlements_tmp = settlements
    road_conn = pd.DataFrame()
    if roads.empty:
        roads, road_conn = build_ne_roads(settlements_tmp)

    settlements = add_location(settlements, locate) if not settlements.empty else settlements
    features = assign_ids(add_location(features, locate), "FEA", "feature_id")
    destinations = assign_ids(add_location(destinations, locate), "DST", "destination_id")
    services = assign_ids(add_location(services, locate), "SRV", "service_id")
    # team accommodations have no coordinates: keep their stated province
    if not accommodations.empty:
        geo = accommodations["lat"].notna()
        team_prov = accommodations["province_id"].copy() if "province_id" in accommodations else None
        accommodations = add_location(accommodations, locate)
        if team_prov is not None:
            accommodations.loc[~geo, "province_id"] = team_prov[~geo]
            accommodations.loc[~geo, "distance_from_ub_km"] = np.nan
        accommodations = assign_ids(accommodations, "ACC", "accommodation_id")

    # consistency check: team-stated province vs. spatial province of the destination point
    if not accommodations.empty and not destinations.empty:
        dprov = destinations.set_index("destination_id")["province_id"].to_dict()
        team = accommodations[accommodations["source"] == "Team (manual)"]
        for (did, stated), _ in team.groupby(["near_destination_id", "province_id"]):
            if did in dprov and dprov[did] != stated:
                corrections.append({"dataset": "placeandresort.csv", "row": "-", "entity": did, "field": "province_id",
                                    "old_value": stated, "new_value": f"{dprov[did]} (spatial, kept for review)",
                                    "reason": "Destination point falls in a different province polygon than stated "
                                              "by the team (area spans a border) - verify"})

    print("[build] activities (rule-based)")
    activities = pd.DataFrame([{"activity_id": k, "name_en": v[0], "category": v[1]} for k, v in ACTIVITIES.items()])
    ea = []
    for df, idc, tc in ((destinations, "destination_id", "destination_type"),
                        (features, "feature_id", "feature_type")):
        if df.empty:
            continue
        for r in df[[idc, tc]].itertuples(index=False):
            ea += [{"entity_id": r[0], "activity_id": a, "basis": f"rule: {r[1]}"} for a in TYPE_ACTIVITIES.get(r[1], [])]
    entity_activity = pd.DataFrame(ea)

    print("[build] NEAR_TO relations")
    main_feat = features[features["feature_type"].isin(["Lake", "Hot Spring", "Sand Dune", "Waterfall", "Volcano",
                                                        "Canyon", "Peak", "Mountain"])] if not features.empty else features
    nt = []
    nt += near_to(destinations, "destination_id", accommodations, "accommodation_id", "Accommodation", 25)
    nt += near_to(destinations, "destination_id", services, "service_id", "Service", 10)
    nt += near_to(main_feat, "feature_id", accommodations, "accommodation_id", "Accommodation", 25)
    nt += near_to(destinations, "destination_id", destinations, "destination_id", "Destination", 30, k=10)
    nt += near_to(destinations, "destination_id", features, "feature_id", "GeographicFeature", 30, k=5)
    nt += near_to(destinations, "destination_id", settlements, "settlement_id", "Settlement", 150, k=1)
    # team accommodations: stated link to their destination
    if not accommodations.empty:
        for r in accommodations[accommodations["near_destination_id"].astype(str).str.len() > 0].itertuples():
            nt.append({"from_id": r.near_destination_id, "to_id": r.accommodation_id, "to_type": "Accommodation",
                       "distance_km": np.nan})
    near = pd.DataFrame(nt, columns=["from_id", "to_id", "to_type", "distance_km"])

    tables = {"provinces": provinces, "soums": soums, "settlements": settlements,
              "geographic_features": features, "destinations": destinations, "accommodations": accommodations,
              "services": services, "roads": roads, "road_routes": routes, "road_connections": road_conn, "activities": activities,
              "entity_activity": entity_activity, "near_to": near}
    for name, df in tables.items():
        if df is None or df.empty:
            warn(f"{name} is empty (source not downloaded yet)")
            continue
        df.to_csv(STD / f"{name}.csv", index=False, encoding="utf-8")
        print(f"   {name}.csv: {len(df)} rows")

    write_docs(tables)


def write_docs(tables):
    D = DOCS / "interim"
    D.mkdir(parents=True, exist_ok=True)
    summary = [{"file": f"data/interim/{n}.csv", "rows": len(d), "columns": len(d.columns),
                "column_names": "; ".join(d.columns)} for n, d in tables.items() if d is not None and not d.empty]
    pd.DataFrame(summary).to_csv(D / "dataset_summary.csv", index=False)
    pd.DataFrame(corrections).to_csv(DOCS / "corrections_log.csv", index=False)

    # missing-value / quality report
    lines = ["# Data quality report (auto-generated)\n"]
    for n, d in tables.items():
        if d is None or d.empty:
            continue
        lines.append(f"\n## {n}.csv - {len(d)} rows\n")
        lines.append("| column | non-empty % |\n|---|---|")
        for c in d.columns:
            filled = d[c].replace("", np.nan).notna().mean() * 100
            lines.append(f"| {c} | {filled:.1f} |")
        if "source" in d.columns:
            lines.append("\nRows by source: " + ", ".join(f"{k}: {v}" for k, v in d["source"].value_counts().items()))
    (D / "quality_report.md").write_text("\n".join(lines), encoding="utf-8")

    # competency-question coverage
    T = {k: (0 if v is None else len(v)) for k, v in tables.items()}
    feat = tables["geographic_features"]
    nlake = int((feat["feature_type"] == "Lake").sum()) if T["geographic_features"] else 0
    cq = [
        ("CQ1", "Which tourist destinations are in a given aimag/soum?", "destinations, provinces, soums",
         T["destinations"], "LOCATED_IN via province_id / soum_id"),
        ("CQ2", "Which resorts are near Lake Khövsgöl?", "geographic_features, accommodations, near_to",
         T["near_to"], "NEAR_TO with distance_km (<=25 km)"),
        ("CQ3", "Which destinations can be reached on a 3-day trip from Ulaanbaatar?",
         "destinations, settlements, roads, road_connections, near_to", T["road_connections"],
         "distance_from_ub_km + road distance UB->settlements (road_connections) + NEAR_TO settlement"),
        ("CQ4", "Which restaurants, hotels, fuel stations are near a destination?", "services, accommodations, near_to",
         T["services"], "NEAR_TO (<=10 km services)"),
        ("CQ5", "Which other resorts are near my resort?", "accommodations, near_to", T["accommodations"],
         "spatial proximity between accommodations"),
        ("CQ6", "How many lakes, mountains, rivers per aimag?", "geographic_features, provinces", T["geographic_features"],
         f"group by province_id, feature_type (lakes: {nlake})"),
        ("CQ7", "Which activities are possible at a place?", "activities, entity_activity", T["entity_activity"],
         "rule-based mapping from type (to be refined)"),
        ("CQ8", "Which region has the most tourism services?", "services, accommodations, destinations, provinces",
         T["services"] + T["accommodations"], "counts / density per province (area_km2)"),
    ]
    pd.DataFrame(cq, columns=["cq_id", "question", "datasets", "supporting_rows", "how"]).to_csv(
        D / "cq_coverage.csv", index=False)

    desc = {
        "province_id": "ISO 3166-2:MN code of the aimag (MN-1 = Ulaanbaatar)", "soum_id": "Soum identifier (SUM-nnn)",
        "name": "Original name as in source", "name_en": "English / Latin name (MNS 5217 transliteration if none)",
        "name_mn": "Mongolian Cyrillic name", "lat": "Latitude, WGS84 decimal degrees",
        "lon": "Longitude, WGS84 decimal degrees", "elevation_m": "Elevation in metres",
        "distance_from_ub_km": "Great-circle distance to Sükhbaatar Square, Ulaanbaatar (km)",
        "source": "Source dataset", "source_id": "Identifier in source dataset (OSM type/id, GeoNames id, Wikidata QID)",
        "wikidata_qid": "Wikidata item identifier", "feature_type": "Controlled type of natural feature",
        "destination_type": "Controlled type of tourist destination",
        "accommodation_type": "Controlled accommodation type", "accommodation_subtype": "Original type label",
        "capacity": "Beds/guests capacity", "open_month": "First open month (1-12)", "close_month": "Last open month (1-12)",
        "service_type": "Controlled service type", "distance_km": "Great-circle distance between entities (km)",
        "from_id": "Source entity id", "to_id": "Target entity id", "to_type": "Target entity class",
        "verified": "False = manually collected by team, not yet verified against a public source",
        "phone_unverified": "Phone from team sheet, no recorded source", "area_km2": "Approximate area (km2)",
        "length_km": "Road segment length (km)", "total_length_km": "Total length of route (km)",
        "near_destination_id": "Destination the team listed this accommodation under",
        "basis": "How the relation was derived", "activity_id": "Activity identifier (ACT-nn)",
        "entity_id": "destination_id or feature_id", "highway_class": "OSM highway class",
        "settlement_type": "Capital / Aimag Centre / Soum Centre / Settlement", "population": "Population (source)",
        "note": "Data-quality note", "road_distance_km": "Shortest distance along the road network (km)",
        "from_settlement_id": "Settlement at one end", "to_settlement_id": "Settlement at other end",
        "from_name": "Name of from-settlement", "to_name": "Name of to-settlement", "type": "Unit type",
        "source_name": "Name as written in the source", "soum_count": "Number of soums in the province",
        "settlement_id": "Settlement identifier", "feature_id": "Geographic feature identifier",
        "destination_id": "Destination identifier", "accommodation_id": "Accommodation identifier",
        "service_id": "Service identifier", "road_id": "Road segment identifier", "category": "Activity category",
        "description": "Short description / original feature label", "heritage": "Heritage designation",
        "stars": "Hotel stars", "website": "Website", "opening_hours": "Opening hours",
        "service_category": "Food & Drink / Transport", "iata": "IATA airport code", "brand": "Brand/operator",
        "cuisine": "Cuisine", "phone": "Phone (from public source)", "surface": "Road surface",
    }
    dd = []
    for n, d in tables.items():
        if d is None or d.empty:
            continue
        for c in d.columns:
            dd.append({"file": f"{n}.csv", "column": c, "dtype": str(d[c].dtype), "description": desc.get(c, ""),
                       "example": next((str(x) for x in d[c] if str(x) not in ("", "nan")), "")[:60]})
    pd.DataFrame(dd).to_csv(D / "data_dictionary.csv", index=False)


if __name__ == "__main__":
    main()
