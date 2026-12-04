#!/usr/bin/env python3
"""Read the full texts of the cited and citing works ranked most relevant (RELEVANCE.md), through the doser Pi.

Same route as pi_snapshots.py and ../fulltext/fetch_fulltexts.py: a headed Chrome (Playwright, under Xvfb) whose
traffic leaves through the doser Pi as a SOCKS5 proxy (../fulltext/pi_socks.sh, 127.0.0.1:1080), throttled to
400 kB/s; the pointer moves to each paper's PDF link and clicks it. The Pi's exit network is BYU's (AS6510), so
publisher pages answer with the library's subscriptions, which is how closed-access papers are read. Nothing is
installed or written on the Pi.

Unlike the earlier scripts, this browser does not hide that it is automated (no AutomationControlled switch), and
it never touches a bot check: if a page is still showing one after 25 s (ScienceDirect's Cloudflare "Are you a
robot?" page, for example), the paper is recorded as blocked and skipped.

Neither the PDFs nor their text are committed (the repo is public and most of these papers are not open access):
they go to OUT (default /tmp/kona2). manifest.json records the URL, bytes, sha256 and time of every one read.

Usage:  ../fulltext/pi_socks.sh && xvfb-run -a python pi_fulltexts_ranked.py [key ...]
"""
from __future__ import annotations

import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fulltext"))
from fetch_fulltexts import THROTTLE_BPS, PROXY, human_click, human_move, pdf_text, sha256  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].startswith("/") else Path("/tmp/kona2")
MANIFEST = HERE / "manifest.json"

# key: DOI or landing URL. The order is the reading priority (RELEVANCE.md).
PAPERS = {
    "elkassem_rwth_jddst_record": "https://publications.rwth-aachen.de/record/796125",
    "elkassem_rwth_liw_record": "https://publications.rwth-aachen.de/record/815672",
    "elkassem_rwth_search": "https://publications.rwth-aachen.de/search?p=El%20Kassem%20auger&ln=en",
    "elkassem_rwth_rec772119": "https://publications.rwth-aachen.de/record/772119",
    "elkassem_rwth_rec792092": "https://publications.rwth-aachen.de/record/792092",
    "elkassem_rwth_rec814145": "https://publications.rwth-aachen.de/record/814145",
    "elkassem2020_jddst_multivariate": "10.1016/j.jddst.2020.101950",
    "elkassem2018_pamm_auger_dosing": "10.1002/pamm.201800261",
    "roessler2019_ambiguous_parameters": "10.1016/j.powtec.2018.11.034",
    "roessler2019_cohesive_aor": "10.1016/j.partic.2018.08.005",
    "owen2009_screw_conveyor_dem": "10.1016/j.powtec.2009.03.012",
    "roberts1999_screw_volumetric": "10.1016/s0032-5910(99)00039-x",
    "elkassem2021_vertical_liw_feeder": "10.1080/10837450.2021.1901915",
    "fernandez2011_screw_drawdown": "10.1016/j.ces.2011.07.043",
    "lommen2014_stiffness_speedup": "10.1016/j.partic.2013.03.006",
    "westbrink2020_morl_calibration": "10.1016/j.powtec.2020.10.067",
    "diazmunoz2026_polyhedral_calibration": "10.1016/j.partic.2026.07.019",
    "zhou2002_aor_coarse_spheres": "10.1016/s0032-5910(01)00520-4",
    "coetzee2017_calibration_review": "10.1016/j.powtec.2017.01.015",
    "lumay2012_flowing_properties": "10.1016/j.powtec.2012.02.015",
    "guo2025_vertical_fine_screw": "10.54097/wvbec931",
    "lumay2012_orbi_preprint": "https://orbi.uliege.be/handle/2268/119083",
    "marigo2015_kona_calibration_comments": "10.14356/kona.2015016",
    "shimizu2001_screw_conveyor_dem": "10.1061/(asce)0733-9399(2001)127:9(864)",
    "yan2015_dem_inputs_statistics": "10.1007/s40571-015-0056-5",
    "owen2010_screw_conveyor_experiments": "10.1504/pcfd.2010.035366",
    "cleary2007_screw_feeder_model": "10.1504/pcfd.2007.013005",
    "sementsov2024_sieve_dispenser": "10.1063/5.0255757",
    "johnstone2010_thesis_edinburgh": "https://era.ed.ac.uk/handle/1842/4655",
}
BOT_CHECK = ("are you a robot", "just a moment", "verify you are human", "verifying you are human", "checking your browser",
             "fast-challenge")


def open_browser(pw):
    """Headed Chrome through the Pi, throttled; automation is not hidden."""
    browser = pw.chromium.launch(channel="chrome", headless=False, proxy={"server": PROXY}, args=["--window-size=1366,900"])
    ctx = browser.new_context(viewport={"width": 1366, "height": 860}, accept_downloads=True, locale="en-US",
                              timezone_id="America/Denver")
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 40,
                                                   "downloadThroughput": THROTTLE_BPS, "uploadThroughput": 100_000})
    return browser, ctx, page


def bot_check_showing(page) -> bool:
    try:
        text = (page.title() + " " + page.locator("body").inner_text(timeout=5000)[:3000]).lower()
        html = page.content()[:4000].lower()
    except Exception:  # noqa: BLE001
        return False
    return any(k in text or k in html for k in BOT_CHECK)


def wait_out_bot_check(page, limit: float = 25.0) -> None:
    """Wait (without touching anything) for an interstitial to clear by itself; raise if it doesn't."""
    t0 = time.time()
    while bot_check_showing(page):
        if time.time() - t0 > limit:
            raise RuntimeError("blocked by the publisher's bot check (left alone, not bypassed)")
        page.wait_for_timeout(2500)

# PDF links, by publisher; the first one present and visible is clicked
PDF_SELECTORS = [
    "a[href*='/files/'][href$='.pdf']",  # RWTH Publications (Invenio)
    "a[href*='/bitstream/'][href*='.pdf']", "a[href*='/bitstreams/'][href*='/download']",  # DSpace (Edinburgh ERA)
    "a[aria-label^='View PDF']", "a.link-button-primary[href*='pdfft']", "a[href*='/pdfft?']",  # ScienceDirect
    "a[href*='/doi/pdfdirect/']", "a[href*='/doi/pdf/']", "a.pdf-download", "a[href*='/doi/epdf/']",  # Wiley, T&F
    "a[data-article-pdf='true']", "a.c-pdf-download__link", "a[href*='/content/pdf/']",  # Springer
    "a.obj_galley_link.pdf", "a.obj_galley_link", "a[href*='/download/']",  # OJS
    "a:has-text('View PDF')", "a:has-text('Download PDF')", "a:has-text('PDF')",
]
# article body as HTML, for when the PDF can't be taken (ScienceDirect shows the full text to subscribers)
BODY_SELECTORS = ["#body", "div.Body", "section.article-section__full", "div.hlFld-Fulltext", "article", "main"]


def stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def dismiss_cookies(page) -> None:
    for label in ("Reject optional cookies", "Reject all", "Reject All", "Only necessary", "Decline", "Accept all cookies",
                  "Accept"):
        loc = page.locator(f"button:has-text('{label}')").first
        try:
            if loc.count() and loc.is_visible():
                human_click(page, loc)
                time.sleep(1.0)
                return
        except Exception:  # noqa: BLE001
            continue


def grab_pdf(page, ctx) -> dict:
    """Click the first visible PDF link; take the PDF bytes from the navigation it starts (as fetch_fulltexts.py)."""
    link = None
    for sel in PDF_SELECTORS:
        loc = page.locator(sel).first
        try:
            if loc.count() and loc.is_visible():
                link = loc
                break
        except Exception:  # noqa: BLE001
            continue
    if link is None:
        raise RuntimeError("no visible PDF link")
    href = link.get_attribute("href") or ""
    captured: dict = {}

    def on_route(route):
        req = route.request
        if not req.is_navigation_request() or "data" in captured:
            route.continue_()
            return
        try:
            r = route.fetch(timeout=120000)
            body = r.body()
            if body.startswith(b"%PDF"):
                captured["data"], captured["url"] = body, req.url
            route.fulfill(response=r, body=body)
        except Exception as exc:  # noqa: BLE001
            captured["err"] = repr(exc)[:200]
            try:
                route.continue_()
            except Exception:  # noqa: BLE001
                pass

    ctx.route("**/*", on_route)
    tab = None
    try:
        with ctx.expect_page(timeout=8000) as newp:
            human_click(page, link)
        tab = newp.value
        tab.wait_for_load_state("domcontentloaded", timeout=120000)
    except Exception:  # noqa: BLE001 - same tab, or a download
        pass
    t0 = time.time()
    while "data" not in captured and time.time() - t0 < 60:
        page.wait_for_timeout(500)
    ctx.unroute("**/*", on_route)
    if "data" not in captured and href and not href.startswith("javascript"):
        r = ctx.request.get(urljoin(page.url, href), timeout=120000)
        if r.ok and r.body().startswith(b"%PDF") and len(r.body()) < 30_000_000:
            captured.update(data=r.body(), url=urljoin(page.url, href), via="same-context request for the clicked link")
    if tab is not None:
        try:
            tab.close()
        except Exception:  # noqa: BLE001
            pass
    data = captured.get("data", b"")
    if not data.startswith(b"%PDF"):
        raise RuntimeError(f"no PDF captured ({captured.get('err', '')})")
    return dict(kind="pdf", url=captured["url"], data=data, via=captured.get("via", "PDF taken from the navigation the click started"))


def grab_html(page) -> dict:
    for sel in BODY_SELECTORS:
        loc = page.locator(sel).first
        try:
            if loc.count():
                text = loc.inner_text(timeout=30000)
                if len(text) > 15000:
                    return dict(kind="html", url=page.url, data=text.encode(), via=f"article body ({sel}) read from the page")
        except Exception:  # noqa: BLE001
            continue
    raise RuntimeError("no full-text body on the page")


def main(keys: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    (OUT / "pdf").mkdir(parents=True, exist_ok=True)
    (OUT / "shots").mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    with sync_playwright() as pw:
        browser, ctx, page = open_browser(pw)
        for key, doi in PAPERS.items():
            if keys and key not in keys:
                continue
            t0 = time.time()
            landing = doi if doi.startswith("http") else f"https://doi.org/{doi}"
            try:
                page.goto(landing, wait_until="domcontentloaded", timeout=120000)
                time.sleep(random.uniform(3.0, 5.0))
                wait_out_bot_check(page)
                dismiss_cookies(page)
                human_move(page, random.uniform(300, 900), random.uniform(200, 600))
                page.mouse.wheel(0, random.randint(200, 500))
                time.sleep(random.uniform(1.0, 2.0))
                page.screenshot(path=str(OUT / "shots" / f"{key}_landing.png"))
                if "rwth" in key:  # repository record or search page: keep its text (what files and theses it lists)
                    (OUT / "pdf" / f"{key}.page.txt").write_text(page.locator("body").inner_text(timeout=30000))
                    hrefs = page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
                    (OUT / "pdf" / f"{key}.links.txt").write_text("\n".join(h for h in hrefs if "record" in h or ".pdf" in h))
                html = None
                try:
                    html = grab_html(page)
                except Exception:  # noqa: BLE001
                    pass
                try:
                    res = grab_pdf(page, ctx)
                    text = pdf_text(res["data"])
                    (OUT / "pdf" / f"{key}.pdf").write_bytes(res["data"])
                except Exception as exc:  # noqa: BLE001
                    if html is None:
                        raise
                    print(f"  {key}: no PDF ({type(exc).__name__}: {str(exc)[:80]}); keeping the HTML body", flush=True)
                    res, text = html, html["data"].decode()
                (OUT / "pdf" / f"{key}.txt").write_text(text)
                manifest[key] = dict(doi=doi, landing=landing, url=res["url"], kind=res["kind"], bytes=len(res["data"]),
                                     sha256=sha256(res["data"]), text_chars=len(text), via=res["via"],
                                     route="headed Chrome (Playwright, Xvfb) through the doser Pi as SOCKS5 (BYU network), 400 kB/s",
                                     retrieved_utc=stamp(), seconds=round(time.time() - t0, 1), ok=True,
                                     committed="no (notes only, in RELEVANCE.md)")
                print(f"{key}: ok {res['kind']} {len(res['data'])} B, {len(text)} chars, {time.time() - t0:.0f} s", flush=True)
            except Exception as exc:  # noqa: BLE001
                manifest[key] = dict(doi=doi, landing=landing, ok=False, error=f"{type(exc).__name__}: {exc}"[:300],
                                     retrieved_utc=stamp())
                print(f"{key}: FAILED {type(exc).__name__}: {str(exc)[:200]} (at {page.url[:80]})", flush=True)
                try:
                    page.screenshot(path=str(OUT / "shots" / f"{key}_failed.png"))
                except Exception:  # noqa: BLE001
                    pass
            MANIFEST.write_text(json.dumps(manifest, indent=1) + "\n")
            time.sleep(random.uniform(2.0, 4.0))
        browser.close()


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("/")])
