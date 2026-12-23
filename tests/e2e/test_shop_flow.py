import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


def test_catalog_search_category_sort_and_pagination(shop_page: Page):
    page = shop_page

    # Lapozás 1 -> 2 -> 1
    expect(page.locator("#page")).to_contain_text("Page 1 of")
    expect(page.locator("#prev")).to_be_disabled()
    page.locator("#next").click()
    expect(page.locator("#page")).to_contain_text("Page 2 of")
    expect(page.locator("#prev")).to_be_enabled()
    page.locator("#prev").click()
    expect(page.locator("#page")).to_contain_text("Page 1 of")

    # Kategória + rendezés
    page.select_option("#category", "hardware")
    page.select_option("#sort", "price")
    expect(page.locator("#rows tr").first).to_be_visible()

    # Keresés + visszaállítás
    page.fill("#search", "Mouse")
    expect(page.locator("#rows")).to_contain_text("Mouse")
    page.fill("#search", "")
    page.select_option("#category", "")
    page.select_option("#sort", "")


def test_cart_add_stock_cap_and_empty(shop_page: Page):
    page = shop_page

    # Keyboard stock=0 -> gomb disabled
    keyboard_row = page.locator("#rows tr", has_text="Keyboard").first
    expect(keyboard_row.locator("button", has_text="Add to cart")).to_be_disabled()

    # Mouse stock=1 -> 1 db után le kell tiltódnia
    mouse_row = page.locator("#rows tr", has_text="Mouse").first
    mouse_btn = mouse_row.locator("button", has_text="Add to cart")
    expect(mouse_btn).to_be_enabled()
    mouse_btn.click()

    expect(page.get_by_test_id("cart-count")).to_have_text("1")
    expect(page.get_by_test_id("cart-total")).to_have_text("23500")
    expect(page.locator("#rows tr", has_text="Mouse").first.locator("button", has_text="Add to cart")).to_be_disabled()

    # Kosár ürítése -> újra engedélyezett
    page.locator("#clear").click()
    expect(page.get_by_test_id("cart-count")).to_have_text("0")
    expect(page.get_by_test_id("cart-total")).to_have_text("0")
    expect(page.locator("#rows tr", has_text="Mouse").first.locator("button", has_text="Add to cart")).to_be_enabled()


def test_login_roles_and_logout(shop_page: Page):
    page = shop_page

    # Locked fiók a UI-n
    page.fill('#login input[name="username"]', "locked")
    page.fill('#login input[name="password"]', "Locked123!")
    page.locator('#login button').click()
    expect(page.get_by_test_id("toast")).not_to_be_empty()

    # User role -> nincs admin add form
    page.fill('#login input[name="username"]', "user")
    page.fill('#login input[name="password"]', "User123!")
    page.locator('#login button').click()
    expect(page.get_by_test_id("who")).to_contain_text("user")
    expect(page.locator("#add")).to_be_hidden()
    page.locator("#logout").click()
    expect(page.get_by_test_id("who")).to_have_text("Not logged in")

    # Admin role -> admin add form látszik
    page.fill('#login input[name="username"]', "admin")
    page.fill('#login input[name="password"]', "Admin123!")
    page.locator('#login button').click()
    expect(page.get_by_test_id("who")).to_contain_text("admin")
    expect(page.locator("#add")).to_be_visible()