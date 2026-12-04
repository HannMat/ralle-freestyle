"""Abnahme der Ralle-Freestyle-Seite: Scroll-Film, Reduced Motion, keine Fremd-Hosts."""
import os
import sys
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from serve import make_server  # noqa: E402

FILMS = 3


def chromium_path():
    """Playwright erwartet Build 1248, installiert sind 1223/1228 — das vorhandene nehmen."""
    env = os.environ.get("CHROMIUM_PATH")
    if env:
        return env
    candidates = sorted((Path.home() / ".cache/ms-playwright").glob("chromium-*/chrome-linux*/chrome"))
    if candidates:
        return str(candidates[-1])
    return "/usr/bin/google-chrome-stable"


def scroll_to(page, index, fraction):
    page.evaluate(
        """([i, f]) => {
            const s = document.querySelectorAll('[data-scroll-film]')[i];
            const pin = s.querySelector('.film-stage');
            const travel = Math.max(1, s.offsetHeight - pin.offsetHeight);
            scrollTo({top: s.getBoundingClientRect().top + scrollY + f * travel, behavior: 'instant'});
        }""",
        [index, fraction],
    )


def main():
    server = make_server()
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chromium_path(), args=["--disable-dev-shm-usage"])
            for width, reduced in [(1280, "no-preference"), (390, "no-preference"), (390, "reduce")]:
                page = browser.new_page(viewport={"width": width, "height": 820}, reduced_motion=reduced)
                requests, errors = [], []
                page.on("request", lambda r: requests.append(r.url))
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                page.goto(server.origin + "/")
                page.wait_for_load_state("networkidle")

                assert page.locator("h1").count() == 1, "genau eine H1"
                assert page.evaluate("document.documentElement.scrollWidth") == width, "kein H-Scroll"
                films = page.locator("[data-scroll-film]")
                assert films.count() == FILMS, f"erwartet {FILMS} Film-Sektionen, gefunden {films.count()}"
                assert page.locator("video").count() == FILMS + 1, "3 Scroll-Filme + 1 Showreel"

                if reduced == "reduce":
                    page.wait_for_timeout(600)
                    assert not [u for u in requests if u.endswith(".mp4")], "Reduced Motion darf kein Video laden"
                    for i in range(FILMS):
                        assert films.nth(i).locator("video").get_attribute("src") is None
                        assert not films.nth(i).locator("[data-motion-toggle]").is_visible()
                    print(width, reduced, "OK (kein Video geladen)")
                    page.close()
                    continue

                # Intro-Schleife laeuft, bis der erste Scroll sie uebernimmt
                page.wait_for_function(
                    """() => {const v = document.querySelector('[data-scroll-film] video');
                              return !v.paused && v.currentTime > 0.15;}""",
                    timeout=20000,
                )
                print(width, "Intro-Loop laeuft")

                for i in range(FILMS):
                    stage = films.nth(i)
                    video = stage.locator("video")
                    assert stage.locator("[data-motion-toggle]").count() == 1
                    assert video.get_attribute("data-src"), f"Film {i} ohne data-src"
                    scroll_to(page, i, 0.55)
                    page.wait_for_function(
                        f"""() => {{
                            const v = document.querySelectorAll('[data-scroll-film]')[{i}].querySelector('video');
                            return v.paused && !v.seeking && v.currentTime > v.duration * 0.45;
                        }}""",
                        timeout=20000,
                    )
                    late = video.evaluate("v => v.currentTime")
                    scroll_to(page, i, 0.15)
                    page.wait_for_function(
                        f"""() => document.querySelectorAll('[data-scroll-film]')[{i}]
                              .querySelector('video').currentTime < {late * 0.6}""",
                        timeout=20000,
                    )
                    print(width, "Film", i, "Scrub vorwaerts/rueckwaerts OK")

                reel = page.locator("[data-reel]")
                assert reel.count() == 1
                reel.locator("[data-reel-play]").scroll_into_view_if_needed()
                reel.locator("[data-reel-play]").click()
                page.wait_for_function(
                    "() => document.querySelector('[data-reel] video').currentTime > 0.4", timeout=20000
                )
                assert reel.locator("video").get_attribute("src").endswith("reel.mp4")

                assert not errors, errors
                stray = [u for u in requests if urlsplit(u).hostname not in ("127.0.0.1", None)]
                assert not stray, stray
                print(width, reduced, "OK")
                page.close()
            browser.close()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


if __name__ == "__main__":
    main()
