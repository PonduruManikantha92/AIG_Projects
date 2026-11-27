# Env-var configuration for MITR_Mobile

The change moves device capabilities, credentials, Appium URL, mail recipients, and log/report/test-data paths out of source into environment variables. A new `Utilities/config.py` loads `.env` once (real environment wins) and exposes getters. Secret values (UDID, MPIN, OTP, login mobile) are required and raise a `RuntimeError` naming the variable only when the getter is called. Dependencies, `.env.example`, `.gitignore`, `pytest.ini` and the docs were added or updated.

Watch for: Page_Registration.py still hardcodes a registration phone number and an 8-digit registration MPIN (confirmed, out of the stated scope); requirements pins were changed to versions that install on Python 3.13 (confirmed); the `driver.quit()` in `test_mitr_guest_login` is intentionally untouched (confirmed).

**Verdict**: APPROVED

## High-level view

Configuration is centralised in `Utilities/config.py`. `.env` is loaded once with `override=False`, so a real environment variable beats `.env`. Non-secret settings have defaults. Secrets have none and fail at the point of use, so imports and test collection work without a `.env`.

Page objects and mail code call the getters. The login phone locator is built from the env value at click time. Mail is skipped with a printed message when `MAIL_TO` is empty. Log, report and test-data paths resolve against the project root unless absolute.

Collection, imports, and the secret grep were re-run independently and are clean. Remaining hardcoded literals are limited to registration flow data that the task did not cover.

<details>
<summary>Issues (4)</summary>

1. **Registration literals remain** (confirmed, non-blocking) — `Page_Registration.py` line 28 has a hardcoded phone number and line 77 an 8-digit MPIN. Move them to env or test data if they are real.
2. **Possible overlap with an env value** (possible, non-blocking) — a value in the local `.env` also appears as a substring of the line 77 literal. Check whether it is the real MPIN. Do not print it.
3. **Pins changed for Python 3.13** (confirmed, non-blocking) — pytest, pandas, appium-python-client and selenium pins were altered. Confirm the team's Python version.
4. **Mail skip uses print** (confirmed, non-blocking) — the `MAIL_TO` skip message goes through `print`, not the logger. Switch to the logger if the log file should record it.

</details>

<details>
<summary>Details</summary>

### Config loading and required-variable timing

`config.py` loads `.env` from the project root with `override=False`. `get_required_env` is only called inside `get_capabilities`, `get_mpin`, `get_otp` and `get_login_mobile`, so a missing secret surfaces when the driver or login step runs, with a message naming the variable and pointing to `.env.example`. Re-run checks: `pytest --collect-only -q` collects 2 tests with no ImportError and no unknown-marker warning; `Utilities.config`, `send_mail`, `customLogger` and all ten Page_Objects modules import cleanly.

### Residual hardcoded registration data

Searching tracked sources (excluding .venv, Reports, Logs, .agents, .idea, .env) found no email addresses. The old UDID, MPIN and OTP are not present in source. The only remaining phone-number and long-digit matches are the registration literals in `Page_Registration.py` (lines 28 and 77) and placeholders in `.env.example` and docs. A value from the local `.env` also matches a substring of line 77, which may be coincidence (for example a short numeric value) and should be checked by the owner. The original pre-change files are not in git history (the first commit of these files is already the modified version), so the old values were checked via the current `.env` values rather than a diff of removed lines.

### Test and fixture wiring

`test_Mitr_Login_Page.py` no longer imports Android_Automation and still takes `test_data`. `conftest.py` reads `TEST_DATA_FILE` from config, which defaults to a project-root-relative path and is overridable with `MITR_TEST_DATA_FILE`. `pytest.ini` sets `testpaths = testCases` and registers `smoke`. `.env` is git-ignored (confirmed with `git check-ignore`) and `.env.example` contains placeholders only.

### Scope observations

The changes are already committed (HEAD is two commits ahead of origin/main); the working tree has only untracked `.agents`, `.vscode`, `__init__.py`, `assets` and `main.py`. `main.py` is untracked and untouched. `driver.quit()` remains in `test_mitr_guest_login`, so the session-scoped driver issue persists as agreed. Not tested: no device or Appium run.

</details>

<details>
<summary>File map</summary>

config.py (new), send_mail.py, customLogger.py, conftest.py, test_Mitr_Login_Page.py, Page_Login.py, Page_Registration.py (env getters), requirements.txt, pytest.ini, .env.example, .gitignore, README.md, DOCUMENTATION.md. Full diff: `git diff e9c9eeb HEAD -- MITR_Mobile`.

</details>
