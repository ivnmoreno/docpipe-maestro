from playwright.sync_api import Browser, expect

from tests.support.loopback import Server


def test_setup(live: str, browser: Browser, controlled: Server) -> None:
    page = browser.new_page()
    page.goto(live)
    button = page.get_by_role("button", name="Initialize sample collection")
    button.click()
    expect(page.get_by_text("Cancel", exact=True)).to_be_focused()
    page.keyboard.press("Escape")
    expect(button).to_be_focused()
    assert controlled.embeds == 0
    button.click()
    page.get_by_role("button", name="Confirm indexing").click()
    expect(page.locator("#sources")).to_have_text("5", timeout=20000)
    expect(page.get_by_role("link", name="Go to Query")).to_be_visible()
    assert page.locator("#records details").count() == 5
    page.close()
