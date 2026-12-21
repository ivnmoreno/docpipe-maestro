from playwright.sync_api import Browser, expect

from tests.browser.test_evidence import prepared
from tests.support.loopback import Server


def test_answers(live: str, browser: Browser, controlled: Server) -> None:
    controlled.reply = "<img src=x onerror=alert(1)>"
    p = prepared(browser, live)
    p.locator("#ask").click()
    expect(p.locator("#answer")).to_contain_text(controlled.reply)
    assert not p.locator("#answer img").count()
    controlled.models = ["nomic-embed-text"]
    p.locator("#ask").click()
    expect(p.locator("#answer")).to_contain_text("Generation unavailable")
    expect(p.locator(".excerpt").first).to_be_visible()
    p.locator("#question").fill("???")
    p.locator("#ask").click()
    expect(p.locator("#answer")).to_contain_text("No completion")
    expect(p.locator("#answer")).to_contain_text("Unavailable")
    p.close()


def test_hostile(live: str, browser: Browser, controlled: Server) -> None:
    from playwright.sync_api import Route

    p = prepared(browser, live)
    hostile = "<svg onload='alert(1)'> except Unless NOT ENTITLED subject to provided that [Crossref note]"

    def inject(route: Route) -> None:
        res = route.fetch()
        b = res.json()
        b["evidence"][0]["metadata"]["source"] = hostile
        b["evidence"][0]["text"] = hostile
        b["generation"].update(
            truncated=True, completion_tokens=0, reasoning_tokens=None
        )
        route.fulfill(response=res, json=b)

    p.route("**/api/v1/ask", inject)
    p.locator("#question").fill(hostile)
    p.locator("#ask").click()
    expect(p.locator("#answer")).to_contain_text("Truncated output")
    expect(p.locator(".excerpt").first).to_have_text(hostile)
    assert p.locator(".excerpt").first.locator("mark").count() == 5
    assert not p.locator("#results svg").count()
    assert "0" in p.locator("dd").all_text_contents()
    p.close()
