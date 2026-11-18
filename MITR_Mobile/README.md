# AIG Mitr — Android Automation

Automated **smoke** and **end-to-end** UI tests for the **AIG Mitr** Android app
(`com.aig.aigmitr`), a patient / healthcare application.

Built with **Python · Appium (UiAutomator2) · Selenium · pytest** using the
**Page Object Model**.

> For the full architecture, flow charts, and per-file reference, see
> [DOCUMENTATION.md](DOCUMENTATION.md).

---

## Tech Stack

| Package | Version |
|---------|---------|
| appium-python-client | 5.2.4 |
| selenium | 4.36.0 |
| pytest | 8.4.2 |
| pytest-html | 4.1.1 |
| pandas | 2.2.3 |
| openpyxl, pywin32, python-dotenv | latest |

---

## Prerequisites

1. **Appium server** running on port 4723:
   ```powershell
   appium
   ```
2. **Android device** connected and visible:
   ```powershell
   adb devices
   ```
3. **AIG Mitr app** (`com.aig.aigmitr`) installed on the device.
4. Device and credentials set in `.env` (see Setup).
5. For the email step: a configured **Outlook desktop** client.

---

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # then edit .env with your values
```

Configuration is read from environment variables. A `.env` file in the project root is
loaded automatically (via `python-dotenv`); real environment variables take precedence
over `.env`. `.env` is git-ignored. Variables marked required raise an error naming the
variable only when the value is used, so `pytest --collect-only` works without a `.env`.

| Variable | Default | Purpose |
|----------|---------|---------|
| `APPIUM_SERVER_URL` | `http://localhost:4723` | Appium server URL |
| `MITR_DEVICE_NAME` | `Galaxy A36 5G` | Device name capability |
| `MITR_UDID` | required | Device UDID (`adb devices`) |
| `MITR_PLATFORM_VERSION` | `16` | Android version |
| `MITR_APP_PACKAGE` | `com.aig.aigmitr` | App package |
| `MITR_APP_ACTIVITY` | `com.aig.aigmitr.MainActivity` | App activity |
| `MITR_NO_RESET` | `true` | Appium `noReset` capability |
| `MITR_TEST_DATA_FILE` | `TestData/test_data_mitr.xlsx` | Excel test data (relative to project root) |
| `MITR_MPIN` | required | MPIN entered during login |
| `MITR_OTP` | required | OTP entered during login |
| `MITR_LOGIN_MOBILE` | required | Mobile number as shown in the app (also used as a UI locator) |
| `MITR_REGISTRATION_MOBILE` | required | Mobile number entered on the registration screen |
| `MITR_REGISTRATION_MPIN` | required | 8-digit MPIN set during registration |
| `MAIL_TO` | empty | Report recipients; mail is skipped if empty |
| `MAIL_CC` | empty | CC recipients |
| `MITR_LOG_DIR` | `Logs` | Log directory (relative to project root) |
| `MITR_REPORT_DIR` | `Reports` | Report directory (relative to project root) |

**Run:** `python run_smoke.py` (smoke tests, then email) or `pytest -m smoke`.

---

## Running Tests

Run from this project directory (`MITR_Mobile`).

| Goal | Command |
|------|---------|
| Full test file | `python -m pytest testCases/test_Mitr_Login_Page.py` |
| Smoke only + HTML report | `python -m pytest testCases/test_Mitr_Login_Page.py -m smoke --html=Reports/smoke_report.html --self-contained-html` |
| Smoke run + email result | `python run_smoke.py` |

---

## Project Layout

```
MITR_Mobile/
├── run_smoke.py          # Entry point: run smoke tests, then email the result
├── Page_Objects/         # Page Object Model classes (one per app screen)
├── testCases/            # Tests + conftest.py (fixtures, report hooks)
├── TestData/             # Excel test data (test_data_mitr.xlsx)
├── Utilities/            # config, logger, email notification
├── Logs/                 # LogReports.log
├── Reports/              # Generated HTML smoke reports
└── DOCUMENTATION.md      # Full documentation with flow charts
```

---

## How It Works (at a glance)

```mermaid
flowchart LR
    A["run_smoke.py"] --> B["pytest -m smoke"]
    B --> C["conftest.py<br/>driver + test_data fixtures"]
    C --> D["Page Objects<br/>drive the app via Appium"]
    D --> E["Appium Server :4723"]
    E --> F["Android Device"]
    B --> G["HTML report"]
    G --> H["send_mail.py → Outlook email"]
```

- `driver_management` (session-scoped) creates one Appium session for the run.
- `test_data` loads `TestData/test_data_mitr.xlsx` via pandas.
- Tests call `Mitr_*` page objects; each encapsulates its screen's locators + actions.
- The main smoke test (`test_mpin_login`) logs in with MPIN, then loops every patient
  in the `Staff_with_company` column through appointments, reports, bills, profile,
  track-a-patient, and pre-health-check.

See [DOCUMENTATION.md](DOCUMENTATION.md) for detailed flow charts and the full
page-object / test reference.
