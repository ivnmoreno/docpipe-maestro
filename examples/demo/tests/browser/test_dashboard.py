from playwright.sync_api import Browser, expect

from tests.support.loopback import DEMO


def test_dashboard(live: str, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1360, "height": 920})
    page.goto(live)
    expect(page.locator("#service")).to_have_text("Blocked")
    expect(page.locator("#sources")).to_have_text("0")
    expect(page.get_by_text("PII policy off for public samples")).to_be_visible()
    page.get_by_role("button", name="Refresh status").click()
    expect(page.locator("#sources")).to_have_text("0")
    page.screenshot(path=DEMO / "reports/dashboard.png", full_page=True)
    page.set_viewport_size({"width": 320, "height": 800})
    page.get_by_role("link", name="Query", exact=True).click()
    expect(page.locator("h1")).to_have_text("Query")
    page.set_viewport_size({"width": 1280, "height": 900})
    page.screenshot(path=DEMO / "reports/query.png", full_page=True)
    page.go_back()
    expect(page.locator("h1")).to_have_text("Dashboard")
    page.close()
