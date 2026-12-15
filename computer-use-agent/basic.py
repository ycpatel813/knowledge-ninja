import urllib.request
from playwright.sync_api import sync_playwright

URL = "https://example.com/"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def transport(route):
    request = route.request
    if request.url != URL or request.method != "GET" or request.resource_type != "document":
        return route.abort()
    client = urllib.request.build_opener(NoRedirect)
    with client.open(URL, timeout=8) as response:
        body = response.read(65537)
        if response.status != 200 or len(body) > 65536:
            return route.abort()
        route.fulfill(status=200, content_type="text/html", body=body)


def new_page(browser):
    page = browser.new_page(java_script_enabled=False, service_workers="block",
                            accept_downloads=False)
    page.set_default_timeout(12000)
    page.context.route("**/*", transport)
    return page


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = new_page(browser)
        page.goto("https://example.com")
        print(page.title())
        browser.close()
