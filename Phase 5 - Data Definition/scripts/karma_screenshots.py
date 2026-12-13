"""Team 4 - Phase 5: screenshots of the Karma web UI (for the report).

Opens Karma (http://localhost:8080) in Microsoft Edge through Playwright, imports a Karma input CSV with the
UI's own dialogs, applies its stored model ("Apply Selected Model", see karma_mapping.py) and saves a
screenshot of the semantic model and the data table.
Usage: python karma_screenshots.py [EType ...]
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

P5 = Path(__file__).resolve().parents[1]
KIN = P5 / "Team4_Phase5_KG" / "karma_input"
OUT = P5 / "screenshots"
DEFAULT = ["Hotel_GID-19355", "TouristAttraction_OSM-tourism-attraction", "RouteStop_GID-5446", "ActivityOffer_KGE25-4-0002"]


def shot(page, etype):
    page.goto("http://localhost:8080/")
    page.wait_for_selector("#fileupload input[type=file]", state="attached", timeout=60000)
    page.wait_for_timeout(2000)
    page.set_input_files("#fileupload input[type=file]", str(KIN / f"{etype}.csv"))
    page.click("#btnSaveFormat", timeout=30000)
    page.click("#btnSaveOptions", timeout=60000)
    page.wait_for_selector("#showExistingModelDialog #modelsList td", timeout=60000)
    page.locator("#showExistingModelDialog #modelsList td", has_text=etype).filter(
        has=page.locator(f"span:text-is('{etype}')")).first.click()
    page.click("#btnApplySelected")
    page.wait_for_timeout(8000)
    page.screenshot(path=str(OUT / f"karma_{etype.split('_')[0]}.png"), full_page=False)
    print("saved", OUT / f"karma_{etype.split('_')[0]}.png")


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge", headless=True)
        page = b.new_page(viewport={"width": int(__import__("os").environ.get("KARMA_W", 2700)), "height": 1250})
        for et in (sys.argv[1:] or DEFAULT):
            shot(page, et)
        b.close()


if __name__ == "__main__":
    main()
