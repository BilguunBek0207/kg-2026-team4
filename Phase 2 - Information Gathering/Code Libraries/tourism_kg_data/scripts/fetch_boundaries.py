"""Step 1 - Administrative boundaries (aimag = ADM1, soum = ADM2) from geoBoundaries (CC BY 4.0)."""
from common import RAW, http_get, log_retrieval

BASE = "https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/MNG"


def main():
    out = RAW / "boundaries"
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for level in ("ADM1", "ADM2"):
        url = f"{BASE}/{level}/geoBoundaries-MNG-{level}_simplified.geojson"
        f = out / f"geoBoundaries-MNG-{level}_simplified.geojson"
        if f.exists() and f.stat().st_size > 1000:
            print(f"[boundaries] {level} already present")
        else:
            print(f"[boundaries] downloading {level}")
            f.write_bytes(http_get(url).content)
        files.append(f)
    log_retrieval("geoBoundaries", BASE, files)


if __name__ == "__main__":
    main()
