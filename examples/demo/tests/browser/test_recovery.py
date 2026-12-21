import pytest
from playwright.sync_api import Browser, expect

from tests.support.loopback import Server


@pytest.mark.parametrize("width", [320, 390, 768, 1280])
def test_keyboard(live: str, browser: Browser, controlled: Server, width: int) -> None:
    p = browser.new_page(
        viewport={"width": width, "height": 920},
        reduced_motion="reduce",
        has_touch=True,
    )
    p.set_default_timeout(30000)
    p.goto(live)
    expect(p.locator("#setup")).to_be_enabled()
    p.locator("#setup").focus()
    for key in ["Enter", "Tab", "Enter"]:
        p.keyboard.press(key)
    expect(p.locator("#go")).to_be_visible()
    p.locator("#go").focus()
    p.keyboard.press("Enter")
    expect(p.locator("h1")).to_have_text("Query")
    p.locator("#suggest").focus()
    p.keyboard.press("Enter")
    p.locator("#ask").focus()
    p.keyboard.press("Enter")
    expect(p.locator("#answer")).to_be_visible()
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.evaluate("document.documentElement.style.zoom='200%'")
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    p.reload()
    expect(p.locator("#question")).to_have_value("")
    assert p.evaluate("localStorage.length+sessionStorage.length") == 0
    p.close()


def test_offline(live: str, browser: Browser) -> None:
    p = browser.new_page()
    p.goto(live)
    expect(p.locator("#service")).to_have_text("Blocked")
    p.route("**/api/v1/*", lambda r: r.fulfill(status=200, body="<script>bad</script>"))
    p.locator("#refreshBtn").click()
    expect(p.locator("#failure")).to_contain_text("unreachable")
    expect(p.locator("#sources")).to_have_text("—")
    p.unroute("**/api/v1/*")
    p.locator("#refreshBtn").click()
    expect(p.locator("#sources")).to_have_text("0")
    p.close()


def test_stale(live: str, browser: Browser, controlled: Server) -> None:
    from tests.browser.test_evidence import prepared

    p = prepared(browser, live)
    controlled.delay = 0.4
    p.locator("#retrieve").click()
    p.locator("#question").fill("different draft")
    expect(p.locator("#refreshBtn")).to_be_enabled()
    expect(p.locator(".excerpt")).to_have_count(0)
    p.close()


def test_lost_setup(live: str, browser: Browser, controlled: Server) -> None:
    p = browser.new_page()
    p.goto(live)
    p.route("**/api/v1/setup", lambda r: r.abort())
    p.locator("#setup").click()
    p.locator("#proceed").click()
    expect(p.locator("#failure")).to_contain_text("outcome unknown")
    expect(p.locator("#setup")).to_be_disabled()
    p.locator("#refreshBtn").click()
    expect(p.locator("#setup")).to_be_enabled()
    assert controlled.embeds == 0
    p.close()


def test_two_tabs(live: str, browser: Browser, controlled: Server) -> None:
    from tests.browser.test_evidence import prepared

    p = prepared(browser, live)
    other = browser.new_page()
    other.goto(live)
    expect(other.locator("#sources")).to_have_text("5")
    controlled.delay = 1.2
    with p.expect_request("**/api/v1/retrieve"):
        p.locator("#retrieve").click()
    expect(p.locator("#ask")).to_be_disabled()
    other.locator("#refreshBtn").click()
    expect(other.locator("#failure")).to_contain_text("Another operation")
    expect(p.locator("#retrieve")).to_be_enabled()
    controlled.delay = 0
    other.locator("#refreshBtn").click()
    expect(other.locator("#sources")).to_have_text("5")
    other.close()
    p.close()
