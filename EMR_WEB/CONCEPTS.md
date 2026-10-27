# Concepts & Tech Used — EMR_WEB

A reference of the Python, Playwright, and pytest concepts that appear in this project,
with **where** each one shows up in the code. Useful for onboarding, and as a study map
if you're learning the stack by reading this framework.

- [Python concepts](#python-concepts)
- [Playwright concepts](#playwright-concepts)
- [pytest concepts](#pytest-concepts)
- [Quick "where do I learn X" index](#quick-where-do-i-learn-x-index)

---

## Python concepts

### Classes & OOP (Page Object Model)
- `class OneAigLoginPage`, `class IPPrismPage`, `class TestIPPrismPage` — classes used to
  model pages and group tests. → `Page_Objects/`, `testcases/test_ip_prism.py`
- `__init__(self, page)` constructor storing `self.page` and locator strings as instance
  attributes. → `Page_Objects/one_aig_page_login.py`, `Page_Objects/IP_PRISM.py`
- Instance methods and `self` state — each page object owns its locators and actions.

### Functions & arguments
- Plain functions — `send_smoke_test_mail(...)`. → `Utilities/send_mail.py`
- Calling with keyword arguments — `send_smoke_test_mail(status=..., passed=..., failed=...,
  execution_steps=...)`. → `run_smoke.py`

### Data types & structures
- **Dictionaries** — the step record `{"feature": ..., "status": ..., "details": ...}`.
  → page objects + `conftest.py`
- **Lists** — `executed_list`, `execution_steps`, HTML row accumulation.
- **Strings & f-strings** — `f"..."` for messages, email subject/body.
  → `Utilities/send_mail.py`
- **Booleans & comparisons** — `response.request.method == "POST"`.

### Control flow
- `try` / `except Exception as E` — wraps every page action so a failure becomes a FAILED
  record instead of crashing the run. → page objects
- `try` / `except` / `finally` — `finally` guarantees `CoUninitialize()`.
  → `Utilities/send_mail.py`
- `if` / `else` — `"PASSED" if result.returncode == 0 else "FAILED"`. → `run_smoke.py`
- `for` loops — fill the 6 OTP boxes (`for i in range(6)`), iterate `execution_steps`.
- `with` (context managers) — `with open(...) as file`, and Playwright's
  `with self.page.expect_response(...)`.

### Comprehensions & functional style
- Generator expression + `sum(...)` — count passed/failed steps. → `run_smoke.py`
- `lambda` — response matcher in `expect_response(lambda response: ...)`.
  → `Page_Objects/one_aig_page_login.py`

### Modules, imports, packages
- `import` / `from ... import ...` across files.
- Package layout via `__init__.py` — `api/`, `Page_Objects/`, `testcases/`.
- Standard library used: `json`, `subprocess`, `sys`, `os`, `time`, `datetime`, `html`,
  `re`, `pathlib`.

### Files & paths
- `pathlib.Path` — `Path(__file__).resolve().parent.parent / "TestData" / "TestData.xlsx"`
  for repo-relative paths. → `conftest.py`, `run_smoke.py`
- `__file__` dunder — locate a file relative to itself.
- File I/O — `open(...)`, `json.load`, `json.dump`, `Path.unlink()`, `Path.exists()`,
  `mkdir(parents=True, exist_ok=True)`. → `conftest.py`, `run_smoke.py`

### Standard-library specifics
- `subprocess.run([...], cwd=...)` — launch pytest as a child process. → `run_smoke.py`
- `sys.executable` — reuse the current Python interpreter.
- `json` — serialize/deserialize execution results.
- `re.compile(...)` — URL assertion regex. → `one_aig_page_login.py`
- `html.escape(...)` — safe HTML in the email body. → `send_mail.py`
- `datetime.now().strftime(...)` — timestamp formatting.

### Third-party libraries
- **pandas** — `pd.read_excel(...)`, column selection `df['Phone_number']`, `.dropna()`,
  `.iloc[1]`. → `conftest.py`
- **openpyxl** — the Excel engine behind `read_excel`.
- **pywin32** (`win32com.client`, `pythoncom`) — COM automation of Outlook;
  `CoInitialize` / `CoUninitialize`. → `send_mail.py`

---

## Playwright concepts

### Core objects
- `Page` object and type hints (`page: Page`) — the browser tab injected into page objects.
- Sync API — `from playwright.sync_api import Page, expect`.

### Locators & selectors
- `page.locator("<xpath/css>")` — XPath (`//input[@placeholder=...]`) and CSS
  (`input[inputmode="numeric"]`) locators.
- `page.get_by_role("button", name="Request OTP")` — role-based (accessible) locator.
- `locator.nth(i)` — index into matched elements (the 6 OTP boxes).
- Indexed XPath — `(//button[normalize-space()='View'])[2]`.

### Actions
- `.click()`, `.fill(value)`, `page.goto(url)`.

### Assertions & auto-waiting
- `expect(page).to_have_url(re.compile('oneaig'))` — URL assertion with regex.
- `expect(locator).to_have_value(mobile_number)` — value assertion.
- Built-in auto-waiting on actions and web-first assertions.

### Network interception & validation
- `with page.expect_response(lambda response: ...)` — wait for a specific backend response
  while the click that triggers it runs inside the block.
- Request inspection — `.request.url`, `.request.method`, `.request.post_data_json`,
  `.request.all_headers()`.
- Response inspection — `.url`, `.status`, `.status_text`, `.all_headers()`,
  `.header_value("content-type")`, `.text()`.
- → `Page_Objects/one_aig_page_login.py`, `conftest.py`

### Browser configuration (CLI flags)
- `--browser chromium` + `--browser-channel msedge` — run Chromium via the Edge channel.
- `--headed` — visible browser. → `run_smoke.py`

---

## pytest concepts

- `@pytest.fixture` — `read_excel`, `login_page`, `executed_list`. → `conftest.py`
- Fixture **scope** — `@pytest.fixture(scope='function')` on `login_page`.
- **`yield` fixtures** (setup/teardown) — `executed_list` yields the list, then on teardown
  writes JSON, prints a summary, and fails the test if any step failed. → `conftest.py`
- Fixture **dependency injection** — `login_page(page, executed_list, read_excel)` composes
  other fixtures.
- The `page` fixture — provided by the `pytest-playwright` plugin.
- **Markers** — `@pytest.mark.smoke`, registered in `pytest.ini`, selected with `-m smoke`.
- `pytest.fail(..., pytrace=False)` — force a clean failure message. → `conftest.py`
- Test discovery conventions — `Test*` class, `test_*` method.
- Reporting / plugins — `pytest-html` (`--html`, `--self-contained-html`), `allure-pytest`,
  and `pytest-xdist` (installed for parallel runs).

---

## Quick "where do I learn X" index

| Want to understand…                    | Read this file                               |
| -------------------------------------- | -------------------------------------------- |
| Page Object Model, locators, actions   | `Page_Objects/one_aig_page_login.py`         |
| Network request/response validation    | `Page_Objects/one_aig_page_login.py`         |
| pytest fixtures & setup/teardown        | `testcases/conftest.py`                       |
| Reading Excel test data with pandas    | `testcases/conftest.py` (`read_excel`)        |
| A complete test using fixtures          | `testcases/test_ip_prism.py`                  |
| Running pytest from Python + reporting | `run_smoke.py`                                |
| Building HTML + Outlook email           | `Utilities/send_mail.py`                      |
| API contract constants                 | `api/generate_otp_api.py`, `api/employee_profile_api.py` |
