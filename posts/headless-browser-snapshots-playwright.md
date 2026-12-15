# Headless Browser Snapshots with Playwright

A browser snapshot is useful when the page you need to inspect is assembled by JavaScript, depends on a logged-in session, or must be captured at a particular viewport. Getting a dependable image takes more than opening a URL and saving a file: the page needs to be ready, its inputs need to be repeatable, and failures need to leave enough evidence to diagnose them.

## What a browser snapshot captures

A headless browser loads a page in a real browser engine without opening a visible window. Playwright can control that browser, wait for page state, and save a screenshot. This makes it useful for visual checks, generating previews, documenting pages, and capturing content that a plain HTTP request cannot render.

A screenshot is still only a picture of one browser state. It does not prove that every interaction works, that the content is correct, or that a user can reach it. For a useful capture, decide what the snapshot should represent: a fixed viewport, a full document, or a particular state such as an open menu or completed search.

For visual comparisons, a fixed viewport is usually easier to interpret. A full-page screenshot is useful for long documents, but can make small layout differences harder to spot and may produce a very tall image. Choose based on what you need to inspect.

## Make the environment predictable

Rendering depends on the browser version, operating system, installed fonts, viewport, device scale factor, and locale. If these change between runs, text wrapping and pixel output can change too. Pin the Playwright version in your project and use the same browser and operating system in local work and CI where practical.

Set the viewport explicitly. The example below uses a desktop-sized viewport and a device scale factor of one, which produces a CSS-pixel-sized image without simulating a high-density display. Change those values to match the context you want to capture.

```python
from pathlib import Path
from playwright.sync_api import sync_playwright

url = "https://example.com"
output = Path("snapshots/example.png")

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(
        viewport={"width": 1440, "height": 900},
        device_scale_factor=1,
    )
    page.goto(url, wait_until="domcontentloaded", timeout=30_000)
    page.get_by_role("heading", name="Example Domain").wait_for()
    page.screenshot(path=str(output), full_page=True, animations="disabled")
    browser.close()
```

Install the Python package and browser before running the script:

```text
pip install playwright
playwright install chromium
```

The script waits for a heading that belongs to the page instead of assuming that navigation completion means the page is ready. Replace that locator with an element or state that matters for your own page. If the expected element never appears, Playwright raises a timeout error instead of quietly saving an unrelated loading screen.

## Wait for the page you need

`page.goto()` can return before a client-rendered page has populated its main content. The `wait_until` option controls which navigation event Playwright waits for; `domcontentloaded` is a reasonable starting point when you will wait for a meaningful UI element afterward.

`networkidle` can be tempting, but it is not a universal “finished” signal. Analytics, polling, ads, and long-lived connections can keep a page active or cause inconsistent delays. Use it only when it matches the application’s behavior. A specific locator, an application-ready marker, or a response from a known API is generally clearer.

Also be precise about what the locator means. Waiting for a heading proves only that the heading exists. It may appear while a table is still loading, or be visible behind an error message. For a snapshot of a populated table, wait for a row, a known result, or an explicit ready state. If the page can fail while still rendering its shell, check for the expected content before saving.

## Control unstable content

Dates, rotating banners, personalized recommendations, and live data can change between captures. Prefer fixed test data or a test account with known content. If a page shows the current date, decide whether the date should be part of the snapshot. When time matters, make it a controlled input where the application allows it.

Animations can capture at different frames depending on timing. Playwright’s screenshot option `animations="disabled"` disables finite animations for the capture. It does not make every dynamic page deterministic: a rotating image, blinking cursor, or script-driven update may still need to be paused or replaced with stable test data.

For genuinely unpredictable regions, consider masking those specific elements in the screenshot or excluding them from visual comparison. Avoid increasing a global comparison threshold until mismatches disappear; that can hide real layout changes along with harmless variation.

## Keep failures diagnosable

A snapshot can look plausible even when the page is broken. An API request may fail while the layout still renders, or the application may show an error state in the place where expected content should be. Check both the page state and the browser’s diagnostic signals.

Playwright can report console errors and failed network requests. This small example records both and prints them after the page is captured. It uses the same readiness check as before, so a missing heading still fails instead of producing a misleading image.

```python
from playwright.sync_api import sync_playwright

url = "https://example.com"
console_errors = []
failed_requests = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    page.on("console", lambda message: console_errors.append(message.text)
            if message.type == "error" else None)
    page.on("requestfailed", lambda request: failed_requests.append(
        f"{request.method} {request.url}: {request.failure}"
    ))

    page.goto(url, wait_until="domcontentloaded", timeout=30_000)
    page.get_by_role("heading", name="Example Domain").wait_for()
    page.screenshot(path="snapshot.png", full_page=True, animations="disabled")

    print("Console errors:", console_errors)
    print("Failed requests:", failed_requests)
    browser.close()
```

For a more complete investigation, preserve the screenshot along with the page URL, browser version, relevant console output, and a Playwright trace. Traces can show actions, page state, and network activity around a failure. Retaining these artifacts in CI makes it easier to distinguish a real visual change from a timeout or a failed dependency.

## Choose an appropriate capture pattern

A single screenshot script is enough for occasional captures. If you capture many pages, reuse a browser process and create a fresh browser context for each isolated session. Contexts can separate cookies and storage without starting a new browser each time. Close contexts and browsers when finished so processes do not accumulate.

For authenticated pages, use a dedicated test account and keep its credentials out of source code and logs. Playwright can save and reload browser storage state, but that file may contain session cookies. Treat it as a secret, restrict access, and refresh it when the session expires.

Set explicit timeouts rather than waiting indefinitely. A 30-second navigation timeout is a practical starting point for many pages; shorter limits may suit a local application, while slower environments may need more. If a capture is slow, inspect which step is waiting before raising the timeout. A longer timeout can conceal an incorrect readiness condition.

## Full-page and visual comparison trade-offs

Full-page capture is convenient for reading a long page in one image. Some pages use sticky headers, lazy-loaded images, or content that only appears after scrolling. A full-page screenshot may not reproduce how a user sees a fixed viewport, and lazy-loaded content may be missing if the page never scrolls through it. If the document relies on scroll behavior, test the capture method against the actual page.

For visual regression work, keep the viewport and device scale factor fixed and compare like with like. Use stable fonts and data, and review changed images before accepting them. A pixel comparison can flag antialiasing or rendering differences even when the page looks equivalent to a person, so comparison thresholds may be needed. Keep thresholds narrow enough to catch meaningful changes and mask only the regions known to vary.

A screenshot pipeline is most reliable when it makes its assumptions visible: which browser it uses, what state it waits for, what dimensions it captures, and what evidence it saves on failure. Those choices make a snapshot reproducible and make a mismatch easier to explain.

## Checklist

- Pin Playwright and use a consistent browser environment.
- Set the viewport and device scale factor explicitly.
- Wait for a meaningful page element or application state.
- Stabilize data, dates, fonts, and animations where possible.
- Check expected content and collect console errors and failed requests.
- Save screenshots and useful diagnostics when a capture fails.
- Use full-page capture when the document length matters; use a fixed viewport for focused visual comparisons.