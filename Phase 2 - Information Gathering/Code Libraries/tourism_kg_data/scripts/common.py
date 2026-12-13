"""Shared paths, HTTP helper and small utilities for the Mongolia Tourism KG pipeline."""
import json
import re
import math
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
STD = ROOT / "data" / "interim"  # integrated, cleaned tables (build_standard.py)
ETYPE_DIR = ROOT / "data" / "standard"  # final standard dataset: one file per EType (export_etypes.py)
DOCS = ROOT / "docs"
LOG = RAW / "retrieval_log.json"

USER_AGENT = "NUM-KGE-Team4-TourismKG/1.0 (student course project; contact via course)"

# Ulaanbaatar reference point (Sukhbaatar Square) used for distance CQ
UB_LAT, UB_LON = 47.9186, 106.9176


def http_get(url, params=None, timeout=300, retries=3, stream=False, headers=None):
    h = {"User-Agent": USER_AGENT}
    h.update(headers or {})
    last = None
    for i in range(retries):
        try:
            r = requests.get(url, params=params, timeout=timeout, headers=h, stream=stream)
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except requests.RequestException as e:
            last = str(e)
        wait = 10 * (i + 1)
        print(f"   retry {i + 1}/{retries} in {wait}s ({last})")
        time.sleep(wait)
    raise RuntimeError(f"GET failed: {url} -> {last}")


def http_post(url, data, timeout=400, retries=3):
    last = None
    for i in range(retries):
        try:
            r = requests.post(url, data=data, timeout=timeout, headers={"User-Agent": USER_AGENT})
            if r.status_code == 200:
                return r
            last = f"HTTP {r.status_code}: {r.text[:200]}"
        except requests.RequestException as e:
            last = str(e)
        wait = 15 * (i + 1)
        print(f"   retry {i + 1}/{retries} in {wait}s ({last})")
        time.sleep(wait)
    raise RuntimeError(f"POST failed: {url} -> {last}")


def log_retrieval(source, url, files, rows=None):
    """Append provenance info (what/when/where) used later in the report."""
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    log = [e for e in log if e["source"] != source]
    log.append({
        "source": source,
        "url": url,
        "files": [str(Path(f).relative_to(ROOT)) for f in files],
        "rows": rows,
        "retrieved_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False))


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


# Mongolian Cyrillic -> Latin (MNS 5217:2012 style), used to give every entity a Latin name
_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "ye", "ё": "yo", "ж": "j", "з": "z",
    "и": "i", "й": "i", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "ө": "ö", "п": "p",
    "р": "r", "с": "s", "т": "t", "у": "u", "ү": "ü", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "sh", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}


def translit(s):
    if not s or not isinstance(s, str):
        return ""
    out = []
    vowels = set("аэиоуөүеёюяы")
    for i, ch in enumerate(s):
        lo = ch.lower()
        if lo in _CYR:
            t = _CYR[lo]
            if lo == "е" and i > 0 and s[i - 1].lower() in _CYR and s[i - 1].lower() not in vowels:
                t = "e"  # 'ye' only at word start / after a vowel
            out.append(t.capitalize() if ch != lo and t else t)
        else:
            out.append(ch)
    return "".join(out)


def plain(s):
    """Project spelling convention (as in the Phase 1 report): Khuvsgul, Tuv, Umnugovi - no diacritics."""
    if not isinstance(s, str):
        return s
    for a, b in (("ö", "u"), ("ü", "u"), ("Ö", "U"), ("Ü", "U")):
        s = s.replace(a, b)
    return s


def gb_romanize(s):
    """geoBoundaries soum names use x=kh, c=ts and ' for umlauts (e.g. Xanx, Cecerleg, Mo'ron)."""
    if not isinstance(s, str):
        return s
    s = s.replace("o'", "u").replace("u'", "u").replace("O'", "U").replace("U'", "U")
    s = re.sub(r"c(?!h)", "ts", s)
    s = re.sub(r"C(?!h)", "Ts", s)
    s = s.replace("x", "kh").replace("X", "Kh")
    return s
