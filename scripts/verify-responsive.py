"""Render the built base/PR snapshots locally (no deployment or tracker calls)."""
import argparse
import functools
import http.server
import json
import pathlib
import tempfile
import threading

from playwright.sync_api import sync_playwright

BASE = "Portfolio_Ojaas_H"
WIDTHS = [(1440, 900), (390, 844), (320, 700)]
SCREENS = {
    "blog/",
    "blog/coding-agent-pilot-scorecard/",
    "blog/auroc-vs-precision-at-k/",
    "blog/varierr-judge-disagreement/",
    "research/",
    "work/customer-intelligence/",
    "work/payments-ml/",
}


class QuietServer(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def routes(root):
    return sorted(
        file.relative_to(root).as_posix().removesuffix("index.html")
        for file in root.rglob("index.html")
        if 'http-equiv="refresh"' not in file.read_text()
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=pathlib.Path, required=True)
    parser.add_argument("--after", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            for version, source in [("before", args.before), ("after", args.after)]:
                directory = pathlib.Path(temp) / version
                directory.mkdir()
                (directory / BASE).symlink_to(source.resolve(), target_is_directory=True)
                handler = functools.partial(QuietServer, directory=str(directory))
                server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                origin = f"http://127.0.0.1:{server.server_port}/{BASE}/"
                try:
                    for width, height in WIDTHS:
                        page = browser.new_page(viewport={"width": width, "height": height},
                                                device_scale_factor=1, reduced_motion="reduce",
                                                color_scheme="light")
                        try:
                            for route in routes(source):
                                if version == "before" and route not in SCREENS:
                                    continue
                                response = page.goto(origin + route, wait_until="load")
                                page.evaluate("document.fonts.ready")
                                summary = page.evaluate("""() => ({
                                    width: document.documentElement.clientWidth,
                                    scrollWidth: document.documentElement.scrollWidth,
                                    h1: document.querySelectorAll('h1').length,
                                    nextLinks: document.querySelectorAll('.blog-next a').length,
                                    topics: document.querySelectorAll('.post-topics li,.article-topics li').length
                                })""")
                                assert response and response.ok, (version, width, route)
                                assert summary["h1"] == 1, (version, width, route, summary)
                                assert summary["scrollWidth"] <= summary["width"], (version, width, route, summary)
                                if version == "after" and route in SCREENS and route.startswith("blog/") and route != "blog/":
                                    assert summary["nextLinks"] == 3 and summary["topics"] >= 3, (route, summary)
                                if version == "after":
                                    for link in page.locator(".blog-next a").all():
                                        assert link.bounding_box()["height"] >= 44, (route, link.inner_text())
                                    hrefs = page.locator(".blog-next a").evaluate_all("(links) => links.map(a => a.href)")
                                    assert len(hrefs) == len(set(hrefs)) and page.url not in hrefs, (route, hrefs)
                                results.append({"version": version, "viewport": width,
                                                "route": route, **summary})
                                if route in SCREENS:
                                    name = route.strip("/").replace("/", "-") or "home"
                                    page.screenshot(path=str(args.output / f"{version}-{width}-{name}-top.png"))
                                    if page.locator(".blog-next").count():
                                        page.locator(".blog-next").scroll_into_view_if_needed()
                                        page.screenshot(path=str(args.output / f"{version}-{width}-{name}-next.png"))
                                if route in ("work/customer-intelligence/", "work/payments-ml/"):
                                    section = page.locator(".case-next")
                                    assert section.count() == 1, route
                                    links = section.locator("a")
                                    assert links.count() == (4 if version == "after" else 3), (version, route)
                                    section.scroll_into_view_if_needed()
                                    page.screenshot(path=str(args.output / f"{version}-{width}-{name}-links.png"))
                                    if version == "after" and width == 390:
                                        link = section.get_by_text("A worked example of choosing ranking metrics")
                                        link.click()
                                        assert page.url == origin + "blog/auroc-vs-precision-at-k/", page.url
                                        assert page.locator("h1").count() == 1
                                if version == "after" and width == 390 and route.startswith("blog/") and route != "blog/":
                                    # Verify actual mobile clicks, not only static hrefs.
                                    hrefs = page.locator(".blog-next a").evaluate_all("(links) => links.map(a => a.href)")
                                    for i, href in enumerate(hrefs):
                                        page.locator(".blog-next a").nth(i).click()
                                        assert page.url == href, (route, page.url, href)
                                        assert page.locator("h1").count() == 1
                                        page.goto(origin + route, wait_until="load")
                        finally:
                            page.close()
                finally:
                    server.shutdown()
                    server.server_close()
        finally:
            browser.close()
    (args.output / "checks.json").write_text(json.dumps(results, indent=2))
    print(f"PASS: {len(results)} baseline/PR route-viewport checks; screenshot and mobile link checks.")


if __name__ == "__main__":
    main()
