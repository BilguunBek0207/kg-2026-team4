"""Step 2 - GeoNames Mongolia dump (CC BY 4.0): lakes, mountains, rivers, springs, admin units."""
import io
import zipfile

import pandas as pd

from common import RAW, http_get, log_retrieval

DUMP = "https://download.geonames.org/export/dump"
COLS = ["geonameid", "name", "asciiname", "alternatenames", "latitude", "longitude",
        "feature_class", "feature_code", "country_code", "cc2", "admin1_code", "admin2_code",
        "admin3_code", "admin4_code", "population", "elevation", "dem", "timezone", "modification_date"]


def main():
    out = RAW / "geonames"
    out.mkdir(parents=True, exist_ok=True)

    print("[geonames] downloading MN.zip")
    z = zipfile.ZipFile(io.BytesIO(http_get(f"{DUMP}/MN.zip").content))
    z.extract("MN.txt", out)
    df = pd.read_csv(out / "MN.txt", sep="\t", names=COLS, dtype=str, keep_default_na=False, quoting=3)
    df.to_csv(out / "geonames_MN.csv", index=False)
    print(f"[geonames] MN.txt rows: {len(df)}")

    print("[geonames] downloading admin1 codes + feature codes")
    a1 = http_get(f"{DUMP}/admin1CodesASCII.txt").text
    (out / "admin1_MN.txt").write_text("\n".join(l for l in a1.splitlines() if l.startswith("MN.")), encoding="utf-8")
    fc = http_get(f"{DUMP}/featureCodes_en.txt").text
    (out / "featureCodes_en.txt").write_text(fc, encoding="utf-8")

    log_retrieval("GeoNames", f"{DUMP}/MN.zip",
                  [out / "geonames_MN.csv", out / "admin1_MN.txt", out / "featureCodes_en.txt"], rows=len(df))


if __name__ == "__main__":
    main()
