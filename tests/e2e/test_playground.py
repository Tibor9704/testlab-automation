from pathlib import Path
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_async_load_data(shop_page: Page):
    page = shop_page
    page.locator("#load").click()
    expect(page.get_by_test_id("loaded")).to_have_text("Loading...")
    expect(page.get_by_test_id("loaded")).to_have_text("Data loaded", timeout=10_000)


def test_dialogs_and_modal(shop_page: Page):
    page = shop_page

    page.once("dialog", lambda d: d.accept())
    page.locator("#al").click()
    expect(page.get_by_test_id("dialog-result")).to_have_text("Alert closed")

    page.once("dialog", lambda d: d.dismiss())
    page.locator("#cf").click()
    expect(page.get_by_test_id("dialog-result")).to_have_text("Dismissed")

    page.once("dialog", lambda d: d.accept("Tibor"))
    page.locator("#pr").click()
    expect(page.get_by_test_id("dialog-result")).to_have_text("Name: Tibor")

    page.locator("#md").click()
    expect(page.locator("#modal")).to_be_visible()
    page.locator("#modal button", has_text="Close").click()
    expect(page.locator("#modal")).to_be_hidden()


def test_dynamic_id_and_new_tab(shop_page: Page):
    page = shop_page
    dyn = page.locator("button.dyn")
    expect(dyn).to_be_visible()
    dyn_id = dyn.get_attribute("id")
    assert dyn_id and dyn_id.startswith("btn-")

    with page.expect_popup() as popup_info:
        page.get_by_role("link", name="Open new tab").click()
    popup = popup_info.value
    popup.wait_for_load_state("domcontentloaded")
    assert "/newtab" in popup.url
    popup.close()


def test_file_upload_and_drag_drop(shop_page: Page, tmp_path: Path):
    page = shop_page
    sample = tmp_path / "minta.txt"
    sample.write_text("hello", encoding="utf-8")

    page.locator("#file").set_input_files(str(sample))
    expect(page.get_by_test_id("file-name")).to_have_text("minta.txt")

    page.locator("#drag").drag_to(page.get_by_test_id("drop-zone"))
    expect(page.get_by_test_id("drop-zone")).to_have_text("Dropped!")


def test_iframe_and_shadow_dom(shop_page: Page):
    page = shop_page

    frame_btn = page.frame_locator('iframe[title="Practice frame"]').locator("button").first
    expect(frame_btn).to_be_visible()
    frame_btn.click()

    shadow_btn = page.locator("#host").locator("button")
    expect(shadow_btn).to_have_text("Shadow DOM button")
    shadow_btn.click()
    expect(shadow_btn).to_have_text("Clicked")