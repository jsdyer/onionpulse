"""Check the historical event, its attribution and chart controls in Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
from threading import Thread
from playwright.sync_api import sync_playwright


def main():
    directory = Path(__file__).resolve().parents[1] / "dist"
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=directory))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as play:
            browser = play.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE_PATH"), channel="chrome")
            page = browser.new_page(viewport={"width": 390, "height": 844})
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            page.locator("#plot").wait_for()
            assert page.locator("#metric").bounding_box()["y"] < 844
            assert page.locator("#range-summary").bounding_box()["y"] < 844
            assert "Canada" in page.locator("#chart-scope").inner_text()
            page.locator('[data-event="ca"]').click()
            page.locator("#counting-note").wait_for()
            page.wait_for_function("document.querySelector('#inspect-date').textContent === '2026-10-29'")
            assert "Canada" in page.locator("#inspect-values").inner_text()
            assert "2026-10-29" in page.locator("#range-summary").inner_text()
            assert "userstats-relay-country" in page.locator("#chart-source").get_attribute("href")
            page.locator("#metric").select_option("size")
            page.locator("#counting-note").wait_for(state="hidden")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            for metric in ["small","medium","large","timeouts","failures"]:
                page.select_option("#metric",metric)
                if metric=="medium": page.locator("#changes button").first.click()
                assert "matched measurement services" in page.inner_text("#inspect-values")
                assert "torperf" in page.get_attribute("#chart-source","href")
            with page.expect_download() as download:
                page.click("#download")
            assert "matched_services" in download.value.path().read_text().splitlines()[0]
            page.goto(f"http://127.0.0.1:{server.server_port}/countries/?metric=bridge&order=rise")
            page.wait_for_selector("#ranked article")
            page.select_option("#order","level")
            page.fill("#find","Canada")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.reload()
            page.locator("#ranked article>a").first.click()
            page.wait_for_selector("#plot")
            assert "Canada" in page.inner_text("#chart-scope")
            assert page.input_value("#metric")=="bridge"
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
