"""Real-browser checks for Platewise. See CONTRIBUTING.md for setup."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


# scrollWidth alone misses content spilling to the LEFT of a centered button.
# Check both ends of actual text runs and icons, even under overflow: hidden.
CHECK = r"""(headerOnly) => {
  const errors = new Set();
  const name = e => e.id || e.dataset.do || e.className || e.localName;
  const report = (e, msg) => errors.add(name(e) + ': ' + msg);
  const root = document.documentElement;
  const tolerance = 1; // CSS pixel for fractional layout and rounding
  if (root.scrollWidth > innerWidth + tolerance)
    report(root, 'page width ' + root.scrollWidth);
  const scope = headerOnly ? document.querySelector('nav') :
    (document.querySelector('dialog[open]') || document);
  // Wide tables intentionally scroll inside .scroller, never at page level.
  for (const el of scope.querySelectorAll(
    'button, .brand, .tabs, .card, .seg, .plate, .pill, .weight-row summary, .page-list, #rows, ' +
    '.shop-group, #shopForm textarea, .shopping-list li, .planner-tally'
  )) {
    const box = el.getBoundingClientRect();
    if (!box.width || !box.height) continue;
    if (el.scrollWidth > el.clientWidth + tolerance)
      report(el, 'content width ' + el.scrollWidth + ' exceeds ' + el.clientWidth);
    if (!el.matches('button, .brand, .plate, .pill, .weight-row summary')) continue;
    const padding = el.id === 'rackBtn' ? 4 : 0;
    const outside = r => r.width && r.height && (
      r.left < box.left + padding - tolerance || r.right > box.right - padding + tolerance ||
      r.top < box.top - tolerance || r.bottom > box.bottom + tolerance
    );
    for (const item of el.querySelectorAll('svg, img'))
      if (outside(item.getBoundingClientRect())) report(el, 'icon outside control');
    const text = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    while (text.nextNode()) {
      const node = text.currentNode;
      if (!node.data.trim() || node.parentElement.closest('svg')) continue;
      range.selectNodeContents(node);
      if (Array.from(range.getClientRects()).some(outside))
        report(el, 'text outside control: ' + node.data.trim().slice(0, 36));
    }
  }
  const controls = [...document.querySelectorAll('nav .brand, nav button')];
  for (const [i, el] of controls.entries()) {
    const r = el.getBoundingClientRect();
    if (r.left < -tolerance || r.right > innerWidth + tolerance)
      report(el, 'outside viewport');
    for (const next of controls.slice(i + 1)) {
      const s = next.getBoundingClientRect();
      if (Math.min(r.right,s.right) - Math.max(r.left,s.left) > tolerance &&
          Math.min(r.bottom,s.bottom) - Math.max(r.top,s.top) > tolerance)
        report(el, 'overlaps ' + name(next));
    }
  }
  return [...errors];
}"""


def check_layout(browser, url):
    page = browser.new_page()
    failures = []
    page.on("pageerror", lambda error: failures.append(str(error)))
    page.route("https://**/*", lambda route: route.abort())
    page.goto(url)
    page.add_style_tag(content="* { transition: none !important }")
    page.locator("#rackBtn svg").wait_for(state="visible")
    tabs = page.locator("#tabs button").evaluate_all("buttons => buttons.map(b => b.dataset.do)")
    assert len(tabs) >= 8, tabs

    def check(view, header_only=False):
        for problem in page.evaluate(CHECK, header_only):
            failures.append(f"{page.viewport_size['width']}px {view}: {problem}")

    def press(action):
        page.locator(f'button[data-do="{action}"]').first.evaluate("button => button.click()")

    def check_shopping():
        page.fill("#rangeMax", "200")
        press("shop:lb:15")
        assert page.locator('[data-do="shop:lb:15"]').get_attribute("aria-pressed") == "false"
        assert "32 of 32 verified" in page.inner_text("#plannerKit")
        assert "15 lb" not in page.inner_text(".shopping-list")
        press("resultsUnit:both")
        check("Without 15 lb")
        press("shop:kg:all")
        page.locator("#shopManual summary").click()
        check("Full shopping lists")
        page.fill("#shopLb", "1,5,,10")
        page.fill("#shopKg", "20")
        page.locator("#shopForm button[type=submit]").click()
        assert page.inner_text("#shopError")
        assert not page.is_visible("#plannerKit")
        page.fill("#shopLb", "1,5,10")
        page.locator("#shopForm button[type=submit]").click()
        assert "50 lb" in page.inner_text("#plannerError")
        check("Missing intermediate target")
        for field, value in (("Min", "133.1849"), ("Max", "153.1849"), ("Step", "10")):
            page.fill("#range" + field, value)
        page.locator("#plannerForm button[type=submit]").click()
        assert "3 of 3 verified" in page.inner_text("#plannerKit")
        assert "108.1849 lb / 49.0718 kg" in page.inner_text(".planner-tally")
        assert page.locator(".shopping-list .plate").all_text_contents() == ["20 kg", "5 lb"]
        check("Mixed plate results")
        press("resultsUnit:kg")
        assert "lb" not in page.inner_text(".planner-tally")
        press("savePlannerRack")
        check("Mixed rack saved")
        press("undoPlannerRack")
        for field, value in (("Min", "45"), ("Max", "225"), ("Step", "5")):
            page.fill("#range" + field, value)
        press("resetShop")
        press("resultsUnit:lb")

    # Exercise the real breakpoints, including the desktop change to icon tabs.
    # Increase tracking to reproduce wide system fonts even on a narrow CI font.
    for tracking in ("normal", "0.07em"):
        style = page.add_style_tag(content=f"nav button {{ letter-spacing: {tracking} }}")
        for width in (320, 375, 390, 530, 531, 800, 801, 1120, 1121, 1216, 1360, 1361, 1440, 1920):
            page.set_viewport_size({"width": width, "height": 900})
            check("header " + tracking, True)
        style.evaluate("style => style.remove()")

    for width in (320, 375, 390, 430, 768, 1024, 1280, 1440):
        page.set_viewport_size({"width": width, "height": 900})
        for tab in tabs:
            press(tab)
            check(tab)
            if tab == "tab:planner" and width in (320, 390, 1440):
                check_shopping()
            if tab == "tab:buy":
                press("rangeView:minimum")
                check("Minimum set")
                press("rangeView:all")
            if tab == "tab:db":
                press("dbKind:spin")
                check("Spinlock")
                press("dbKind:selector")
            if tab == "tab:log":
                press("record")
                check("Log workout")
                press("close")
        press("tab:calc")
        for action in ("rack", "bar", "profile", "help"):
            press(action)
            page.locator("dialog[open]").wait_for()
            check(action)
            press("close")
        press("display:kg")
        for tab in ("calc", "planner", "warmup", "energy"):
            press("tab:" + tab)
            check("metric " + tab)
        press("display:lb")
        press("theme")

    if failures:
        raise AssertionError("\n".join(failures[:30]))
    print(f"Passed: {browser.browser_type.name}, {len(tabs)} tabs, mixed shopping, rack, metric and wide header labels.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="chromium", choices=["chromium", "webkit", "firefox"])
    parser.add_argument("--executable", help="Use an existing local browser executable")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = getattr(pw, args.browser).launch(executable_path=args.executable)
        try:
            check_layout(browser, Path(__file__).with_name("index.html").resolve().as_uri())
        finally:
            browser.close()
