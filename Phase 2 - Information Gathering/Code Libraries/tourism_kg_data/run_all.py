"""Run the whole Information Gathering pipeline:  python run_all.py

  1. fetch_boundaries  - geoBoundaries ADM1/ADM2 (aimag, soum polygons)
  2. fetch_geonames    - GeoNames MN dump (lakes, mountains, rivers, springs, settlements)
  3. fetch_osm         - OpenStreetMap via Overpass (accommodation, attractions, food, fuel, transport,
                         natural features, rivers, protected areas, roads)
  4. fetch_wikidata    - Wikidata SPARQL (attractions, protected areas, natural landmarks)
  5. build_standard    - cleaning, standardisation, integration -> data/interim/*.csv
  6. export_etypes     - standard dataset, one CSV per ER-model EType -> data/standard/*.csv + docs/

Use --skip-fetch to only rebuild the standard dataset from existing raw files.
A failing source does not stop the run; build_standard works with whatever is present.
"""
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "scripts"))

import build_standard  # noqa: E402
import export_etypes  # noqa: E402
import fetch_boundaries  # noqa: E402
import fetch_naturalearth  # noqa: E402
import fetch_geonames  # noqa: E402
import fetch_osm  # noqa: E402
import fetch_wikidata  # noqa: E402

if __name__ == "__main__":
    t0 = time.time()
    if "--skip-fetch" not in sys.argv:
        for step in (fetch_boundaries, fetch_naturalearth, fetch_geonames, fetch_osm, fetch_wikidata):
            print(f"\n=== {step.__name__} ===")
            try:
                step.main()
            except Exception:
                traceback.print_exc()
                print(f"!!! {step.__name__} failed - continuing with the other sources")
    print("\n=== build_standard ===")
    build_standard.main()
    print("\n=== export_etypes ===")
    export_etypes.main()
    print(f"\nDone in {time.time() - t0:.0f}s. Standard dataset: data/standard/  Metadata: docs/")
