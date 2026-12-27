"""Login contract at the public Sauce Demo shop."""

import secrets

from playwright.sync_api import Page, expect

LOCKED = "Epic sadface: Sorry, this user has been locked out."
MISMATCH = "Epic sadface: Username and password do not match any user in this service"


def login(page: Page, site: str, username: str, password: str) -> None:
    response = page.goto(site, wait_until="domcontentloaded", timeout=45_000)
    assert response and response.ok, "Sauce Demo login page was unavailable"
    expect(page).to_have_url(site)
    page.get_by_test_id("username").fill(username)
    page.get_by_test_id("password").fill(password)
    page.get_by_test_id("login-button").click()


def expect_rejection(page: Page, site: str, message: str) -> None:
    error = page.get_by_test_id("error")
    expect(error).to_be_visible(timeout=10_000)
    expect(error).to_have_text(message)
    expect(page).to_have_url(site)
    expect(page.get_by_test_id("login-button")).to_be_visible()
    expect(page.get_by_test_id("inventory-list")).to_have_count(0)
    print(f"Rejected at {page.url} | {error.inner_text()}")


def test_standard_user_reaches_authenticated_inventory(
    page: Page, site: str, password: str
) -> None:
    login(page, site, "standard_user", password)
    expect(page).to_have_url(site + "inventory.html", timeout=15_000)
    title = page.get_by_test_id("title")
    expect(title).to_be_visible()
    expect(title).to_have_text("Products")
    expect(page.get_by_test_id("inventory-list")).to_be_visible()
    expect(page.get_by_test_id("inventory-item").first).to_be_visible()
    expect(page.get_by_test_id("login-button")).to_have_count(0)
    page.get_by_role("button", name="Open Menu").click()
    logout = page.get_by_test_id("logout-sidebar-link")
    expect(logout).to_be_visible()
    expect(logout).to_have_text("Logout")
    print(f"Authenticated at {page.url} | {title.inner_text()} | {logout.inner_text()}")


def test_locked_out_user_is_refused(page: Page, site: str, password: str) -> None:
    login(page, site, "locked_out_user", password)
    expect_rejection(page, site, LOCKED)


def test_standard_user_with_wrong_password_is_refused(
    page: Page, site: str, password: str
) -> None:
    # A different length guarantees the generated test input differs from the password.
    incorrect = secrets.token_hex(len(password) + 1)
    login(page, site, "standard_user", incorrect)
    expect_rejection(page, site, MISMATCH)
