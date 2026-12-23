import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.e2e


@pytest.mark.parametrize(
    "email,pw,pw2,terms,expected_fragment",
    [
        ("rossz-email", "Abcd1234", "Abcd1234", True, "Invalid email"),
        ("teszt@example.com", "short1A", "short1A", True, "Password needs 8+"),
        ("teszt@example.com", "nincsnagy1", "nincsnagy1", True, "capital"),
        ("teszt@example.com", "NincsSzam", "NincsSzam", True, "number"),
        ("teszt@example.com", "Abcd1234", "Abcd9999", True, "do not match"),
        ("teszt@example.com", "Abcd1234", "Abcd1234", False, "Accept the terms"),
    ],
)
def test_registration_validation_errors(
    shop_page: Page,
    email: str,
    pw: str,
    pw2: str,
    terms: bool,
    expected_fragment: str,
):
    page = shop_page
    page.fill('#reg input[name="email"]', email)
    page.fill('#reg input[name="pw"]', pw)
    page.fill('#reg input[name="pw2"]', pw2)
    page.locator('#reg input[name="terms"]').set_checked(terms)
    page.locator('#reg button').click()

    expect(page.get_by_test_id("register-message")).to_contain_text(expected_fragment)


def test_registration_success(shop_page: Page):
    page = shop_page
    page.fill('#reg input[name="email"]', "uj@example.com")
    page.fill('#reg input[name="pw"]', "StrongPass1")
    page.fill('#reg input[name="pw2"]', "StrongPass1")
    page.locator('#reg input[name="terms"]').check()
    page.locator('#reg button').click()

    expect(page.get_by_test_id("register-message")).to_have_text("Registration successful")