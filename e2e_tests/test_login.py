from playwright.sync_api import sync_playwright
import pytest




@pytest.mark.django_db
def test_successful_login(live_server, create_test_user):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(f"{live_server.url}/login/")

        page.wait_for_selector('#username', timeout=10000)
        page.wait_for_selector('#password', timeout=10000)

        page.fill('input[name="username"]', "testuser")
        page.fill('input[name="password"]', "testpass")
        page.click('button[type="submit"]')

        # Sayfanın yüklenmesini bekle
        page.wait_for_url(f"{live_server.url}/mealApp/")
        assert page.url == f"{live_server.url}/mealApp/"

        browser.close()

def test_invalid_login_shows_error_message(live_server, create_test_user):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto(f"{live_server.url}/login/")

        page.fill('input[name="username"]', "wronguser")
        page.fill('input[name="password"]', "wrongpass")
        page.click('button[type="submit"]')


        # Hata mesajını kontrol et
        error_message = page.inner_text("div.alert")
        assert "Invalid" in error_message  

        browser.close()

    

