from playwright.sync_api import Browser, Page, expect

from tests.support.loopback import Server


def prepared(browser: Browser, live: str) -> Page:
    p = browser.new_page()
    p.set_default_timeout(30000)
    p.goto(live)
    p.locator("#setup").click()
    p.locator("#proceed").click()
    p.locator("#go").click()
    p.locator("#suggest").click()
    return p


def test_evidence(live: str, browser: Browser, controlled: Server) -> None:
    controlled.models = ["nomic-embed-text"]
    p = prepared(browser, live)
    p.locator("#parentsOption").uncheck()
    expect(p.locator("#ask")).to_be_disabled()
    expect(p.locator("#cross")).to_be_disabled()
    p.locator("#parentsOption").check()
    expect(p.locator("#cross")).to_be_checked()
    p.locator("#limit").fill("10")
    with p.expect_response("**/api/v1/retrieve") as req:
        p.locator("#retrieve").click()
    entries = req.value.json()["evidence"]
    expect(p.locator(".excerpt")).to_have_count(len(entries))
    assert p.locator(".excerpt").all_text_contents() == [e["text"] for e in entries]
    assert p.locator("mark").count()
    p.locator("#question").fill("???")
    expect(p.locator(".excerpt")).to_have_count(0)
    p.locator("#retrieve").click()
    expect(p.locator("#results")).to_contain_text("No matching evidence")
    p.close()
