#!/usr/bin/env python3
"""
Automated tests for the personal website.

    python3 tests/run_tests.py              run all tests
    python3 tests/run_tests.py T-05 T-10    run only some tests (results files then list only those)

What the runner does
1. Copies public/ to a temporary folder (the real public/app/config.php is never read or changed),
   writes a test app/config.php there (SQLite inside the temp folder, random secrets, a fake phone
   number) and starts `php -S` on a free port.
2. Creates one owner and one reviewer account through setup.php with real HTTP requests.
3. Runs the tests. Every test names the acceptance criterion (AC-xx) or requirement (NFR-xx, FR-xx)
   from docs/01-requirements.md that it verifies.
4. Saves screenshots to docs/images/screens/ and the results to docs/testing/results.json and
   docs/testing/results.md. The exit code is 1 when any test fails.

Only the Python standard library and Playwright (Chromium) are used.
"""

import html
import http.cookiejar
import json
import platform
import re
import secrets
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
CONTENT = PUBLIC / "app" / "content"
SCREENS_DIR = ROOT / "docs" / "images" / "screens"
RESULTS_DIR = ROOT / "docs" / "testing"
PHP = shutil.which("php") or "php"

LANGS = ["kk", "ru", "en"]
NAV_PAGES = ["home", "education", "courses", "projects", "life", "plans", "contact"]
SECTION_PAGES = ["education", "courses", "projects", "life", "plans", "contact"]
PUBLIC_PAGES = NAV_PAGES + ["privacy", "login"]
KAZAKH_LETTERS = "әғқңөұүі"
TEST_PHONE = "+7 700 000 0000"          # fake value, written only into the temporary test config
OWNER = {"username": "owner_test", "password": "Owner-" + secrets.token_urlsafe(12)}
REVIEWER = {"username": "reviewer_test", "password": "Review-" + secrets.token_urlsafe(12)}
SQL_LEAK_PATTERN = re.compile(r"SQLSTATE|PDOException|PDO::|mysql|sqlite|Stack trace|Fatal error|Warning:|\.php", re.I)

TEXTS = {}      # language -> decoded JSON file
S = {}          # shared state: server, browser, chromium version


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def txt(lang, key):
    """Value from content/{lang}.json for a dot path such as 'pages.home.h1'."""
    node = TEXTS[lang]
    for part in key.split("."):
        node = node[part]
    return node


def norm(value):
    """Collapses all whitespace, so texts from HTML and JSON can be compared."""
    return " ".join(str(value).split())


def page_text(body):
    """Visible text of an HTML document (tags removed, entities decoded, whitespace collapsed)."""
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S | re.I)
    return norm(html.unescape(re.sub(r"<[^>]+>", " ", body)))


def url_path(lang, page):
    return f"/{lang}/" if page == "home" else f"/{lang}/{page}"


def csrf_token(body):
    match = re.search(r'name="csrf" value="([0-9a-f]+)"', body)
    return match.group(1) if match else ""


def location_path(response):
    location = response.header("Location")
    parsed = urllib.parse.urlparse(location)
    return parsed.path + (("?" + parsed.query) if parsed.query else "")


def expect(problems, condition, message):
    """Records a problem instead of stopping, so one test can report every failing page."""
    if not condition:
        problems.append(message)
    return condition


def finish(problems, evidence):
    if problems:
        shown = problems[:15]
        more = f" (+{len(problems) - 15} more)" if len(problems) > 15 else ""
        raise AssertionError("; ".join(shown) + more)
    return "; ".join(evidence)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def php_string(value):
    return "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'"


# ---------------------------------------------------------------------------
# HTTP client without JavaScript: keeps cookies, never follows redirects
# ---------------------------------------------------------------------------

class Response:
    def __init__(self, status, headers, raw, url):
        self.status, self.headers, self.raw, self.url = status, headers, raw, url
        self.body = raw.decode("utf-8", "replace")      # raw keeps the bytes (e.g. for favicon.ico)

    def header(self, name):
        return self.headers.get(name, "") or ""

    def header_all(self, name):
        return self.headers.get_all(name) or []

    @property
    def text(self):
        return page_text(self.body)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None   # a 3xx response is returned to the test as it is


class Client:
    def __init__(self, base):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPCookieProcessor(self.jar))

    def request(self, method, path, fields=None, headers=None):
        data = urllib.parse.urlencode(fields).encode("utf-8") if fields is not None else None
        url = path if path.startswith("http") else self.base + path
        request = urllib.request.Request(url, data=data, method=method, headers=headers or {})
        try:
            with self.opener.open(request, timeout=30) as response:
                return Response(response.status, response.headers, response.read(), url)
        except urllib.error.HTTPError as error:
            return Response(error.code, error.headers, error.read(), url)

    def get(self, path, headers=None):
        return self.request("GET", path, headers=headers)

    def post(self, path, fields, headers=None):
        return self.request("POST", path, fields=fields, headers=headers)

    def token(self, path):
        """Opens a form page (starts the session) and returns its CSRF token."""
        return csrf_token(self.get(path).body)

    def cookie(self, name):
        return next((c for c in self.jar if c.name == name), None)


def http_login(client, lang, account):
    token = client.token(f"/{lang}/login")
    return client.post(f"/{lang}/login", {"csrf": token, "username": account["username"], "password": account["password"]})


def contact_fields(token, **changes):
    fields = {"csrf": token, "name": "Test Visitor", "email": "visitor@example.com",
              "message": "Hello! This is an automated test message.", "consent": "1", "website": ""}
    fields.update(changes)
    return {key: value for key, value in fields.items() if value is not None}


# ---------------------------------------------------------------------------
# Test server: a copy of public/ with its own config.php and SQLite database
# ---------------------------------------------------------------------------

class Server:
    def __init__(self, name, env="dev", dsn=None):
        self.tmp = Path(tempfile.mkdtemp(prefix=f"anuar-site-{name}-"))
        self.docroot = self.tmp / "public"
        shutil.copytree(PUBLIC, self.docroot, ignore=self._skip_local_files)
        self.port = free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        self.db_path = self.tmp / "test.sqlite"
        self.setup_token = secrets.token_hex(32)
        self.app_secret = secrets.token_hex(32)
        config = {
            "env": env,
            "db_dsn": dsn or "sqlite:" + str(self.db_path),
            "db_user": "",
            "db_pass": "",
            "app_secret": self.app_secret,
            "setup_token": self.setup_token,
            "private_phone": TEST_PHONE,
            "base_url": self.base,
        }
        lines = [f"    {php_string(k)} => {php_string(v)}," for k, v in config.items()]
        (self.docroot / "app" / "config.php").write_text(
            "<?php\ndeclare(strict_types=1);\n// Written by tests/run_tests.py for a temporary test server.\nreturn [\n"
            + "\n".join(lines) + "\n];\n", encoding="utf-8")
        self.log_path = self.tmp / "server.log"
        self._log = open(self.log_path, "w", encoding="utf-8")
        self.proc = subprocess.Popen(
            [PHP, "-S", f"127.0.0.1:{self.port}", "-t", str(self.docroot), str(self.docroot / "index.php")],
            stdout=self._log, stderr=subprocess.STDOUT)
        self._wait_until_ready()

    @staticmethod
    def _skip_local_files(directory, names):
        # Never copy the developer's own config.php or local database into the test server.
        if Path(directory).resolve() == (PUBLIC / "app").resolve():
            return {"config.php", "data"} & set(names)
        return set()

    def _wait_until_ready(self):
        deadline = time.time() + 15
        while time.time() < deadline:
            try:
                Client(self.base).get("/en/")
                return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("php -S did not start: " + self.log())

    def log(self):
        self._log.flush()
        return self.log_path.read_text(encoding="utf-8", errors="replace")

    def stop(self):
        self.proc.terminate()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self._log.close()
        shutil.rmtree(self.tmp, ignore_errors=True)


def create_accounts(server):
    """Creates the owner and the reviewer through setup.php, like the real installation."""
    client = Client(server.base)
    path = f"/setup.php?token={server.setup_token}"
    page = client.get(path)
    if page.status != 200:
        raise RuntimeError(f"setup.php answered {page.status}")
    response = client.post(path, {
        "csrf": csrf_token(page.body),
        "owner_username": OWNER["username"], "owner_password": OWNER["password"],
        "reviewer_username": REVIEWER["username"], "reviewer_password": REVIEWER["password"],
    })
    if response.status != 303:
        raise RuntimeError(f"setup.php POST answered {response.status}: {response.text[:300]}")


# Database helpers (direct SQLite access, used only to check results and to reset test data)

def db_rows(sql, params=()):
    connection = sqlite3.connect(S["server"].db_path)
    try:
        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def db_run(sql, params=()):
    connection = sqlite3.connect(S["server"].db_path)
    try:
        connection.execute(sql, params)
        connection.commit()
    finally:
        connection.close()


def message_count():
    return db_rows("SELECT COUNT(*) FROM messages")[0][0]


def reset_messages():
    """Test fixture: every request comes from 127.0.0.1, so old test messages would count
    towards the rate limit (3 per 10 minutes). Tests that send messages start from an empty table."""
    db_run("DELETE FROM messages")


def send_visitor_message(lang="en", **changes):
    client = Client(S["server"].base)
    token = client.token(f"/{lang}/contact")
    return client.post(f"/{lang}/contact", contact_fields(token, **changes))


# Browser helpers

def browser_page(**options):
    options.setdefault("viewport", {"width": 1280, "height": 800})
    options.setdefault("reduced_motion", "reduce")
    context = S["browser"].new_context(base_url=S["server"].base, **options)
    return context, context.new_page()


def ui_login(page, lang, account):
    page.goto(f"/{lang}/login")
    page.fill("#login-username", account["username"])
    page.fill("#login-password", account["password"])
    page.click("main form button[type=submit]")
    page.wait_for_url(f"**/{lang}/private")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

TESTS = []


def test(test_id, verifies, description):
    def register(function):
        TESTS.append({"id": test_id, "verifies": verifies, "description": description, "run": function})
        return function
    return register


@test("T-01", "AC-01", "Home page in kk/ru/en shows the name, a photo with alt text, the introduction and links to all 6 sections")
def t01():
    problems, evidence = [], []
    context, page = browser_page()
    try:
        for lang in LANGS:
            page.goto(url_path(lang, "home"))
            expect(problems, norm(page.inner_text(".site-name")) == txt(lang, "site.name"), f"{lang}: site name missing in header")
            h1 = norm(page.inner_text("main h1"))
            expect(problems, h1 == norm(txt(lang, "pages.home.h1")), f"{lang}: h1 is '{h1}'")
            img = page.locator("main picture img")
            alt = (img.get_attribute("alt") or "").strip() if img.count() else ""
            expect(problems, img.count() == 1, f"{lang}: photo <img> not found")
            expect(problems, alt == txt(lang, "pages.home.photo_alt"), f"{lang}: photo alt is '{alt}'")
            loaded = page.evaluate("() => { const i = document.querySelector('main picture img'); return !!i && i.complete && i.naturalWidth > 0; }")
            expect(problems, loaded, f"{lang}: photo did not load")
            lead = norm(page.inner_text("main .lead")) if page.locator("main .lead").count() else ""
            expect(problems, lead == norm(txt(lang, "pages.home.lead")), f"{lang}: lead text differs from JSON")
            hrefs = page.eval_on_selector_all("main a", "links => links.map(a => a.getAttribute('href'))")
            missing = [p for p in SECTION_PAGES if url_path(lang, p) not in hrefs]
            expect(problems, not missing, f"{lang}: section links missing: {missing}")
            evidence.append(f"{lang}: h1 '{h1}', alt {len(alt)} chars, {6 - len(missing)}/6 section links")
    finally:
        context.close()
    return finish(problems, evidence)


@test("T-02", "AC-02", "Language switcher opens the same page in the chosen language (en→kk and ru→en on Courses)")
def t02():
    problems, evidence = [], []
    context, page = browser_page()
    try:
        for start, target in (("en", "kk"), ("ru", "en")):
            page.goto(f"/{start}/courses")
            page.click(f'.lang-switch a[hreflang="{target}"]')
            page.wait_for_url(f"**/{target}/courses")
            path = urllib.parse.urlparse(page.url).path
            lang = page.get_attribute("html", "lang")
            h1 = norm(page.inner_text("main h1"))
            nav = [norm(t) for t in page.locator("#site-nav a").all_inner_texts()]
            expected_nav = [txt(target, f"nav.{p}") for p in NAV_PAGES]
            current = page.get_attribute('.lang-switch a[aria-current="true"]', "hreflang")
            expect(problems, path == f"/{target}/courses", f"{start}→{target}: URL is {path}")
            expect(problems, lang == target, f"{start}→{target}: <html lang> is {lang}")
            expect(problems, h1 == norm(txt(target, "pages.courses.h1")), f"{start}→{target}: h1 is '{h1}'")
            expect(problems, nav == expected_nav, f"{start}→{target}: navigation not in {target}: {nav}")
            expect(problems, page.title() == txt(target, "pages.courses.title"), f"{start}→{target}: title is '{page.title()}'")
            expect(problems, current == target, f"{start}→{target}: aria-current on '{current}'")
            evidence.append(f"{start}→{target}: {path}, lang={lang}, h1 '{h1}'")
    finally:
        context.close()
    return finish(problems, evidence)


@test("T-03", "AC-03", "Root / redirects by lang cookie, then browser language, then Kazakh")
def t03():
    problems, evidence = [], []
    base = S["server"].base
    cases = [
        ("Accept-Language ru", {"Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8"}, "/ru/"),
        ("cookie lang=en (+ Accept-Language ru)", {"Cookie": "lang=en", "Accept-Language": "ru-RU,ru;q=0.9"}, "/en/"),
        ("no cookie, no Accept-Language", {}, "/kk/"),
    ]
    for label, headers, expected in cases:
        response = Client(base).get("/", headers=headers)
        got = location_path(response)
        expect(problems, response.status == 302 and got == expected, f"{label}: {response.status} → {got}")
        evidence.append(f"{label}: {response.status} → {got}")
    # The real flow: visiting an English page stores the cookie, then / goes to /en/.
    client = Client(base)
    client.get("/en/courses")
    response = client.get("/", headers={"Accept-Language": "ru-RU,ru;q=0.9"})
    expect(problems, location_path(response) == "/en/", f"after visiting /en/courses: → {location_path(response)}")
    evidence.append(f"after visiting /en/courses (Accept-Language ru): → {location_path(response)}")
    return finish(problems, evidence)


@test("T-04", "AC-04", "Education shows KBTU (programme and year), School-lyceum No. 119, 2013 — 2024 and the UNT score 137 in every language")
def t04():
    problems, evidence = [], []
    for lang in LANGS:
        body = Client(S["server"].base).get(f"/{lang}/education").text
        items = txt(lang, "pages.education.items")
        for item in items:
            for value in [item["title"], item["period"], item["place"]] + item["details"]:
                expect(problems, norm(value) in body, f"{lang}: missing '{value}'")
        periods = [i["period"] for i in items]
        expect(problems, any("2013" in p and "2024" in p for p in periods) and "2013" in body, f"{lang}: 2013 — 2024 not shown")
        expect(problems, "137" in body, f"{lang}: UNT score 137 not shown")
        evidence.append(f"{lang}: {len(items)} entries with all details, periods {periods}, 137 present")
    return finish(problems, evidence)


@test("T-05", "AC-05", "Courses shows all 17 courses with name and description in every language")
def t05():
    problems, evidence = [], []
    context, page = browser_page()
    try:
        for lang in LANGS:
            expected = [(c["name"], c["text"]) for g in txt(lang, "pages.courses.groups") for c in g["items"]]
            expect(problems, len(expected) == 17, f"{lang}: JSON has {len(expected)} courses, not 17")
            page.goto(f"/{lang}/courses")
            shown = page.eval_on_selector_all(
                "main .course-list li",
                "items => items.map(li => [li.querySelector('h3')?.innerText || '', li.querySelector('p')?.innerText || ''])")
            shown = [(norm(n), norm(t)) for n, t in shown]
            missing = [n for n, t in expected if (norm(n), norm(t)) not in shown]
            expect(problems, len(shown) == 17, f"{lang}: {len(shown)} courses on the page")
            expect(problems, not missing, f"{lang}: missing or different: {missing}")
            evidence.append(f"{lang}: {len(shown)}/17 courses with descriptions")
    finally:
        context.close()
    return finish(problems, evidence)


@test("T-06", "AC-06, NFR-01", "No horizontal scrolling at 375×812 and 1280×800 on every public page; at 375 px the Menu button opens and closes the navigation")
def t06():
    problems, checked = [], 0
    for width, height in ((375, 812), (1280, 800)):
        context, page = browser_page(viewport={"width": width, "height": height})
        try:
            for lang in LANGS:
                for name in PUBLIC_PAGES:
                    page.goto(url_path(lang, name))
                    scroll, client = page.evaluate("() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                    expect(problems, scroll <= client, f"{width}px {lang}/{name}: scrollWidth {scroll} > {client}")
                    button, nav = page.locator(".menu-toggle"), page.locator("#site-nav")
                    if width == 375:
                        ok = expect(problems, button.is_visible(), f"375px {lang}/{name}: Menu button not visible")
                        if ok:
                            states = [(button.get_attribute("aria-expanded"), nav.is_visible())]
                            button.click()
                            states.append((button.get_attribute("aria-expanded"), nav.is_visible()))
                            button.click()
                            states.append((button.get_attribute("aria-expanded"), nav.is_visible()))
                            expect(problems, states == [("false", False), ("true", True), ("false", False)],
                                   f"375px {lang}/{name}: menu states (aria-expanded, nav visible) {states}")
                            expect(problems, button.get_attribute("aria-controls") == "site-nav", f"375px {lang}/{name}: aria-controls missing")
                    else:
                        expect(problems, not button.is_visible() and nav.is_visible(), f"1280px {lang}/{name}: nav should be visible without Menu button")
                    checked += 1
        finally:
            context.close()
    return finish(problems, [f"{checked} page views (9 pages × 3 languages × 2 widths) without horizontal scroll",
                             "menu toggles aria-expanded false→true→false and nav hidden→visible→hidden at 375 px"])


@test("T-07", "AC-07", "Empty or invalid contact form: messages in the page language (with JavaScript), HTTP 422 for a direct POST (without JavaScript); nothing stored")
def t07():
    problems, evidence = [], []
    before = message_count()
    context, page = browser_page()
    try:
        for lang in LANGS:
            form = lambda key: txt(lang, f"form.{key}")
            page.goto(f"/{lang}/contact")
            page.click("form[data-validate] button[type=submit]")
            page.wait_for_selector("#error-summary", state="visible", timeout=3000)
            errors = {f: norm(page.inner_text(f"#contact-{f}-error")) for f in ("name", "email", "message", "consent")}
            expected = {"name": form("required"), "email": form("required"), "message": form("required"), "consent": form("consent_required")}
            expect(problems, errors == expected, f"{lang} JS empty: {errors}")
            expect(problems, norm(page.inner_text("#error-summary h3")) == form("errors_heading"), f"{lang} JS: summary heading wrong")
            expect(problems, page.get_attribute("#contact-name", "aria-invalid") == "true", f"{lang} JS: aria-invalid not set")
            page.fill("#contact-name", "A")
            page.fill("#contact-email", "not-an-email")
            page.fill("#contact-message", "short")
            page.click("form[data-validate] button[type=submit]")
            page.wait_for_timeout(300)
            errors = {f: norm(page.inner_text(f"#contact-{f}-error")) for f in ("name", "email", "message")}
            expected = {"name": form("too_short").replace("{min}", "2"), "email": form("invalid_email"),
                        "message": form("too_short").replace("{min}", "10")}
            expect(problems, errors == expected, f"{lang} JS invalid: {errors}")
            expect(problems, page.url.endswith(f"/{lang}/contact") and page.locator('[role="status"]').count() == 0,
                   f"{lang} JS: form was submitted ({page.url})")
            evidence.append(f"{lang}: JS messages in {lang}")

            client = Client(S["server"].base)
            token = client.token(f"/{lang}/contact")
            empty = client.post(f"/{lang}/contact", {"csrf": token, "name": "", "email": "", "message": ""})
            expect(problems, empty.status == 422, f"{lang} POST empty: HTTP {empty.status}")
            expect(problems, form("required") in empty.text and form("errors_heading") in empty.text, f"{lang} POST empty: messages missing")
            bad = client.post(f"/{lang}/contact", {"csrf": token, "name": "A", "email": "not-an-email", "message": "short"})
            for message in (form("invalid_email"), form("too_short").replace("{min}", "2"),
                            form("too_short").replace("{min}", "10"), form("consent_required")):
                expect(problems, message in bad.text, f"{lang} POST invalid: missing '{message}'")
            expect(problems, bad.status == 422, f"{lang} POST invalid: HTTP {bad.status}")
            expect(problems, 'value="not-an-email"' in bad.body, f"{lang} POST invalid: old value not kept")
            evidence.append(f"{lang}: POST empty → {empty.status}, invalid → {bad.status}")
    finally:
        context.close()
    after = message_count()
    expect(problems, after == before, f"messages stored: {before} → {after}")
    evidence.append(f"rows {before} → {after}")
    return finish(problems, evidence)


@test("T-08", "AC-08, NFR-04", "A valid message (browser, Russian page) shows the success message and adds exactly one row; the IP is stored only as a hash")
def t08():
    problems = []
    reset_messages()
    context, page = browser_page()
    try:
        page.goto("/ru/contact")
        page.fill("#contact-name", "Тест Тестов")
        page.fill("#contact-email", "test.visitor@example.com")
        page.fill("#contact-message", "Здравствуйте! Это автоматическое тестовое сообщение.")
        page.check("#contact-consent")
        with page.expect_navigation():          # POST, then 303 back to /ru/contact
            page.click("form[data-validate] button[type=submit]")
        expect(problems, page.url.endswith("/ru/contact"), f"after sending: {page.url}")
        status = norm(page.inner_text('[role="status"]'))
        expect(problems, status == txt("ru", "pages.contact.success"), f"status box: '{status}'")
    finally:
        context.close()
    rows = db_rows("SELECT name, email, body, lang, ip_hash FROM messages")
    expect(problems, len(rows) == 1, f"{len(rows)} rows stored")
    if rows:
        name, email, body, lang, ip_hash = rows[0]
        expect(problems, (name, email, lang) == ("Тест Тестов", "test.visitor@example.com", "ru"), f"stored row {rows[0][:4]}")
        expect(problems, re.fullmatch(r"[0-9a-f]{64}", ip_hash or "") is not None, "ip_hash is not a SHA-256 HMAC")
        expect(problems, not any("127.0.0.1" in str(v) for v in rows[0]), "raw IP address stored")
    return finish(problems, [f"status box '{status}'", f"{len(rows)} row, lang=ru, ip_hash = 64 hex characters, no raw IP"])


@test("T-09", "AC-09", "Honeypot filled → nothing stored; the fourth valid message within 10 minutes → rate-limit message, nothing stored")
def t09():
    problems = []
    reset_messages()
    client = Client(S["server"].base)
    token = client.token("/en/contact")
    bot = client.post("/en/contact", contact_fields(token, website="https://spam.example"))
    expect(problems, bot.status == 303 and location_path(bot) == "/en/contact", f"honeypot: {bot.status} → {location_path(bot)}")
    expect(problems, message_count() == 0, "honeypot message was stored")
    statuses = [client.post("/en/contact", contact_fields(token, name=f"Visitor {i}")).status for i in (1, 2, 3)]
    expect(problems, statuses == [303, 303, 303] and message_count() == 3, f"three valid messages: {statuses}, rows {message_count()}")
    fourth = client.post("/en/contact", contact_fields(token, name="Visitor 4"))
    expect(problems, txt("en", "form.rate_limited") in fourth.text, f"fourth message: rate-limit text missing (HTTP {fourth.status})")
    expect(problems, message_count() == 3, f"fourth message stored (rows {message_count()})")
    return finish(problems, [f"honeypot → {bot.status} fake success, 0 rows", f"3 valid → {statuses}",
                             f"4th → HTTP {fourth.status} with form.rate_limited, rows stay 3"])


@test("T-10", "AC-10", "Wrong password → generic error; after 5 failures the correct password is rejected with the lock message")
def t10():
    problems = []
    client = Client(S["server"].base)
    invalid = txt("en", "pages.login.error_invalid")
    wrong = http_login(client, "en", {"username": REVIEWER["username"], "password": "wrong-password-1"})
    unknown = http_login(Client(S["server"].base), "en", {"username": "nobody_here", "password": "wrong-password"})
    expect(problems, invalid in wrong.text and wrong.status != 303, f"wrong password: HTTP {wrong.status}, generic error missing")
    expect(problems, invalid in unknown.text, "unknown user: generic error missing (same text expected)")
    try:
        for attempt in range(2, 6):
            http_login(client, "en", {"username": REVIEWER["username"], "password": f"wrong-password-{attempt}"})
        locked = http_login(client, "en", REVIEWER)
        expect(problems, txt("en", "pages.login.error_locked") in locked.text, f"6th attempt with correct password: HTTP {locked.status}, no lock message")
        expect(problems, locked.status != 303, "6th attempt with correct password logged in")
        private = client.get("/en/private")
        expect(problems, private.status == 303, f"/en/private after lock: HTTP {private.status}")
    finally:
        db_run("DELETE FROM login_attempts")   # fixture clean-up so later tests can log in as reviewer
    return finish(problems, [f"wrong password → HTTP {wrong.status} '{invalid}'", "unknown user → same text",
                             f"after 5 failures correct password → HTTP {locked.status} '{txt('en', 'pages.login.error_locked')}'"])


@test("T-11", "AC-11", "Owner login shows the phone and the inbox; deleting a message removes it")
def t11():
    problems = []
    reset_messages()
    send_visitor_message(name="Visitor <b>T11</b>")
    client = Client(S["server"].base)
    login = http_login(client, "en", OWNER)
    expect(problems, login.status == 303 and location_path(login) == "/en/private", f"login: {login.status} → {location_path(login)}")
    page = client.get("/en/private")
    expect(problems, page.status == 200, f"/en/private: HTTP {page.status}")
    expect(problems, TEST_PHONE in page.text, "phone not shown")
    expect(problems, txt("en", "pages.private.inbox_heading") in page.text, "inbox heading missing")
    expect(problems, "&lt;b&gt;T11&lt;/b&gt;" in page.body and "<b>T11</b>" not in page.body, "message not shown or not escaped")
    ids = re.findall(r'name="id" value="(\d+)"', page.body)
    expect(problems, len(ids) == 1, f"{len(ids)} delete buttons")
    if ids:
        deleted = client.post("/en/private/delete", {"csrf": csrf_token(page.body), "id": ids[0]})
        expect(problems, deleted.status == 303 and location_path(deleted) == "/en/private", f"delete: {deleted.status} → {location_path(deleted)}")
        expect(problems, message_count() == 0, f"rows after delete: {message_count()}")
        after = client.get("/en/private")
        expect(problems, txt("en", "pages.private.inbox_deleted") in after.text and txt("en", "pages.private.inbox_empty") in after.text, "deleted/empty notice missing")
        expect(problems, "T11" not in after.body, "deleted message still shown")
        again = client.get("/en/private")
        expect(problems, txt("en", "pages.private.inbox_deleted") not in again.text, "deleted notice shown again after reload")
    return finish(problems, ["owner sees phone and inbox (HTML in the message escaped)", "delete → 303 /en/private with a one-time notice, row removed, inbox empty"])


@test("T-12", "AC-12, NFR-04", "Anonymous GET /{lang}/private → 303 to the login page; the response contains no private data")
def t12():
    problems, evidence = [], []
    for lang in LANGS:
        response = Client(S["server"].base).get(f"/{lang}/private")
        expect(problems, response.status == 303 and location_path(response) == f"/{lang}/login", f"{lang}: {response.status} → {location_path(response)}")
        expect(problems, TEST_PHONE not in response.body and "tel:" not in response.body and "7000000000" not in response.body, f"{lang}: phone in response")
        evidence.append(f"{lang}: {response.status} → {location_path(response)}, body {len(response.body)} bytes without phone")
    for lang in LANGS:
        for name in PUBLIC_PAGES:
            body = Client(S["server"].base).get(url_path(lang, name)).body
            expect(problems, TEST_PHONE not in body and "tel:" not in body, f"{lang}/{name}: phone on a public page")
    evidence.append("phone absent from all 27 public pages")
    return finish(problems, evidence)


@test("T-13", "AC-13", "Reviewer sees the phone but no inbox; POST /en/private/delete → 403 and nothing is deleted")
def t13():
    problems = []
    reset_messages()
    send_visitor_message(name="Visitor T13-marker")
    client = Client(S["server"].base)
    login = http_login(client, "en", REVIEWER)
    expect(problems, login.status == 303, f"reviewer login: HTTP {login.status}")
    page = client.get("/en/private")
    expect(problems, TEST_PHONE in page.text, "phone not shown to reviewer")
    expect(problems, txt("en", "pages.private.inbox_owner_only") in page.text, "inbox_owner_only text missing")
    expect(problems, "T13-marker" not in page.body and 'name="id"' not in page.body, "reviewer can see inbox messages")
    message_id = db_rows("SELECT id FROM messages")[0][0]
    delete = client.post("/en/private/delete", {"csrf": csrf_token(page.body), "id": str(message_id)})
    expect(problems, delete.status == 403, f"reviewer delete: HTTP {delete.status}")
    expect(problems, txt("en", "errors.403.h1") in delete.text, "403 page text missing")
    expect(problems, message_count() == 1, "message was deleted by reviewer")
    return finish(problems, ["reviewer sees phone and 'inbox_owner_only'", f"delete → HTTP {delete.status} '{txt('en', 'errors.403.h1')}'", "row kept"])


@test("T-14", "AC-14", "Privacy page is linked in the footer and next to the form; all its sections are shown in every language")
def t14():
    problems, evidence = [], []
    context, page = browser_page()
    try:
        for lang in LANGS:
            privacy = url_path(lang, "privacy")
            page.goto(f"/{lang}/contact")
            expect(problems, page.locator(f'footer a[href="{privacy}"]').count() == 1, f"{lang}: no footer link")
            expect(problems, page.locator(f'label[for="contact-consent"] a[href="{privacy}"]').count() == 1, f"{lang}: no link next to the form")
            page.click(f'footer a[href="{privacy}"]')
            page.wait_for_url(f"**{privacy}")
            expect(problems, norm(page.inner_text("main h1")) == txt(lang, "pages.privacy.h1"), f"{lang}: privacy h1 wrong")
            headings = [norm(h) for h in page.locator("main h2").all_inner_texts()]
            expected = [norm(s["heading"]) for s in txt(lang, "pages.privacy.sections")]
            expect(problems, headings == expected, f"{lang}: headings {headings}")
            main = norm(page.inner_text("main"))
            missing = [p[:40] for s in txt(lang, "pages.privacy.sections") for p in s["paragraphs"] if norm(p) not in main]
            expect(problems, not missing, f"{lang}: paragraphs missing {missing}")
            evidence.append(f"{lang}: footer + form links, {len(headings)} sections")
        for lang in LANGS:
            for name in PUBLIC_PAGES:
                body = Client(S["server"].base).get(url_path(lang, name)).body
                footer = body.split('<footer', 1)[-1]
                expect(problems, f'href="{url_path(lang, "privacy")}"' in footer, f"{lang}/{name}: no privacy link in footer")
        evidence.append("footer privacy link on all 27 public pages")
    finally:
        context.close()
    return finish(problems, evidence)


@test("T-15", "AC-15, FR-12", "Unknown page → 404 in the current language with a link home; unknown language → 404 in English")
def t15():
    problems, evidence = [], []
    cases = [("/en/unknown-page", "en"), ("/xx/", "en"), ("/xx/courses", "en"), ("/kk/unknown-page", "kk")]
    for path, lang in cases:
        response = Client(S["server"].base).get(path)
        expect(problems, response.status == 404, f"{path}: HTTP {response.status}")
        expect(problems, f'<html lang="{lang}">' in response.body, f"{path}: not rendered in {lang}")
        expect(problems, txt(lang, "errors.404.h1") in response.text and txt(lang, "errors.404.text") in response.text, f"{path}: 404 text missing")
        expect(problems, f'href="/{lang}/"' in response.body and txt(lang, "errors.404.home") in response.text, f"{path}: link home missing")
        evidence.append(f"{path} → {response.status} ({lang})")
    return finish(problems, evidence)


@test("T-16", "NFR-02", "Every navigation link on every page returns 200; the current item has aria-current=\"page\"")
def t16():
    problems, status_cache = [], {}
    client = Client(S["server"].base)
    for lang in LANGS:
        expected_links = [url_path(lang, p) for p in NAV_PAGES]
        for name in PUBLIC_PAGES:
            body = client.get(url_path(lang, name)).body
            nav = re.search(r'<nav id="site-nav"[^>]*>(.*?)</nav>', body, re.S)
            links = re.findall(r'<a href="([^"]+)"([^>]*)>', nav.group(1) if nav else "")
            hrefs = [href for href, _ in links]
            current = [href for href, attrs in links if 'aria-current="page"' in attrs]
            expect(problems, hrefs == expected_links, f"{lang}/{name}: nav links {hrefs}")
            want = [url_path(lang, name)] if name in NAV_PAGES else []
            expect(problems, current == want, f"{lang}/{name}: aria-current on {current}, expected {want}")
            for href in hrefs:
                if href not in status_cache:
                    status_cache[href] = Client(S["server"].base).get(href).status
                expect(problems, status_cache[href] == 200, f"{href}: HTTP {status_cache[href]}")
    return finish(problems, [f"27 pages × 7 nav links, {len(status_cache)} distinct links all 200",
                             "exactly the current item has aria-current=page (none on privacy/login)"])


@test("T-17", "NFR-04, NFR-02", "Every internal link and asset on every page returns 200; no request goes to another origin")
def t17():
    problems, internal, external, foreign_requests = [], set(), set(), []
    base = S["server"].base
    context, page = browser_page()
    context.on("request", lambda r: foreign_requests.append(r.url) if not (r.url.startswith(base) or r.url.startswith("data:")) else None)
    collect = """() => {
        const urls = [];
        const add = (raw, el) => { if (raw && !raw.startsWith('#')) urls.push(new URL(raw, document.baseURI).href); };
        document.querySelectorAll('a[href], link[href]').forEach(el => add(el.getAttribute('href')));
        document.querySelectorAll('script[src], img[src]').forEach(el => add(el.getAttribute('src')));
        document.querySelectorAll('[srcset]').forEach(el => el.getAttribute('srcset').split(',')
            .forEach(part => add(part.trim().split(/\\s+/)[0])));
        return urls;
    }"""
    try:
        paths = [url_path(lang, name) for lang in LANGS for name in PUBLIC_PAGES] + ["/en/unknown-page"]
        for path in paths:
            page.goto(path)
            page.wait_for_load_state("load")
            for url in page.evaluate(collect):
                url = url.split("#")[0]
                (internal if url.startswith(base) else external).add(url)
    finally:
        context.close()
    for url in sorted(internal):
        status = Client(base).get(url).status
        expect(problems, status == 200, f"{url[len(base):]}: HTTP {status}")
    expect(problems, not foreign_requests, f"requests to other origins: {sorted(set(foreign_requests))[:5]}")
    return finish(problems, [f"{len(paths)} pages, {len(internal)} distinct internal URLs all 200",
                             f"0 requests to other origins (external links only, not loaded: {len(external)})"])


A11Y_STRUCTURE_JS = """() => {
    const fields = [...document.querySelectorAll('input, textarea, select')]
        .filter(el => el.type !== 'hidden' && !el.closest('[aria-hidden="true"]'));
    const unlabelled = fields.filter(el => {
        if (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') || el.closest('label')) return false;
        return !(el.id && document.querySelector('label[for="' + CSS.escape(el.id) + '"]'));
    }).map(el => el.name || el.id || el.outerHTML.slice(0, 40));
    const first = document.querySelector('body a');
    const target = first && first.getAttribute('href') || '';
    return {
        lang: document.documentElement.getAttribute('lang'),
        h1: document.querySelectorAll('h1').length,
        noAlt: [...document.images].filter(i => !(i.getAttribute('alt') || '').trim()).map(i => i.src),
        unlabelled,
        skipHref: target,
        skipTargetExists: target.startsWith('#') && !!document.getElementById(target.slice(1)),
        header: document.querySelectorAll('header').length,
        nav: document.querySelectorAll('nav').length,
        unlabelledNav: [...document.querySelectorAll('nav')].filter(n => !n.getAttribute('aria-label')).length,
        main: document.querySelectorAll('main').length,
        footer: document.querySelectorAll('footer').length,
    };
}"""

CONTRAST_JS = """() => {
    const parse = c => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null;
        const p = m[1].split(/[\\s,\\/]+/).filter(Boolean).map(parseFloat); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
    const lum = rgb => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
        return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2]); };
    const background = el => {               // blend all background layers up to the first opaque one
        const layers = [];
        for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor);
            if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; } }
        let base = [255, 255, 255];
        for (let i = layers.length - 1; i >= 0; i--) { const c = layers[i]; base = [0, 1, 2].map(k => c[k] * c[3] + base[k] * (1 - c[3])); }
        return base;
    };
    const failures = []; let min = 99, checked = 0; const seen = new Set();
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
        const node = walker.currentNode, el = node.parentElement;
        if (!node.textContent.trim() || !el || seen.has(el)) continue;
        seen.add(el);
        const style = getComputedStyle(el);
        if (!el.getClientRects().length || style.visibility === 'hidden') continue;
        const bg = background(el), fg = parse(style.color);
        const color = [0, 1, 2].map(k => fg[k] * fg[3] + bg[k] * (1 - fg[3]));
        const a = lum(color), b = lum(bg), ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
        checked++; min = Math.min(min, ratio);
        if (ratio < 4.5) failures.push(el.tagName.toLowerCase() + '.' + el.className + ' "' + node.textContent.trim().slice(0, 30) + '" ' + ratio.toFixed(2));
    }
    return {checked, min, failures};
}"""


@test("T-18", "NFR-03", "Accessibility on every page: html lang, one h1, alt texts, labels, skip link first in Tab order, landmarks, contrast ≥ 4.5:1 in light and dark theme")
def t18():
    problems, pages_checked, min_ratio, texts_checked = [], 0, {"light": 99, "dark": 99}, 0
    # Public pages and the 404 page first (logged out), then the private area (logged in as owner).
    visits = [(lang, name) for lang in LANGS for name in PUBLIC_PAGES + ["404"]] + [(lang, "private") for lang in LANGS]
    for theme in ("light", "dark"):
        context, page = browser_page(color_scheme=theme)
        try:
            for lang, name in visits:
                if name == "private" and lang == LANGS[0]:
                    ui_login(page, lang, OWNER)
                path = f"/{lang}/unknown-page" if name == "404" else url_path(lang, name)
                page.goto(path)
                where = f"{theme} {lang}/{name}"
                if theme == "light":
                    info = page.evaluate(A11Y_STRUCTURE_JS)
                    expect(problems, info["lang"] == lang, f"{where}: html lang={info['lang']}")
                    expect(problems, info["h1"] == 1, f"{where}: {info['h1']} h1 elements")
                    expect(problems, not info["noAlt"], f"{where}: images without alt {info['noAlt']}")
                    expect(problems, not info["unlabelled"], f"{where}: fields without label {info['unlabelled']}")
                    expect(problems, info["skipTargetExists"], f"{where}: skip link target {info['skipHref']} missing")
                    expect(problems, info["header"] >= 1 and info["nav"] >= 1 and info["main"] == 1 and info["footer"] >= 1,
                           f"{where}: landmarks {info}")
                    expect(problems, info["unlabelledNav"] == 0, f"{where}: nav without aria-label")
                    page.keyboard.press("Tab")
                    focused = page.evaluate("() => document.activeElement.className + '|' + document.activeElement.getAttribute('href')")
                    expect(problems, focused == "skip-link|#main", f"{where}: first Tab focuses '{focused}'")
                    box = page.locator(".skip-link").bounding_box()
                    expect(problems, box is not None and box["y"] >= 0, f"{where}: focused skip link not visible")
                contrast = page.evaluate(CONTRAST_JS)
                texts_checked += contrast["checked"]
                min_ratio[theme] = min(min_ratio[theme], contrast["min"])
                expect(problems, not contrast["failures"], f"{where}: low contrast {contrast['failures'][:3]}")
                pages_checked += 1
        finally:
            context.close()
    return finish(problems, [f"{pages_checked} page views (11 pages × 3 languages × 2 themes)",
                             f"{texts_checked} text elements, lowest contrast light {min_ratio['light']:.2f}:1, dark {min_ratio['dark']:.2f}:1",
                             "one h1, alt, labels (honeypot excluded: aria-hidden), landmarks, Tab → skip link on every page"])


@test("T-19", "NFR-05", "Security headers on every response; app/ files are not served; session cookie HttpOnly + SameSite=Lax (+ Secure, HSTS over HTTPS)")
def t19():
    problems, evidence = [], []
    base = S["server"].base
    owner = Client(base)
    http_login(owner, "en", OWNER)
    responses = {path: Client(base).get(path) for path in ("/", "/en/", "/kk/courses", "/en/contact", "/en/login", "/en/unknown-page", "/en/private")}
    responses["/en/private (owner)"] = owner.get("/en/private")
    for path, response in responses.items():
        csp = response.header("Content-Security-Policy")
        expect(problems, "frame-ancestors 'none'" in csp and "default-src 'self'" in csp and "script-src 'self'" in csp, f"{path}: CSP '{csp}'")
        expect(problems, "unsafe-inline" not in csp, f"{path}: CSP allows unsafe-inline")
        expect(problems, response.header("X-Content-Type-Options") == "nosniff", f"{path}: nosniff missing")
        expect(problems, response.header("Referrer-Policy") == "strict-origin-when-cross-origin", f"{path}: Referrer-Policy missing")
        expect(problems, "camera=()" in response.header("Permissions-Policy"), f"{path}: Permissions-Policy missing")
        expect(problems, not response.header("X-Powered-By"), f"{path}: X-Powered-By reveals PHP version")
        expect(problems, not response.header("Strict-Transport-Security"), f"{path}: HSTS sent over plain HTTP")
    evidence.append(f"{len(responses)} responses with CSP (frame-ancestors 'none'), nosniff, Referrer-Policy, Permissions-Policy")
    for path in ("/en/contact", "/en/login", "/en/private (owner)"):
        expect(problems, "no-store" in responses[path].header("Cache-Control"), f"{path}: Cache-Control no-store missing")
    server = S["server"]
    for path in ("/app/content/en.json", "/app/config.php", "/app/config.example.php", "/app/bootstrap.php", "/app/lib/db.php",
                 "/app/templates/layout.php", "/assets/../app/config.php", "/assets/%2e%2e/app/config.php", "/app/"):
        response = Client(base).get(path)
        leaked = server.setup_token in response.body or server.app_secret in response.body or '"meta"' in response.body or "<?php" in response.body
        expect(problems, response.status in (403, 404) and not leaked, f"{path}: HTTP {response.status}, leaked={leaked}")
    evidence.append("app/ files (json, config.php, code, traversal) → 404 without content under php -S (on Apache app/.htaccess answers 403 first — launch check D-07)")
    contact = Client(base).get("/en/contact")
    session = next((c for c in contact.header_all("Set-Cookie") if c.startswith("AZSESS=")), "")
    expect(problems, "httponly" in session.lower() and "samesite=lax" in session.lower(), f"session cookie flags: '{session}'")
    lang_cookie = next((c for c in contact.header_all("Set-Cookie") if c.startswith("lang=")), "")
    expect(problems, "samesite=lax" in lang_cookie.lower(), f"lang cookie: '{lang_cookie}'")
    https = Client(base).get("/en/contact", headers={"X-Forwarded-Proto": "https"})
    secure = next((c for c in https.header_all("Set-Cookie") if c.startswith("AZSESS=")), "")
    expect(problems, "secure" in secure.lower(), f"session cookie over HTTPS not Secure: '{secure}'")
    expect(problems, https.header("Strict-Transport-Security").startswith("max-age=31536000"), "HSTS missing over HTTPS")
    evidence.append(f"session cookie: {session.split(';', 1)[1].strip() if ';' in session else session}; over HTTPS: + Secure, HSTS")
    root_rules = (PUBLIC / ".htaccess").read_text(encoding="utf-8")
    app_rules = (PUBLIC / "app" / ".htaccess").read_text(encoding="utf-8")
    expect(problems, "X-Forwarded-Proto" in root_rules and "R=301" in root_rules, ".htaccess: HTTPS redirect rule missing")
    expect(problems, "Require all denied" in app_rules and "Deny from all" in app_rules, "app/.htaccess: deny rules missing")
    evidence.append("static check: .htaccess HTTPS redirect and app/.htaccess deny all present (Apache not run)")
    return finish(problems, evidence)


@test("T-20", "NFR-05", "POSTs without a valid CSRF token are rejected and change nothing (contact, login, delete, logout)")
def t20():
    problems = []
    reset_messages()
    send_visitor_message(name="CSRF check")
    base = S["server"].base
    visitor = Client(base)
    visitor.get("/en/contact")
    for label, token in (("no token", None), ("wrong token", "0" * 64)):
        response = visitor.post("/en/contact", contact_fields(token))
        expect(problems, response.status == 403 and txt("en", "form.error_csrf") in response.text, f"contact {label}: HTTP {response.status}")
    expect(problems, message_count() == 1, f"contact without token stored a message (rows {message_count()})")
    attacker = Client(base)
    attacker.get("/en/login")
    login = attacker.post("/en/login", {"username": OWNER["username"], "password": OWNER["password"]})
    expect(problems, login.status == 403, f"login without token: HTTP {login.status}")
    expect(problems, attacker.get("/en/private").status == 303, "login without token created a session")
    owner = Client(base)
    http_login(owner, "en", OWNER)
    message_id = str(db_rows("SELECT id FROM messages")[0][0])
    delete = owner.post("/en/private/delete", {"id": message_id})
    expect(problems, delete.status == 403 and message_count() == 1, f"delete without token: HTTP {delete.status}, rows {message_count()}")
    logout = owner.post("/en/logout", {})
    expect(problems, logout.status == 403 and owner.get("/en/private").status == 200, f"logout without token: HTTP {logout.status}")
    return finish(problems, [f"contact → 403 form.error_csrf, rows unchanged", f"login → {login.status}, no session",
                             f"delete → {delete.status}, row kept", f"logout → {logout.status}, still logged in"])


@test("T-21", "NFR-06", "Home page transfer size < 300 KB (desktop and phone); CSS + JS < 30 KB")
def t21():
    problems, evidence = [], []
    for label, options in (("1280×800 @1x", {"viewport": {"width": 1280, "height": 800}}),
                           ("375×812 @3x", {"viewport": {"width": 375, "height": 812}, "device_scale_factor": 3, "is_mobile": True})):
        context, page = browser_page(**options)
        responses = []
        page.on("response", lambda response: responses.append(response))
        try:
            page.goto("/en/", wait_until="load")
            page.wait_for_timeout(300)
            total = code = 0
            for response in responses:
                sizes = response.request.sizes()
                size = sizes["responseBodySize"] + sizes["responseHeadersSize"]
                total += size
                if response.url.endswith((".css", ".js")):
                    code += sizes["responseBodySize"]
        finally:
            context.close()
        expect(problems, total < 300 * 1024, f"{label}: {total / 1024:.1f} KB")
        expect(problems, code < 30 * 1024, f"{label}: CSS+JS {code / 1024:.1f} KB")
        evidence.append(f"{label}: {len(responses)} requests, {total / 1024:.1f} KB, CSS+JS {code / 1024:.1f} KB")
    on_disk = sum(f.stat().st_size for f in (PUBLIC / "assets").rglob("*") if f.suffix in (".css", ".js"))
    expect(problems, on_disk < 30 * 1024, f"CSS+JS files on disk {on_disk / 1024:.1f} KB")
    evidence.append(f"all CSS+JS files on disk {on_disk / 1024:.1f} KB")
    return finish(problems, evidence)


def key_paths(node, prefix=""):
    """All key paths of a JSON value, e.g. 'pages.courses.groups.0.items.3.name'."""
    if isinstance(node, dict):
        items = node.items()
    elif isinstance(node, list):
        items = enumerate(node)
    else:
        return {prefix: node}
    paths = {}
    for key, value in items:
        paths.update(key_paths(value, f"{prefix}.{key}" if prefix else str(key)))
    return paths


@test("T-22", "NFR-07", "kk/ru/en JSON files have identical keys (and the same {placeholders}); php -l is clean and every PHP file declares strict_types")
def t22():
    problems, evidence = [], []
    paths = {lang: key_paths(json.loads((CONTENT / f"{lang}.json").read_text(encoding="utf-8"))) for lang in LANGS}
    for lang in ("kk", "ru"):
        missing = sorted(set(paths["en"]) - set(paths[lang]))
        extra = sorted(set(paths[lang]) - set(paths["en"]))
        expect(problems, not missing and not extra, f"{lang}.json: missing {missing[:5]}, extra {extra[:5]}")
        for key, value in paths["en"].items():
            if key in paths[lang] and isinstance(value, str):
                want = sorted(re.findall(r"\{[a-z_]+\}", value))
                got = sorted(re.findall(r"\{[a-z_]+\}", str(paths[lang][key])))
                expect(problems, want == got, f"{lang}.json {key}: placeholders {got}, en has {want}")
        empty = [k for k, v in paths[lang].items() if isinstance(v, str) and not v.strip() and str(paths["en"].get(k, "x")).strip()]
        expect(problems, not empty, f"{lang}.json: empty texts {empty[:5]}")
    evidence.append(f"{len(paths['en'])} key paths identical in kk/ru/en, placeholders match")
    php_files = sorted(PUBLIC.rglob("*.php"))
    for file in php_files:
        if file.name == "config.php":
            continue                       # the developer's local secrets file is not part of the code
        lint = subprocess.run([PHP, "-l", str(file)], capture_output=True, text=True)
        expect(problems, lint.returncode == 0, f"php -l {file.relative_to(ROOT)}: {lint.stdout.strip() or lint.stderr.strip()}")
        expect(problems, "declare(strict_types=1);" in file.read_text(encoding="utf-8"), f"{file.relative_to(ROOT)}: no strict_types")
    evidence.append(f"php -l clean and strict_types in {len([f for f in php_files if f.name != 'config.php'])} PHP files")
    return finish(problems, evidence)


@test("T-23", "NFR-08", "With a broken database: public pages still work; a contact POST shows form.error_generic without SQL details; the error is logged")
def t23():
    problems, evidence = [], []
    broken = Server("broken-db", env="prod", dsn="mysql:host=127.0.0.1;port=9;dbname=missing;charset=utf8mb4")
    try:
        statuses = [Client(broken.base).get(url_path(lang, name)).status for lang in LANGS for name in PUBLIC_PAGES]
        expect(problems, all(s == 200 for s in statuses), f"public pages: {statuses}")
        evidence.append(f"{statuses.count(200)}/{len(statuses)} public pages 200")
        for lang in ("en", "kk"):
            client = Client(broken.base)
            token = client.token(f"/{lang}/contact")
            response = client.post(f"/{lang}/contact", contact_fields(token, name="DB down test"))
            expect(problems, txt(lang, "form.error_generic") in response.text, f"{lang} contact: error_generic missing (HTTP {response.status})")
            leak = SQL_LEAK_PATTERN.search(response.body)
            expect(problems, leak is None, f"{lang} contact: technical text '{leak.group(0) if leak else ''}' in HTML")
            expect(problems, 'value="DB down test"' in response.body, f"{lang} contact: values not kept")
            evidence.append(f"{lang} contact POST → HTTP {response.status} with form.error_generic, no SQL text")
        client = Client(broken.base)
        login = client.post("/en/login", {"csrf": client.token("/en/login"), "username": "a", "password": "b"})
        leak = SQL_LEAK_PATTERN.search(login.body)
        expect(problems, login.status == 500 and txt("en", "errors.500.h1") in login.text and leak is None, f"login: HTTP {login.status}, leak {leak}")
        evidence.append(f"login POST → HTTP {login.status} 500 page, no SQL text")
        time.sleep(0.2)
        expect(problems, "PDOException" in broken.log(), "database error not logged")
        evidence.append("PDOException written to the server log")
    finally:
        broken.stop()
    return finish(problems, evidence)


@test("T-24", "NFR-09", "UTF-8 everywhere (Content-Type charset, <meta charset>), correct html lang, Kazakh letters ә ғ қ ң ө ұ ү і shown")
def t24():
    problems, kazakh_text = [], ""
    for lang in LANGS:
        for name in PUBLIC_PAGES:
            response = Client(S["server"].base).get(url_path(lang, name))
            expect(problems, "charset=utf-8" in response.header("Content-Type").lower(), f"{lang}/{name}: Content-Type '{response.header('Content-Type')}'")
            expect(problems, '<meta charset="utf-8">' in response.body.lower(), f"{lang}/{name}: no <meta charset>")
            expect(problems, f'<html lang="{lang}">' in response.body, f"{lang}/{name}: wrong html lang")
            if lang == "kk":
                kazakh_text += response.text
    counts = {letter: kazakh_text.count(letter) + kazakh_text.count(letter.upper()) for letter in KAZAKH_LETTERS}
    missing = [letter for letter, count in counts.items() if count == 0]
    expect(problems, not missing, f"Kazakh letters missing on kk pages: {missing}")
    css = (PUBLIC / "assets" / "css" / "style.css").read_text(encoding="utf-8")
    expect(problems, "system-ui" in css and "sans-serif" in css, "system font stack missing")
    return finish(problems, ["27 pages: Content-Type charset=utf-8, <meta charset=\"utf-8\">, correct html lang",
                             "kk pages letters: " + ", ".join(f"{k}×{v}" for k, v in counts.items())])


@test("T-25", "NFR-05", "setup.php refuses a missing or wrong token, locks itself once accounts exist, and passwords are stored as bcrypt hashes")
def t25():
    problems = []
    server = S["server"]
    for label, path in (("no token", "/setup.php"), ("wrong token", "/setup.php?token=" + "0" * 64),
                        ("correct token after setup", f"/setup.php?token={server.setup_token}")):
        response = Client(server.base).get(path)
        expect(problems, response.status == 403 and "<form" not in response.body, f"{label}: HTTP {response.status}")
    rows = db_rows("SELECT username, role, password_hash FROM users ORDER BY id")
    expect(problems, [(u, r) for u, r, _ in rows] == [(OWNER["username"], "owner"), (REVIEWER["username"], "reviewer")], f"users {rows}")
    expect(problems, all(h.startswith("$2y$") and OWNER["password"] not in h and REVIEWER["password"] not in h for _, _, h in rows), "passwords not bcrypt-hashed")
    return finish(problems, ["no/wrong/correct token → 403 without form", "2 users (owner, reviewer), bcrypt $2y$ hashes"])


@test("T-26", "FR-10", "Logout (POST + CSRF) ends the session; GET /logout and registration pages do not exist")
def t26():
    problems = []
    client = Client(S["server"].base)
    http_login(client, "en", OWNER)
    page = client.get("/en/private")
    logout = client.post("/en/logout", {"csrf": csrf_token(page.body)})
    expect(problems, logout.status == 303 and location_path(logout) == "/en/login?out=1", f"logout: {logout.status} → {location_path(logout)}")
    expect(problems, any(c.startswith("AZSESS=deleted") or "Max-Age=0" in c for c in logout.header_all("Set-Cookie")), "session cookie not deleted")
    expect(problems, client.get("/en/private").status == 303, "still logged in after logout")
    expect(problems, txt("en", "pages.login.logged_out") in client.get("/en/login?out=1").text, "logged_out message missing")
    for path in ("/en/logout", "/en/register", "/en/signup"):
        status = Client(S["server"].base).get(path).status
        expect(problems, status == 404, f"GET {path}: HTTP {status}")
    return finish(problems, ["logout → 303 /en/login?out=1, cookie deleted, private area closed", "GET /en/logout, /en/register → 404"])


@test("T-27", "FR-13, NFR-03, NFR-01", "Theme follows the system, the button switches and remembers it; fade-in is off with reduced motion; without JavaScript the menu stays visible")
def t27():
    problems = []
    body_bg = "() => getComputedStyle(document.body).backgroundColor"
    context, page = browser_page(color_scheme="light", reduced_motion="no-preference")
    try:
        page.goto("/en/")
        light = page.evaluate(body_bg)
        expect(problems, page.evaluate("() => getComputedStyle(document.querySelector('main')).animationName") == "fade-in", "fade-in animation missing")
        page.click(".theme-toggle")
        dark = page.evaluate(body_bg)
        expect(problems, page.get_attribute("html", "data-theme") == "dark" and dark != light, f"button did not switch to dark ({light} → {dark})")
        page.goto("/en/courses")
        expect(problems, page.get_attribute("html", "data-theme") == "dark" and page.evaluate(body_bg) == dark, "dark theme not remembered on the next page")
        page.click(".theme-toggle")
        expect(problems, page.evaluate(body_bg) == light, "button did not switch back to light")
    finally:
        context.close()
    context, page = browser_page(color_scheme="dark")
    try:
        page.goto("/en/")
        expect(problems, page.evaluate(body_bg) == dark, "dark system setting not followed")
        expect(problems, page.evaluate("() => getComputedStyle(document.querySelector('main')).animationName") == "none", "animation not disabled for reduced motion")
    finally:
        context.close()
    context, page = browser_page(viewport={"width": 375, "height": 812}, java_script_enabled=False)
    try:
        page.goto("/en/")
        expect(problems, page.locator("#site-nav").is_visible(), "no-JS: nav hidden")
        expect(problems, not page.locator(".menu-toggle").is_visible() and not page.locator(".theme-toggle").is_visible(), "no-JS: buttons shown that cannot work")
    finally:
        context.close()
    return finish(problems, [f"light {light} ↔ dark {dark} by button, remembered across pages", "dark system setting followed",
                             "main animation 'fade-in', 'none' with reduced motion", "no-JS 375 px: nav visible, buttons hidden"])


@test("T-28", "NFR-04", "Retention: messages older than 180 days are deleted when the owner opens the inbox; failed-login records older than 24 hours are deleted on the next login attempt")
def t28():
    problems = []
    reset_messages()
    send_visitor_message(name="Recent visitor")
    db_run("INSERT INTO messages (name, email, body, lang, ip_hash, created_at) VALUES (?, ?, ?, ?, ?, ?)",
           ("Old visitor", "old@example.com", "A message from 2020.", "en", "0" * 64, "2020-01-01 00:00:00"))
    expect(problems, message_count() == 2, f"fixture: {message_count()} rows")
    owner = Client(S["server"].base)
    http_login(owner, "en", OWNER)
    inbox = owner.get("/en/private")
    names = [row[0] for row in db_rows("SELECT name FROM messages")]
    expect(problems, names == ["Recent visitor"], f"rows after opening the inbox: {names}")
    expect(problems, "Old visitor" not in inbox.text and "Recent visitor" in inbox.text, "inbox shows the wrong messages")
    db_run("DELETE FROM login_attempts")
    db_run("INSERT INTO login_attempts (ip_hash, username, created_at) VALUES (?, ?, ?)", ("0" * 64, "old_attempt", "2020-01-01 00:00:00"))
    try:
        http_login(Client(S["server"].base), "en", {"username": "someone", "password": "wrong-password"})
        attempts = [row[0] for row in db_rows("SELECT username FROM login_attempts")]
        expect(problems, attempts == ["someone"], f"login_attempts after a new attempt: {attempts}")
    finally:
        db_run("DELETE FROM login_attempts")
    return finish(problems, ["2020 message deleted when the owner opened the inbox, recent message kept",
                             "2020 failed-login record deleted on the next attempt, new attempt stored"])


# Regression tests for defects found in manual exploratory testing (DEF-01 ... DEF-05)

@test("T-29", "AC-08 (DEF-01)", "The success message appears once, only after a real send: not for a ?sent=1 link, not after a reload; the honeypot gets the identical response")
def t29():
    problems = []
    base = S["server"].base
    success = txt("en", "pages.contact.success")
    reset_messages()
    for path in ("/en/contact?sent=1", "/kk/contact?sent=1"):
        response = Client(base).get(path)
        expect(problems, 'role="status"' not in response.body, f"{path}: success box shown although nothing was sent")
    visitor = Client(base)
    sent = visitor.post("/en/contact", contact_fields(visitor.token("/en/contact"), name="Real visitor"))
    first, reload = visitor.get(location_path(sent)), visitor.get(location_path(sent))
    expect(problems, sent.status == 303 and location_path(sent) == "/en/contact", f"real send: {sent.status} → {location_path(sent)}")
    expect(problems, success in first.text, "success message missing right after a real send")
    expect(problems, success not in reload.text, "success message shown again after reload")
    bot = Client(base)
    fake = bot.post("/en/contact", contact_fields(bot.token("/en/contact"), name="Bot", website="https://spam.example"))
    expect(problems, (fake.status, location_path(fake)) == (sent.status, location_path(sent)),
           f"honeypot response {fake.status} → {location_path(fake)} differs from a real send")
    expect(problems, success in bot.get(location_path(fake)).text, "honeypot does not get the same one-time success message")
    expect(problems, message_count() == 1, f"rows: {message_count()} (expected only the real message)")
    return finish(problems, ["?sent=1 link → no box", "real send → 303 /en/contact, box once, gone after reload",
                             "honeypot → identical 303 and one-time box, nothing stored"])


@test("T-30", "FR-12, NFR-07 (DEF-02)", "/favicon.ico is a real icon (200, ICO) and /robots.txt allows public pages but disallows setup.php, login and private URLs")
def t30():
    problems = []
    base = S["server"].base
    icon = Client(base).get("/favicon.ico")
    expect(problems, icon.status == 200 and icon.raw[:4] == b"\x00\x00\x01\x00",
           f"favicon.ico: HTTP {icon.status}, {icon.header('Content-Type')}, starts with {icon.raw[:4]!r}")
    expect(problems, "icon" in icon.header("Content-Type"), f"favicon.ico Content-Type '{icon.header('Content-Type')}'")
    robots = Client(base).get("/robots.txt")
    expect(problems, robots.status == 200 and robots.header("Content-Type").startswith("text/plain"),
           f"robots.txt: HTTP {robots.status}, {robots.header('Content-Type')}")
    expect(problems, "user-agent: *" in robots.body.lower(), "robots.txt has no 'User-agent: *'")
    rules = [line.split(":", 1)[1].strip() for line in robots.body.splitlines() if line.lower().startswith("disallow:")]
    blocked = lambda path: any(rule and path.startswith(rule) for rule in rules)
    for lang in LANGS:
        for name in PUBLIC_PAGES:
            if name != "login":
                expect(problems, not blocked(url_path(lang, name)), f"robots.txt blocks public page {url_path(lang, name)}")
        for path in (f"/{lang}/login", f"/{lang}/private", f"/{lang}/private/delete"):
            expect(problems, blocked(path), f"robots.txt does not block {path}")
    expect(problems, blocked("/setup.php"), "robots.txt does not block /setup.php")
    expect(problems, (PUBLIC / "favicon.ico").is_file() and (PUBLIC / "robots.txt").is_file(), "files missing in public/ (Apache serves them directly)")
    return finish(problems, [f"favicon.ico → 200 {icon.header('Content-Type')}, {len(icon.raw)} bytes, ICO header",
                             f"robots.txt → 200, {len(rules)} Disallow rules: setup, login, private blocked; 24 public pages allowed"])


@test("T-31", "NFR-02 (DEF-03)", "Language codes typed in capitals redirect (301) to the lowercase URL with the query string; unknown languages still give 404")
def t31():
    problems, evidence = [], []
    base = S["server"].base
    for path, expected in (("/EN/", "/en/"), ("/Ru/courses", "/ru/courses"), ("/KK/Contact?x=1&y=2", "/kk/contact?x=1&y=2"), ("/EN", "/en")):
        response = Client(base).get(path)
        target = location_path(response)
        if expect(problems, response.status == 301 and target == expected, f"{path}: HTTP {response.status}, expected 301 → {expected}"):
            final = Client(base).get(target).status
            expect(problems, final == 200, f"{target}: HTTP {final}")
        evidence.append(f"{path} → {response.status} {target}")
    for path in ("/XX/", "/Xx/courses", "/EN-us/"):
        status = Client(base).get(path).status
        expect(problems, status == 404, f"{path}: HTTP {status}")
    evidence.append("/XX/, /Xx/courses, /EN-us/ → 404")
    return finish(problems, evidence)


@test("T-32", "FR-11 (DEF-04)", "Delete asks for confirmation in the page language (Cancel keeps the message, OK deletes it); without JavaScript the form still deletes")
def t32():
    problems, evidence = [], []
    for lang in ("kk", "en"):
        reset_messages()
        send_visitor_message(name=f"Confirm test {lang}")
        context, page = browser_page()
        try:
            ui_login(page, lang, OWNER)
            shown = []
            page.once("dialog", lambda dialog: (shown.append(dialog.message), dialog.dismiss()))
            page.click("ol.inbox button[type=submit]")
            page.wait_for_timeout(300)
            expect(problems, shown == [txt(lang, "pages.private.inbox_confirm")], f"{lang}: dialog {shown}")
            kept = expect(problems, message_count() == 1 and page.locator("ol.inbox button[type=submit]").count() == 1,
                          f"{lang}: deleted without confirmation / despite Cancel (rows {message_count()})")
            if not kept:
                continue                         # nothing left to confirm in this language
            page.once("dialog", lambda dialog: dialog.accept())
            with page.expect_navigation():
                page.click("ol.inbox button[type=submit]")
            expect(problems, message_count() == 0, f"{lang}: OK did not delete (rows {message_count()})")
            evidence.append(f"{lang}: '{shown[0] if shown else ''}' – Cancel kept, OK deleted")
        finally:
            context.close()
    reset_messages()
    send_visitor_message(name="No-JS delete")
    context, page = browser_page(java_script_enabled=False)
    try:
        dialogs = []
        page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
        ui_login(page, "en", OWNER)
        with page.expect_navigation():
            page.click("ol.inbox button[type=submit]")
        expect(problems, message_count() == 0 and not dialogs, f"no-JS: rows {message_count()}, dialogs {dialogs}")
        evidence.append("without JavaScript: deleted directly (server unchanged)")
    finally:
        context.close()
    return finish(problems, evidence)


HEADER_JS = """() => {
    const box = s => { const r = document.querySelector(s).getBoundingClientRect(); return {top: r.top, mid: r.top + r.height / 2, w: r.width, h: r.height}; };
    return {header: box('.site-header').h, lang: box('.lang-switch'), theme: box('.theme-toggle'), menu: box('.menu-toggle'),
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth};
}"""


@test("T-33", "NFR-01 (DEF-05)", "At 375 px the header is ≤ 160 px with Menu on the same row as languages and theme; Menu and theme buttons ≥ 44×44 px; no horizontal scrolling at 320 px")
def t33():
    problems, heights = [], {}
    context, page = browser_page(viewport={"width": 375, "height": 812})
    try:
        for lang in LANGS:
            for name in PUBLIC_PAGES:
                page.goto(url_path(lang, name))
                info = page.evaluate(HEADER_JS)
                where = f"375px {lang}/{name}"
                heights[lang] = max(heights.get(lang, 0), round(info["header"]))
                expect(problems, info["header"] <= 160, f"{where}: header {info['header']:.0f} px")
                expect(problems, abs(info["menu"]["mid"] - info["theme"]["mid"]) < 2 and abs(info["lang"]["mid"] - info["theme"]["mid"]) < 2,
                       f"{where}: Menu not on the language/theme row")
                for button in ("menu", "theme"):
                    expect(problems, info[button]["w"] >= 44 and info[button]["h"] >= 44,
                           f"{where}: {button} button {info[button]['w']:.0f}×{info[button]['h']:.0f} px")
    finally:
        context.close()
    context, page = browser_page(viewport={"width": 320, "height": 640})
    try:
        for lang in LANGS:
            for name in PUBLIC_PAGES:
                page.goto(url_path(lang, name))
                info = page.evaluate(HEADER_JS)
                expect(problems, info["overflow"] <= 0, f"320px {lang}/{name}: {info['overflow']} px horizontal overflow")
                expect(problems, min(info["menu"]["w"], info["menu"]["h"], info["theme"]["w"], info["theme"]["h"]) >= 44, f"320px {lang}/{name}: button < 44 px")
    finally:
        context.close()
    return finish(problems, ["375 px header height (max per language): " + ", ".join(f"{k} {v} px" for k, v in heights.items()),
                             "Menu, theme and languages on one row; buttons ≥ 44×44 px", "320 px: 27 pages without horizontal scroll"])


# ---------------------------------------------------------------------------
# Screenshots (evidence for the report)
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Regression tests for the agentic code review (R-01 … R-08), iteration 2
# ---------------------------------------------------------------------------

@test("T-34", "AC-10, NFR-05 (R-02)", "Login lock under parallel requests: 10 sessions at once with a wrong password → at most 5 passwords are checked")
def t34():
    problems = []
    db_run("DELETE FROM login_attempts")
    sessions = []
    for _ in range(10):
        client = Client(S["server"].base)
        sessions.append((client, client.token("/en/login")))
    statuses, barrier = [], threading.Barrier(len(sessions))

    def attempt(client, token):
        barrier.wait()
        statuses.append(client.post("/en/login", {"csrf": token, "username": REVIEWER["username"], "password": "wrong-parallel"}).status)
    try:
        threads = [threading.Thread(target=attempt, args=pair) for pair in sessions]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        checked = statuses.count(422)
        expect(problems, checked <= 5, f"{checked} passwords checked in parallel (limit 5): {sorted(statuses)}")
        expect(problems, statuses.count(429) == 10 - checked, f"other requests not locked: {sorted(statuses)}")
    finally:
        db_run("DELETE FROM login_attempts")
    return finish(problems, [f"10 parallel wrong logins → {statuses.count(422)} checked (HTTP 422), {statuses.count(429)} locked (HTTP 429)"])


@test("T-35", "NFR-04 (R-01)", "One clean-up on every form/login use: messages > 180 days deleted, IP hash removed after 10 minutes, login records > 24 h deleted")
def t35():
    problems = []
    reset_messages()
    db_run("DELETE FROM login_attempts")
    old = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 200 * 86400))
    twenty_min = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 20 * 60))
    yesterday = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 25 * 3600))
    db_run("INSERT INTO messages (name, email, body, lang, ip_hash, created_at) VALUES ('Old', 'o@example.com', 'old message text', 'en', ?, ?)", ("a" * 64, old))
    db_run("INSERT INTO messages (name, email, body, lang, ip_hash, created_at) VALUES ('Recent', 'r@example.com', 'recent message text', 'en', ?, ?)", ("b" * 64, twenty_min))
    db_run("INSERT INTO login_attempts (ip_hash, username, created_at) VALUES (?, 'old_try', ?)", ("c" * 64, yesterday))
    try:
        client = Client(S["server"].base)   # an anonymous wrong login triggers the clean-up (no owner visit needed)
        http_login(client, "en", {"username": "cleanup_probe", "password": "wrong-password"})
        names = [r[0] for r in db_rows("SELECT name FROM messages")]
        recent_hash = db_rows("SELECT ip_hash FROM messages WHERE name = 'Recent'")
        old_try = db_rows("SELECT COUNT(*) FROM login_attempts WHERE username = 'old_try'")[0][0]
        expect(problems, "Old" not in names, "200-day-old message not deleted")
        expect(problems, recent_hash and recent_hash[0][0] == "", f"IP hash of 20-minute-old message kept: {recent_hash}")
        expect(problems, old_try == 0, "25-hour-old login record not deleted")
    finally:
        reset_messages()
        db_run("DELETE FROM login_attempts")
    return finish(problems, ["anonymous login POST ran the clean-up: old message deleted, IP hash cleared after 10 min, old login record deleted"])


@test("T-36", "NFR-03, AC-07, AC-08 (R-03)", "After a page load with a server message (login error, contact success), keyboard focus is on that message")
def t36():
    problems, evidence = [], []
    reset_messages()
    context, page = browser_page()
    try:
        page.goto("/kk/login")
        page.fill("#login-username", "nobody_here")
        page.fill("#login-password", "wrong-password")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("load")
        focused = page.evaluate("document.activeElement && document.activeElement.className")
        expect(problems, "notice" in (focused or ""), f"login error: focus on '{focused}'")
        evidence.append(f"kk login error → focus on .{focused}")
        page.goto("/en/contact")
        page.fill("#contact-name", "Focus Test")
        page.fill("#contact-email", "focus@example.com")
        page.fill("#contact-message", "Checking where the focus goes after sending.")
        page.check("#contact-consent")
        page.click("main form button[type=submit]")
        page.wait_for_load_state("load")
        focused = page.evaluate("document.activeElement && document.activeElement.textContent.trim()")
        expect(problems, focused == txt("en", "pages.contact.success"), f"contact success: focus on '{focused}'")
        evidence.append("en contact success → focus on the success message")
    finally:
        context.close()
        reset_messages()
        db_run("DELETE FROM login_attempts")
    return finish(problems, evidence)


@test("T-37", "FR-11 (R-05)", "Deleting a message that no longer exists shows 'already deleted'; a ?deleted=1 link shows no notice")
def t37():
    problems = []
    client = Client(S["server"].base)
    http_login(client, "en", OWNER)
    page = client.get("/en/private")
    response = client.post("/en/private/delete", {"csrf": csrf_token(page.body), "id": "999999"})
    after = client.get("/en/private")
    expect(problems, txt("en", "pages.private.inbox_not_found") in after.text, "inbox_not_found notice missing")
    expect(problems, txt("en", "pages.private.inbox_deleted") not in after.text, "false 'deleted' notice shown")
    link = client.get("/en/private?deleted=1")
    expect(problems, txt("en", "pages.private.inbox_deleted") not in link.text, "?deleted=1 link shows a notice")
    return finish(problems, [f"delete id 999999 → {response.status}, then 'already deleted'", "?deleted=1 link → no notice"])


@test("T-38", "FR-12, NFR-08 (R-06)", "A fatal PHP error (memory exhausted in a template) gives the translated 500 page, not a blank page")
def t38():
    problems = []
    broken = Server("fatal", env="prod")
    try:
        template = broken.docroot / "app" / "templates" / "pages" / "education.php"
        code = template.read_text(encoding="utf-8")
        template.write_text(code.replace("</h1>", '</h1><?php ini_set("memory_limit", "16M"); $x = str_repeat("x", 64 * 1024 * 1024); ?>', 1), encoding="utf-8")
        response = Client(broken.base).get("/kk/education")
        expect(problems, response.status == 500, f"HTTP {response.status}")
        expect(problems, txt("kk", "errors.500.h1") in response.text, "Kazakh 500 page missing")
        expect(problems, response.body.count("<html") == 1, f"{response.body.count('<html')} <html> tags (mixed output)")
        expect(problems, txt("kk", "pages.education.intro") not in response.text, "half-rendered page content leaked into the error page")
    finally:
        broken.stop()
    return finish(problems, [f"memory exhausted in education.php → HTTP {response.status}, Kazakh 500 page, one <html>"])


@test("T-39", "NFR-07 (R-07)", "The footer 'Source code' link comes from site.source_url on every page, not from the first project")
def t39():
    problems = []
    for lang in LANGS:
        url = txt(lang, "site.source_url")
        for name in ["home", "projects", "contact"]:
            body = Client(S["server"].base).get(url_path(lang, name)).body
            footer = body[body.find("<footer"):]
            expect(problems, f'href="{url}"' in footer, f"{lang}/{name}: footer source link is not site.source_url")
    expect(problems, len({txt(lang, "site.source_url") for lang in LANGS}) == 1, "source_url differs between languages")
    return finish(problems, [f"footer link = site.source_url ({txt('en', 'site.source_url')}) in kk/ru/en"])


@test("T-40", "NFR-05 (R-04)", "Production safety: outside the local PHP server dev mode is off and cookies are Secure even if config says env=dev; example config defaults to prod + https; setup.php refuses a non-https base_url")
def t40():
    problems = []
    copy = Server("cli-check", env="dev")
    try:
        script = f"require {php_string(str(copy.docroot / 'app' / 'bootstrap.php'))}; echo json_encode([is_dev_mode(), cookie_secure()]);"
        out = subprocess.run([PHP, "-r", script], capture_output=True, text=True, timeout=30).stdout.strip()
        expect(problems, out == "[false,true]", f"CLI with env=dev: [is_dev_mode, cookie_secure] = {out}")
    finally:
        copy.stop()
    example = (PUBLIC / "app" / "config.example.php").read_text(encoding="utf-8")
    expect(problems, "'env' => 'prod'" in example and "'base_url' => 'https://" in example, "config.example.php defaults are not prod/https")
    setup = (PUBLIC / "setup.php").read_text(encoding="utf-8")
    expect(problems, "str_starts_with(config('base_url'), 'https://')" in setup, "setup.php has no https check")
    return finish(problems, ["outside php -S with env=dev: is_dev_mode=false, cookie_secure=true",
                             "config.example.php: env=prod, base_url https://…", "setup.php stops on a non-https base_url"])


def take_screenshots():
    SCREENS_DIR.mkdir(parents=True, exist_ok=True)
    reset_messages()
    send_visitor_message(name="Test visitor", message="Automated test message created by tests/run_tests.py.")
    saved = []
    for lang, width, height in (("kk", 1280, 800), ("en", 375, 812)):
        context, page = browser_page(viewport={"width": width, "height": height})
        try:
            for name in PUBLIC_PAGES + ["404", "private"]:
                if name == "private":
                    ui_login(page, lang, OWNER)
                page.goto(f"/{lang}/unknown-page" if name == "404" else url_path(lang, name))
                file = SCREENS_DIR / f"{lang}-{width}-{name}.png"
                page.screenshot(path=str(file), full_page=True)
                saved.append(str(file.relative_to(ROOT)))
        finally:
            context.close()
    return saved


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------

def write_results(results, screenshots, environment):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    passed = sum(1 for r in results if r["result"] == "PASS")
    summary = {"total": len(results), "passed": passed, "failed": len(results) - passed}
    data = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "environment": environment,
            "summary": summary, "tests": results, "screenshots": screenshots}
    (RESULTS_DIR / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    cell = lambda value: str(value).replace("|", "\\|").replace("\n", " ")
    lines = [
        "# Automated test results",
        "",
        f"Generated by `python3 tests/run_tests.py` on {data['generated_at']} (UTC).",
        "",
        "Environment: " + ", ".join(f"{k} {v}" for k, v in environment.items()) + ".",
        "",
        f"**Summary: {passed} of {len(results)} tests passed, {summary['failed']} failed.**",
        "",
        "| ID | Verifies | Description | Result | Evidence / details |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['id']} | {cell(r['verifies'])} | {cell(r['description'])} | **{r['result']}** | {cell(r['details'])} |")
    lines += ["", f"Screenshots ({len(screenshots)}): `docs/images/screens/` — Kazakh at 1280 px, English at 375 px, "
              "full page, with reduced motion so the fade-in does not affect them.", ""]
    (RESULTS_DIR / "results.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    selected = {arg.upper() for arg in sys.argv[1:]}
    tests = [t for t in TESTS if not selected or t["id"] in selected]
    for lang in LANGS:
        TEXTS[lang] = json.loads((CONTENT / f"{lang}.json").read_text(encoding="utf-8"))

    php_version = subprocess.run([PHP, "-r", "echo PHP_VERSION;"], capture_output=True, text=True).stdout.strip()
    environment = {"Python": platform.python_version(), "PHP": php_version, "OS": platform.system()}
    results, screenshots = [], []
    S["server"] = Server("main")
    playwright = sync_playwright().start()
    try:
        create_accounts(S["server"])
        S["browser"] = playwright.chromium.launch()
        environment["Chromium"] = S["browser"].version
        for t in tests:
            started = time.time()
            try:
                details, result = t["run"](), "PASS"
            except AssertionError as error:
                details, result = str(error), "FAIL"
            except Exception as error:      # a crash inside a test is a failure too
                details, result = f"{type(error).__name__}: {str(error).splitlines()[0] if str(error) else ''}", "FAIL"
                traceback.print_exc()
            results.append({"id": t["id"], "verifies": t["verifies"], "description": t["description"],
                            "result": result, "details": details, "seconds": round(time.time() - started, 2)})
            print(f"{t['id']:5} {result:4}  {t['verifies']:22} {details if result == 'FAIL' else ''}", flush=True)
        if not selected:
            try:
                screenshots = take_screenshots()
            except Exception as error:
                print(f"Screenshots failed: {error}")
    finally:
        if "browser" in S:
            S["browser"].close()
        playwright.stop()
        S["server"].stop()

    write_results(results, screenshots, environment)
    failed = [r for r in results if r["result"] == "FAIL"]
    print(f"\n{len(results) - len(failed)} of {len(results)} tests passed. "
          f"Results: docs/testing/results.md, {len(screenshots)} screenshots in docs/images/screens/")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
