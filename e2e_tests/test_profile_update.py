from playwright.sync_api import sync_playwright
import pytest

@pytest.mark.django_db
def test_future_birth_date_shows_error(live_server, create_test_profile):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(f"{live_server.url}/login/")

        page.fill('input[name="username"]', "testuser")
        page.fill('input[name="password"]', "testpass")
        page.click('button[type="submit"]')

        page.goto(f"{live_server.url}/mealApp/{create_test_profile.user.username}/update_profile/")

        page.fill('input[name="birth_date"]', "3000-01-02")  # Gelecekte bir tarih
        page.click('button[type="submit"]')

        assert "Birth date cannot be in the future." in page.inner_text("#birth_date_error")
        browser.close()
