"""Exercise blog filters using the built base and proposed snapshots."""
import argparse, os
import functools
import http.server
import json
from pathlib import Path
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright, expect

BASE = "Portfolio_Ojaas_H"
VIEWPORTS = [(1440, 900), (390, 844), (320, 700)]


def serve(root):
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_port}/{BASE}/"


def assert_layout(page):
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    expect(page.locator("h1")).to_have_count(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
        for version, source in [("before", args.before), ("after", args.after)]:
            directory = Path(temp) / version
            directory.mkdir()
            (directory / BASE).symlink_to(source.resolve(), target_is_directory=True)
            server, origin = serve(directory)
            try:
                for width, height in VIEWPORTS:
                    context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1, reduced_motion="reduce", color_scheme="light")
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    assert page.goto(origin + "blog/").ok
                    page.evaluate("document.fonts.ready")
                    if version == "after":
                        expect(page.locator("[data-blog-filters]")).to_be_visible()
                        inventory = page.locator("[data-article]").evaluate_all("""nodes => nodes.map(node => ({topics: JSON.parse(node.dataset.topics), format: node.dataset.format, search: node.dataset.search.toLowerCase(), title: node.querySelector('h3').textContent.trim()}))""")
                        total = len(inventory)
                        ai_count = sum("ai-evaluation" in item["topics"] for item in inventory)
                        human_count = sum("human-review" in item["topics"] for item in inventory)
                        replay_count = sum("ai-evaluation" in item["topics"] and item["format"] == "Benchmark replay" for item in inventory)
                        search_count = sum("ai-evaluation" in item["topics"] and item["format"] == "Benchmark replay" and "varierr" in item["search"] for item in inventory)
                        assert total >= 4 and ai_count >= 2 and human_count >= 3 and replay_count >= 1 and search_count >= 1
                    assert_layout(page)
                    page.screenshot(path=str(args.output / f"{version}-{width}-blog.png"), full_page=True)
                    assert page.goto(origin + "blog/varierr-judge-disagreement/").ok
                    assert_layout(page)
                    page.screenshot(path=str(args.output / f"{version}-{width}-article.png"), full_page=False)
                    record = {"version": version, "viewport": width, "blog": "pass", "article": "pass"}
                    if version == "after":
                        page.get_by_role("navigation", name="Article topics and tags").get_by_role("link", name="AI evaluation", exact=True).click()
                        expect(page.locator("[data-blog-filters]")).to_be_visible()
                        expect(page.locator('[data-topic="ai-evaluation"]')).to_have_attribute("aria-pressed", "true")
                        expect(page.locator("[data-result-count]")).to_have_text(f"{ai_count} articles")
                        expect(page.locator("[data-article]:visible")).to_have_count(ai_count)
                        page.get_by_role("combobox", name="Article format").select_option("Benchmark replay")
                        expect(page.locator("[data-article]:visible")).to_have_count(replay_count)
                        expect(page.locator("[data-result-count]")).to_have_text(f"{replay_count} article" + ("s" if replay_count != 1 else ""))
                        page.get_by_role("searchbox", name="Search articles").fill("VariErr")
                        expect(page.locator("[data-article]:visible")).to_have_count(search_count)
                        page.reload()
                        expect(page.locator("[data-article]:visible")).to_have_count(search_count)
                        expect(page.get_by_role("searchbox", name="Search articles")).to_have_value("VariErr")
                        assert_layout(page)
                        page.screenshot(path=str(args.output / f"after-{width}-filtered.png"), full_page=True)
                        page.get_by_role("searchbox", name="Search articles").fill("thisshouldnotmatch")
                        expect(page.locator("[data-empty-results]")).to_be_visible()
                        expect(page.locator("[data-result-count]")).to_have_text("0 articles")
                        page.get_by_role("button", name="Clear filters").click()
                        expect(page.locator("[data-article]:visible")).to_have_count(total)
                        expect(page.get_by_role("searchbox", name="Search articles")).to_be_focused()
                        page.get_by_role("combobox", name="Sort articles").select_option("oldest")
                        expect(page.locator("[data-article]").first).to_contain_text(inventory[-1]["title"])
                        page.get_by_role("combobox", name="Sort articles").select_option("newest")
                        expect(page.locator("[data-article]").first).to_contain_text(inventory[0]["title"])
                        page.locator('[data-topic="human-review"]').focus()
                        page.keyboard.press("Enter")
                        expect(page.locator("[data-article]:visible")).to_have_count(human_count)
                        assert_layout(page)
                        for element in page.locator("[data-blog-filters] button:visible, [data-blog-filters] input, [data-blog-filters] select, .card-topics a:visible").all():
                            assert element.bounding_box()["height"] >= 44
                        assert not errors, errors
                        record.update({"filters": "pass", "format": "pass", "search": "pass", "empty": "pass", "sort": "pass", "reload": "pass", "keyboard": "pass", "touch-target-height": "pass"})
                    records.append(record)
                    context.close()
                if version == "after":
                    context = browser.new_context(java_script_enabled=False, viewport={"width":390,"height":844})
                    page = context.new_page()
                    assert page.goto(origin + "blog/").ok
                    expect(page.locator("[data-article]:visible")).to_have_count(total)
                    expect(page.locator("[data-blog-filters]")).to_be_hidden()
                    assert_layout(page)
                    context.close()
                    records.append({"version": "after", "javascript-disabled": f"all {total} articles visible"})
            finally:
                server.shutdown()
                server.server_close()
        browser.close()
    (args.output / "results.json").write_text(json.dumps(records, indent=2))
    print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
