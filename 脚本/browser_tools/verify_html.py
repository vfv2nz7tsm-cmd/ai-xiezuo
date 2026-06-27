#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright


DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PLAYWRIGHT_CACHE_CHROME = (
    Path.home()
    / "Library/Caches/ms-playwright/chromium-1208/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verify a local HTML page with Playwright.")
    parser.add_argument("html", help="Path to the local HTML file")
    parser.add_argument("--out", help="Screenshot/output directory")
    parser.add_argument("--token", default="test-token-for-link-check", help="Optional token query value")
    parser.add_argument(
        "--chrome",
        default="",
        help="Optional Chrome executable path. If omitted, try Playwright default, cached Chrome for Testing, then system Chrome.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    html = Path(args.html).expanduser().resolve()
    if not html.exists():
        raise SystemExit(f"HTML not found: {html}")

    out_dir = Path(args.out).expanduser().resolve() if args.out else html.parent / "verification"
    out_dir.mkdir(parents=True, exist_ok=True)

    query = urlencode({"token": args.token}) if args.token else ""
    url = html.as_uri() + (f"?{query}" if query else "")
    cases = [
        {"name": "desktop", "width": 1440, "height": 980},
        {"name": "mobile", "width": 390, "height": 844},
    ]

    results = []
    with sync_playwright() as p:
        launch_errors = []
        browser = None
        candidates = []
        if args.chrome:
            candidates.append(("explicit", args.chrome))
        candidates.append(("playwright-default", None))
        candidates.append(("cached-cft", str(PLAYWRIGHT_CACHE_CHROME)))
        candidates.append(("system-chrome", DEFAULT_CHROME))

        for label, executable_path in candidates:
            try:
                launch_kwargs = {"headless": True}
                if executable_path:
                    launch_kwargs["executable_path"] = executable_path
                browser = p.chromium.launch(**launch_kwargs)
                break
            except Exception as exc:
                launch_errors.append({label: str(exc).splitlines()[0]})

        if browser is None:
            raise SystemExit(json.dumps({"launch_errors": launch_errors}, ensure_ascii=False, indent=2))

        for case in cases:
            page = browser.new_page(
                viewport={"width": case["width"], "height": case["height"]},
                device_scale_factor=1,
            )
            page.goto(url, wait_until="networkidle")
            screenshot = out_dir / f"{case['name']}.png"
            page.screenshot(path=str(screenshot), full_page=True)
            data = page.evaluate(
                """() => {
                  const body = document.body;
                  const link = document.querySelector('#loginLink');
                  const backdrop = document.querySelector('.backdrop');
                  const bg = backdrop ? getComputedStyle(backdrop).backgroundImage : '';
                  return {
                    title: document.title,
                    href: link ? link.href : null,
                    backdropLoaded: bg.includes('console-hero.png'),
                    scrollWidth: body.scrollWidth,
                    innerWidth: window.innerWidth,
                    overflow: body.scrollWidth > window.innerWidth + 1
                  };
                }"""
            )
            data.update({"case": case["name"], "screenshot": str(screenshot)})
            results.append(data)
            page.close()
        browser.close()

    print(json.dumps(results, ensure_ascii=False, indent=2))
    if any(r["overflow"] for r in results):
        raise SystemExit("Layout overflow detected")


if __name__ == "__main__":
    main()
