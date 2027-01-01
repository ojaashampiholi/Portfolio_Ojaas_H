"""Render the built base/PR snapshots locally (no deployment or tracker calls)."""
import argparse
import functools
import http.server
import json
import os
from urllib.parse import urlparse, parse_qs
import pathlib
import tempfile
import threading

from playwright.sync_api import sync_playwright

BASE = "Portfolio_Ojaas_H"
WIDTHS = [(1920, 1080), (1440, 900), (390, 844), (320, 700)]
SCREENS = {
    "",
    "about/",
    "work/",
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


CONTACT_SUBJECTS = {
    "Discuss leadership": "Industry: Applied ML or Data Science leadership",
    "Discuss research": "Research: PhD supervision or AI evaluation collaboration",
    "Discuss speaking": "Speaking invitation",
    "Discuss teaching": "Teaching or workshop invitation",
    "Discuss mentoring": "Technical mentoring enquiry",
}

def inside_first_view(locator, width, height):
    box = locator.bounding_box()
    return bool(box and box["width"] > 0 and box["height"] >= 44
                and box["x"] >= -1 and box["y"] >= -1
                and box["x"] + box["width"] <= width + 1
                and box["y"] + box["height"] <= height + 1)

def valid_subject(link, expected):
    href = urlparse(link.get_attribute("href"))
    assert href.scheme == "mailto" and href.path == "ojaas2013@gmail.com", href
    assert parse_qs(href.query).get("subject") == [expected], href
    assert link.bounding_box()["height"] >= 44, (expected, link.bounding_box())

def verify_contact(page, route, origin, width, height, output):
    """No mail is sent: validate actual link targets, and navigate only within local snapshot."""
    header = page.locator(".header-contact")
    assert header.count() == 1 and inside_first_view(header, width, height), (route, width, "contact first view")
    assert header.get_attribute("href") == f"/{BASE}/about/#contact-title"
    assert page.locator(".header nav a").count() == 5, (route, width)
    for link in page.locator(".header nav a").all():
        assert inside_first_view(link, width, height), (route, width, link.inner_text())
    if route == "":
        for purpose, label, dest in [("industry", "Discuss leadership", "work/#industry"), ("research", "Discuss research", "research/")]:
            # On desktop use the path cards; the compact mobile actions appear before the cards.
            parent = page.locator(f"#{purpose}") if width > 680 else page.locator(".jump-path").filter(has_text=label)
            contact = parent.get_by_role("link", name=label, exact=True)
            valid_subject(contact, CONTACT_SUBJECTS[label])
            assert inside_first_view(contact, width, height), (width, label, contact.bounding_box())
            primary = parent.locator(".path-primary" if width > 680 else ".jump-primary")
            assert inside_first_view(primary, width, height), (width, purpose, primary.bounding_box())
            primary.click()
            assert page.url == origin + dest, (page.url, origin + dest)
            target = page.get_by_role("link", name=label if purpose == "industry" else "Discuss PhD supervision or collaboration", exact=True).first
            valid_subject(target, CONTACT_SUBJECTS[label])
            page.goto(origin, wait_until="load")
            page.evaluate("document.fonts.ready")
        # Keyboard traverse the header to verify the visible contact link participates in the order.
        tab_names = []
        for _ in range(9):
            page.keyboard.press("Tab")
            tab_names.append(page.evaluate("document.activeElement.textContent.trim()"))
        assert any("Contact" in x for x in tab_names), (width, tab_names)
        page.goto(origin, wait_until="load")
        page.evaluate("document.fonts.ready")
        page.locator(".header-contact").click()
        assert page.url == origin + "about/#contact-title", page.url
        assert page.locator("#contact-title").is_visible()
    elif route == "about/":
        page.locator(".header-contact").click()
        assert page.url == origin + "about/#contact-title", page.url
    else:
        return
    # All six purpose routes, including signed-out LinkedIn URL. Do not launch mail/DM.
    listing = page.locator(".contact-purposes")
    assert listing.locator("li").count() == 6
    for label, subject in CONTACT_SUBJECTS.items():
        valid_subject(listing.get_by_role("link", name=label, exact=False), subject)
    linkedin = listing.get_by_role("link", name="Connect on LinkedIn", exact=False)
    assert linkedin.get_attribute("href") == "https://www.linkedin.com/in/ojaashampiholi/"
    assert linkedin.bounding_box()["height"] >= 44
    page.locator("#contact-title").scroll_into_view_if_needed()
    page.screenshot(path=str(output / f"after-{width}-contact-top.png"))
    if width <= 680:
        listing.locator("li").last.scroll_into_view_if_needed()
        page.screenshot(path=str(output / f"after-{width}-contact-bottom.png"))
    page.goto(origin + route, wait_until="load")
    page.evaluate("document.fonts.ready")


def verify_evidence(page, version, route, origin, width, height, output):
    selectors = {
        "": ("#speaking-teaching", ".speaking-link"),
        "about/": ("#what-drives-me", ".timeline"),
        "work/": (".industry-proof", ".industry-cases"),
        "research/": (".research-map", "#research-brief"),
    }
    if route not in selectors:
        return
    after, before = selectors[route]
    section = page.locator(after if version == "after" or page.locator(after).count() else before).first
    assert section.count() == 1, (version, route)
    section.scroll_into_view_if_needed()
    name = route.strip("/") or "home"
    page.screenshot(path=str(output / f"{version}-{width}-{name}-evidence.png"))
    section.screenshot(path=str(output / f"{version}-{width}-{name}-evidence-section.png"))
    page.goto(origin + route, wait_until="load")
    page.evaluate("document.fonts.ready")
    if version != "after":
        return
    if route == "":
        invitation = page.locator(".hero-invitation a")
        assert inside_first_view(invitation, width, height), (width, "speaking navigation not first view")
        invitation.click()
        assert page.url == origin + "#speaking-teaching"
        section = page.locator("#speaking-teaching")
        assert section.locator("article").count() == 2
        valid_subject(section.get_by_role("link", name="Discuss a conference or speaking invitation"), CONTACT_SUBJECTS["Discuss speaking"])
        valid_subject(section.get_by_role("link", name="Discuss teaching or a workshop"), CONTACT_SUBJECTS["Discuss teaching"])
        valid_subject(section.get_by_role("link", name="Discuss technical mentoring"), CONTACT_SUBJECTS["Discuss mentoring"])
        assert "25 professionals" in section.inner_text()
        assert page.locator(".selected-writing.compact article").count() == 3
        selected = page.locator(".selected-writing.compact")
        selected.screenshot(path=str(output / f"after-{width}-home-selected-writing.png"))
        targets = [
            ("Read the evidence behind the topic", "blog/varierr-judge-disagreement/"),
            ("Another topic: what to ship when a simpler baseline wins", "work/customer-intelligence/#retailer-segmentation"),
            ("Explore teaching and mentorship experience", "work/#people-leadership"),
            ("More speaking topics and a short bio", "about/#speaking-title"),
        ]
        for label, href in targets:
            section.get_by_role("link", name=label, exact=False).click()
            assert page.url == origin + href, (label, page.url)
            page.goto(origin + route, wait_until="load")
            page.evaluate("document.fonts.ready")
    elif route == "about/":
        assert page.locator(".about-values article").count() == 3
        assert page.locator(".about-interests article").count() == 2
        for fragment in ["what-drives-me", "outside-work", "contact-title"]:
            page.locator(f'.about-links a[href="#{fragment}"]').click()
            assert page.url == origin + "about/#" + fragment
        page.locator(".about-values a").first.click()
        assert page.url == origin + "work/customer-intelligence/#retailer-segmentation"
    elif route == "work/":
        assert page.locator(".industry-proof article").count() == 2
        assert page.locator(".industry-proof dt").all_text_contents() == ["Problem", "My role", "Evidence"] * 2
        assert page.locator(".industry-proof .scope-note").count() == 2
        assert "0.92" in page.locator(".industry-proof").inner_text()
        page.get_by_role("link", name="Read the payment ranking case", exact=True).click()
        assert page.url == origin + "work/payments-ml/"
        valid_subject(page.get_by_role("link", name="Discuss applied ML leadership", exact=True), CONTACT_SUBJECTS["Discuss leadership"])
    elif route == "research/":
        assert page.locator(".research-map a").count() == 3
        for fragment in ["research-brief", "proposed-study", "current-work"]:
            page.locator(f'.research-map a[href="#{fragment}"]').click()
            assert page.url == origin + "research/#" + fragment
            assert page.locator(f"#{fragment}").count() == 1
        assert page.locator(".replay-counts dd").all_text_contents() == ["36", "29", "27"]
    page.goto(origin + route, wait_until="load")
    page.evaluate("document.fonts.ready")


def archive_rows(page):
    return page.locator("[data-archive-row]").evaluate_all("""rows=>rows.map(r=>({
      id:r.dataset.id, href:r.querySelector('.archive-title').getAttribute('href'),
      title:r.querySelector('.archive-title').textContent.trim(),
      source:r.dataset.source, format:r.dataset.format, published:r.dataset.published,
      topics:JSON.parse(r.dataset.topics), membersOnly:!!r.querySelector('.access-badge')
    }))""")


def verify_archive_inventory(page, inventory):
    actual = archive_rows(page)
    assert len({r["id"] for r in actual}) == len(actual), "duplicate archive ID"
    assert len({r["href"] for r in actual}) == len(actual), "duplicate archive URL"
    assert actual == inventory, "archive rows or metadata differ from source inventory"
    assert all(r["source"] in ("Portfolio blog", "Medium", "LinkedIn") for r in actual)
    return actual


def assert_visible_inventory(page, expected):
    actual = page.locator("[data-archive-row]:visible").evaluate_all("rows=>rows.map(r=>r.dataset.id)")
    assert len(actual) == len(set(actual)) and set(actual) == {r["id"] for r in expected}, (actual,expected)


def verify_archive(page, origin, width, output, baseline_ids, inventory, removals):
    rows=page.locator("[data-archive-row]")
    actual = verify_archive_inventory(page, inventory)
    missing = set(baseline_ids) - {r["id"] for r in inventory}
    assert missing <= removals, ("Previously published archive identity disappeared; review removal explicitly", sorted(missing-removals))
    expected_links = {r["href"] for r in inventory}
    assert_visible_inventory(page, inventory)
    assert page.locator("[data-archive-filters]").is_visible()
    ids=rows.evaluate_all("(rows)=>rows.map(r=>r.dataset.id)")
    assert len(set(ids))==len(ids)
    assert all(rows.evaluate_all("(rows)=>rows.map(r=>JSON.parse(r.dataset.topics).length>0)"))
    panel=page.locator("[data-archive-filters]")
    for control in panel.locator("button:visible,select:visible,input:visible").all():
        assert control.bounding_box()["height"]>=44,(width,control.bounding_box())
    panel.locator("[data-topic=ai-evaluation]").click()
    panel.locator("[data-source]").select_option("LinkedIn")
    panel.locator("[data-format]").select_option("Short post")
    expected=[r for r in inventory if 'ai-evaluation' in r["topics"] and r["source"]=='LinkedIn' and r["format"]=='Short post']
    assert expected
    assert_visible_inventory(page, expected)
    assert "topic=ai-evaluation" in page.url and "LinkedIn" in page.url
    page.screenshot(path=str(output/f"after-{width}-archive-combined.png"))
    page.reload(wait_until="load");assert_visible_inventory(page, expected)
    panel.locator("[data-format]").select_option("")
    page.go_back();page.wait_for_function("document.querySelector('[data-archive-filters] [data-format]').value === 'Short post'")
    panel.locator("[data-clear]").click()
    panel.locator("[data-source]").select_option("Medium");panel.locator("[data-format]").select_option("Essay")
    medium = [r for r in inventory if r["source"]=="Medium" and r["format"]=="Essay"]
    assert_visible_inventory(page, medium)
    assert page.locator("[data-archive-row]:visible .access-badge").count()==sum(r["membersOnly"] for r in medium)
    panel.locator("[data-search]").fill("zzzz-no-such-technical-article")
    assert page.locator("[data-archive-row]:visible").count()==0 and page.locator("[data-empty-results]").is_visible()
    page.screenshot(path=str(output/f"after-{width}-archive-empty.png"))
    panel.locator("[data-clear]").click()
    assert_visible_inventory(page, inventory)
    row_topic=page.locator("[data-topic-link]:visible").first
    topic_value=row_topic.get_attribute("data-topic-link");row_topic.click()
    assert page.locator(f"[data-archive-filters] [data-topic='{topic_value}']").get_attribute("aria-pressed")=="true"
    assert_visible_inventory(page, [r for r in inventory if topic_value in r["topics"]])
    panel.locator("[data-clear]").click()
    panel.locator("[data-sort]").select_option("oldest")
    dates=page.locator("[data-archive-row]:visible").evaluate_all("rows=>rows.map(r=>Date.parse(r.dataset.published))")
    assert dates==sorted(dates)
    page.goto(origin+"writing/archive/?topic=ranking-systems&source=Portfolio+blog",wait_until="load")
    expected = [r for r in inventory if r["source"]=="Portfolio blog" and "ranking-systems" in r["topics"]]
    assert expected
    assert_visible_inventory(page, expected)
    page.goto(origin+"writing/archive/",wait_until="load")
    return len(expected_links)


def verify_writing_page(page, inventory):
    def links(selector):
        return page.locator(selector).evaluate_all("links=>links.map(a=>({href:a.getAttribute('href'),title:a.textContent.trim()}))")
    assert links("#professional .writing-rows li > a") == inventory["recentTechnical"], "Recent technical writing is out of date"
    for source, expected in inventory["beyond"].items():
        selector = f'[data-beyond-source="{source}"]'
        assert page.locator(selector).count() == 1, source
        assert links(selector+" [data-beyond-entry]") == expected, (source,"Beyond Tech display differs from source records")
    technical_hrefs = {r["href"] for r in inventory["technical"]}
    assert not technical_hrefs.intersection(r["href"] for entries in inventory["beyond"].values() for r in entries)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=pathlib.Path, required=True)
    parser.add_argument("--after", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    parser.add_argument("--width",type=int,choices=[w for w,_ in WIDTHS],help="Run one viewport; default verifies every viewport.")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    baseline_archive = {}
    writing_inventory = json.loads((args.after/"writing/inventory.json").read_text())
    inventory = writing_inventory["technical"]
    removals = {r["id"] for r in writing_inventory["removals"]}
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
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
                    for width, height in (pair for pair in WIDTHS if args.width is None or pair[0]==args.width):
                        page = browser.new_page(viewport={"width": width, "height": height},
                                                device_scale_factor=1, reduced_motion="reduce",
                                                color_scheme="light")
                        try:
                            for route in routes(source):

                                response = page.goto(origin + route, wait_until="load")
                                page.evaluate("document.fonts.ready")
                                summary = page.evaluate("""() => ({
                                    width: document.documentElement.clientWidth,
                                    scrollWidth: document.documentElement.scrollWidth,
                                    h1: document.querySelectorAll('h1').length,
                                    nextLinks: document.querySelectorAll('.blog-next a').length,
                                    topics: document.querySelectorAll('.post-topics a,.card-topics a').length
                                })""")
                                assert response and response.ok, (version, width, route)
                                assert summary["h1"] == 1, (version, width, route, summary)
                                assert summary["scrollWidth"] <= summary["width"], (version, width, route, summary)
                                if route=="writing/" and version=="after":
                                    verify_writing_page(page, writing_inventory)
                                if route=="writing/archive/" and version=="before":
                                    baseline_archive[width]=[r["id"] for r in archive_rows(page)]
                                if route=="writing/archive/" and version=="after":
                                    summary["archiveRows"]=verify_archive(page,origin,width,args.output,baseline_archive[width],inventory,removals)
                                    nojs=browser.new_page(viewport={"width":width,"height":height},java_script_enabled=False)
                                    try:
                                        nojs.goto(origin+route,wait_until="load")
                                        verify_archive_inventory(nojs, inventory)
                                        assert_visible_inventory(nojs, inventory)
                                        assert not nojs.locator("[data-archive-filters]").is_visible()
                                    finally:nojs.close()
                                if version=="after" and width>=1440:
                                    wrap=page.locator("main .wrap").first
                                    assert wrap.count()==1 and wrap.bounding_box()["width"]>=min(width,1720)-1,(width,route,wrap.bounding_box())
                                    if route.startswith("blog/") and route!="blog/":
                                        rail=page.locator(".article-toc") if width>=1360 else page.locator(".article-rail")
                                        assert rail.is_visible() and rail.evaluate("el=>getComputedStyle(el).position")=="sticky"
                                        if width>=1360:assert page.locator(".article-related").is_visible() and page.locator(".article-related").evaluate("el=>getComputedStyle(el).position")=="sticky"
                                        article=page.locator(".blog-reading").bounding_box()
                                        assert article["width"]<width*.72,(width,route,article)
                                        rail.screenshot(path=str(args.output/f"after-{width}-{route.strip('/').replace('/','-')}-rail.png"))
                                    if route.startswith("work/") and route!="work/":
                                        assert page.locator(".case-context").evaluate("el=>getComputedStyle(el).position")=="sticky"
                                        assert all(link.bounding_box()["height"]>=44 for link in page.locator(".case-toc a").all())
                                if version == "after":
                                    verify_contact(page, route, origin, width, height, args.output)
                                    summary["contactHeader"] = True
                                verify_evidence(page, version, route, origin, width, height, args.output)
                                if version == "after" and route in ("","about/","work/","research/"):
                                    summary["evidenceJourneys"] = True
                                if version == "after" and route in SCREENS and route.startswith("blog/") and route != "blog/":
                                    assert summary["nextLinks"] == 3 and summary["topics"] >= 3, (route, summary)
                                if version == "after":
                                    for link in page.locator(".blog-next a").all():
                                        assert link.bounding_box()["height"] >= 44, (route, link.inner_text())
                                    hrefs = page.locator(".blog-next a").evaluate_all("(links) => links.map(a => a.href)")
                                    assert len(hrefs) == len(set(hrefs)) and page.url not in hrefs, (route, hrefs)
                                results.append({"version": version, "viewport": width,
                                                "route": route, **summary})
                                name = route.strip("/").replace("/", "-") or "home"
                                page.screenshot(path=str(args.output / f"{version}-{width}-{name}-top.png"))
                                if route == "writing/":
                                    beyond = page.locator("#other-writing")
                                    assert beyond.is_visible()
                                    beyond.screenshot(path=str(args.output / f"{version}-{width}-writing-beyond-tech.png"))
                                    if version == "after":
                                        for link in beyond.locator("[data-beyond-entry]").all():
                                            assert link.is_visible() and link.bounding_box()["height"] >= 44
                                if route == "about/" and version == "before":
                                    page.locator("#contact-title").scroll_into_view_if_needed()
                                    page.screenshot(path=str(args.output / f"before-{width}-contact-top.png"))
                                if page.locator(".blog-next").count():
                                    page.locator(".blog-next").scroll_into_view_if_needed()
                                    page.screenshot(path=str(args.output / f"{version}-{width}-{name}-next.png"))
                                if route in ("work/customer-intelligence/", "work/payments-ml/"):
                                    section = page.locator(".case-next")
                                    assert section.count() == 1, route
                                    links = section.locator("a")
                                    assert (links.count() >= 3 if version == "before" else links.count() == 5), (version, route)
                                    section.scroll_into_view_if_needed()
                                    page.screenshot(path=str(args.output / f"{version}-{width}-{name}-links.png"))
                                    if version == "after" and width == 390:
                                        link = section.get_by_text("A worked example of choosing ranking metrics")
                                        link.click()
                                        page.wait_for_url(origin + "blog/auroc-vs-precision-at-k/",wait_until="load")
                                        page.locator("h1").wait_for(state="visible")
                                        assert page.locator("h1").count() == 1
                                if version == "after" and width == 390 and route.startswith("blog/") and route != "blog/":
                                    # Verify actual mobile clicks, not only static hrefs.
                                    hrefs = page.locator(".blog-next a").evaluate_all("(links) => links.map(a => a.href)")
                                    for i, href in enumerate(hrefs):
                                        page.locator(".blog-next a").nth(i).click()
                                        page.wait_for_url(href,wait_until="load")
                                        page.locator("h1").wait_for(state="visible")
                                        assert page.locator("h1").count() == 1
                                        page.goto(origin + route, wait_until="load")
                            # Utility templates: 404 and legacy redirect, checked separately.
                            page.goto(origin+"404.html",wait_until="load")
                            assert page.locator("h1").count()==1 and page.evaluate("document.documentElement.scrollWidth")<=width
                            page.screenshot(path=str(args.output/f"{version}-{width}-404-top.png"))
                            page.goto(origin+"research/varierr-judge-disagreement/",wait_until="load")
                            page.wait_for_url(origin+"blog/varierr-judge-disagreement/")
                            assert page.locator("h1").count()==1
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
