# MITR_Mobile: wiring and environment-variable review

## Summary

No, the project is not fully in place. `pytest --collect-only` fails today, and several values should move to environment variables.

**Blockers (the suite cannot run as is):**
1. Collection fails in `testCases/conftest.py:6`. It imports `Utilities/send_mail.py`, which needs `pythoncom` and `win32com` (pywin32). pywin32 is missing from `.venv` and from `requirements.txt`.
2. `testCases/test_Mitr_Login_Page.py:20` has `from Android_Automation.testCases.conftest import test_data`. No `Android_Automation` package exists (the folder is `MITR_Mobile`), so this import fails.
3. The `test_data` fixture in `testCases/conftest.py:23` reads `C:\Users\10013887\Android_Automation\Android_Automation\TestData\test_data_mitr.xlsx`. That path is outside the repo. The workbook in this repo is `TestData/test_data_mitr.xlsx`.
4. `requirements.txt` is incomplete: it has no `pywin32` and no `openpyxl` (pandas needs it for `read_excel` on `.xlsx`).

**Env vars:** yes, add them. Hardcoded values include the device UDID, an Appium URL, real-looking email recipients, a phone number, and the MPIN and OTP. No API keys or SMTP passwords exist. Mail goes through Outlook COM, so there is no SMTP host or password to configure.

## Evidence

### Wiring (question 1)
- Command run: `.venv\Scripts\python.exe -m pytest --collect-only -q` from the project dir. Result: `ImportError while loading conftest ... ModuleNotFoundError: No module named 'pythoncom'`. `.venv` is Python 3.13.5. Importing `win32com` and `openpyxl` also failed in a separate check.
- Page objects: all 9 imports in `test_Mitr_Login_Page.py:9-17` have matching files in `Page_Objects/`. I did not run them because collection stops earlier.
- `Page_Objects/Page_patient_dropdown_options.py:4` has `from pyodbc import drivers`. It is unused and needs the ODBC driver. `pyodbc==4.0.40` in `requirements.txt` exists only for this line, so it can be removed along with the import.
- `conftest.py` has duplicate `import pytest` lines and unused imports (`time`, `subprocess`). They are harmless.
- `conftest.py:17` modifies `sys.path` after the project imports, so it has no effect on them. Imports work only because pytest is run from the project root, with `__init__.py` files present.
- The `smoke` marker is used but there is no `pytest.ini` or `pyproject.toml`, so no marker is registered (this gives a `PytestUnknownMarkWarning`). `Utilities/customLogger.py:8` opens `.\Logs\LogReports.log` relative to the cwd. This works only from the project root and only if `Logs/` exists.
- `run_smoke.py` sets `cwd=project_dir`, so it is consistent with the relative `Reports/` and `Logs/` paths. It is consistent with `conftest.executed_list`, which writes `Reports/execution_results.json`.
- `main.py` is the PyCharm template and does nothing. `run_smoke.py` is the real entry point.
- `test_mitr_guest_login` calls `driver.quit()` on a session-scoped driver (line 34). Tests that run after it will fail.
- README and DOCUMENTATION refer to `Android_Automation/Android_Automation`, which is the old name.
- Generated files (`report.html`, `reports.html`, `smoke_report.html`, `Reports/*`, `.pytest_cache`) are in the tree, and there is no `.gitignore` in this folder.

### Hardcoded values (question 2)
| Value | Location | Note |
|---|---|---|
| Device name `Galaxy A36 5G`, UDID `RZGL10W6PNV`, platform version `16` | `Utilities/config.py:5-8` | Specific to one device |
| `appPackage` `com.aig.aigmitr`, `appActivity` `com.aig.aigmitr.MainActivity` | `Utilities/config.py:10-11` | Stable, but could differ per build |
| `noReset` True | `Utilities/config.py:12` | |
| Appium URL `http://localhost:4723` | `Utilities/config.py:15` | Also in a commented block in the test file |
| Excel path (absolute, user-specific) | `testCases/conftest.py:23` | Should be relative to the repo |
| Mail To and CC (two company email addresses) | `Utilities/send_mail.py:35-36` | PII committed in code |
| Signature name "Manikanta" | `Utilities/send_mail.py:142` | |
| MPIN `1111` | `Page_Objects/Page_Login.py:145`, `:170` | Credential in code |
| OTP `111111` | `Page_Objects/Page_Login.py:98` | Test OTP in code |
| Phone number (masked: `+91 83280xxxxx`) | `Page_Objects/Page_Login.py:122` | Real-looking number, also used as a UI locator |
| Reports path | `send_mail.py:17`, `run_smoke.py:8,24` | Relative, fine |
| Logs path | `Utilities/customLogger.py:8` | Windows-style backslashes |

Secrets: there are no API keys, tokens, or SMTP passwords. The MPIN, OTP, phone number, and email addresses are credentials or PII. They look like test-environment values, but they should not be in source control. The patient and mobile data already come from the Excel file (`Mobile_Number`, `Patient_Name`, `Investigation_Name` columns). The workbook can hold the phone number instead of the code.

## Recommendations (question 3)

Nothing was changed. Suggested env vars:

| Variable | Default | Read in |
|---|---|---|
| `APPIUM_SERVER_URL` | `http://localhost:4723` | `Utilities/config.py:15` |
| `MITR_DEVICE_NAME` | `Galaxy A36 5G` | `config.py:5` |
| `MITR_UDID` | no default (required) | `config.py:6` |
| `MITR_PLATFORM_VERSION` | `16` | `config.py:8` |
| `MITR_APP_PACKAGE` | `com.aig.aigmitr` | `config.py:10` |
| `MITR_APP_ACTIVITY` | `com.aig.aigmitr.MainActivity` | `config.py:11` |
| `MITR_NO_RESET` | `true` | `config.py:12` |
| `MITR_TEST_DATA_FILE` | `TestData/test_data_mitr.xlsx` (relative to the project root) | `conftest.py:23` |
| `MITR_MPIN` | no default (required) | `Page_Login.py:145`, `:170` |
| `MITR_OTP` | no default (required) | `Page_Login.py:98` |
| `MITR_LOGIN_MOBILE` | no default (required) | `Page_Login.py:122` |
| `MAIL_TO`, `MAIL_CC` | empty (skip sending if `MAIL_TO` is empty) | `send_mail.py:35-36` |
| `MITR_LOG_DIR`, `MITR_REPORT_DIR` (optional) | `Logs`, `Reports` | `customLogger.py:8`, `send_mail.py:17`, `run_smoke.py` |

Approach: use `python-dotenv` with a `.env` file that is git-ignored, plus a committed `.env.example` holding placeholder values. Load it once at the top of `Utilities/config.py` and have the other modules import from there. Real environment variables should take precedence, so CI or the shell can override `.env`.

Fix order:
1. Add `pywin32`, `openpyxl`, and `python-dotenv` to `requirements.txt`, and install them in `.venv`. Drop `pyodbc` and the unused import. Pin `pytest-html`.
2. Fix the `Android_Automation` import in the test file (remove it, since `conftest` fixtures are auto-discovered) and the Excel path in the `test_data` fixture.
3. Add `.gitignore` (`.env`, `.venv`, `Reports/`, `Logs/`, `*.html`, `.pytest_cache`, `__pycache__`) and a `pytest.ini` that registers the `smoke` marker.
4. Move the values in the table to env vars.
5. Update the README and DOCUMENTATION to say `MITR_Mobile`, and add a setup section covering `.env`.
6. Rotate the MPIN and OTP if they are used outside a test environment. They are already in git history.
