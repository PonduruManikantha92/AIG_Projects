# AIG Mitr — Android Automation Framework

End-to-end and smoke test automation for the **AIG Mitr** Android application
(`com.aig.aigmitr`), a patient / healthcare app. The suite is built with
**Python + Appium (UiAutomator2) + Selenium + pytest** and follows the
**Page Object Model (POM)** pattern.

---

## Table of Contents

1. [High-Level Architecture](#1-high-level-architecture)
2. [Project Structure](#2-project-structure)
3. [Execution Flow](#3-execution-flow)
4. [Driver & Fixture Lifecycle](#4-driver--fixture-lifecycle)
5. [Page Objects Reference](#5-page-objects-reference)
6. [Test Cases Reference](#6-test-cases-reference)
7. [Smoke Test Journey (Flow Chart)](#7-smoke-test-journey-flow-chart)
8. [Utilities](#8-utilities)
9. [Reporting & Email Notification](#9-reporting--email-notification)
10. [How to Run](#10-how-to-run)
11. [Prerequisites & Configuration](#11-prerequisites--configuration)
12. [Known Issues & Improvement Notes](#12-known-issues--improvement-notes)

---

## 1. High-Level Architecture

The framework separates **test logic** (what to verify) from **UI interaction logic**
(how to drive each screen). Tests call page objects; page objects talk to Appium;
Appium drives the real Android device.

```mermaid
flowchart TD
    subgraph Runner["Test Runner Layer"]
        RS["run_smoke.py"]
        PT["pytest"]
    end

    subgraph Tests["Test Layer"]
        TC["testCases/test_Mitr_Login_Page.py"]
        CF["conftest.py (fixtures + report hooks)"]
    end

    subgraph POM["Page Object Layer"]
        BP["BasePage"]
        PO["Mitr_* Page Objects"]
    end

    subgraph Util["Utilities Layer"]
        CFG["config.py (capabilities)"]
        LOG["customLogger.py"]
        MAIL["send_mail.py"]
        DATA["TestData/*.xlsx"]
    end

    subgraph Infra["Infrastructure"]
        APPIUM["Appium Server :4723"]
        DEVICE["Android Device<br/>com.aig.aigmitr"]
    end

    RS --> PT
    PT --> TC
    PT --> CF
    TC --> PO
    CF --> CFG
    CF --> DATA
    PO --> BP
    TC --> LOG
    CF --> APPIUM
    PO --> APPIUM
    APPIUM --> DEVICE
    RS --> MAIL
    PT --> MAIL
```

**Layer responsibilities:**

| Layer | Responsibility |
|-------|----------------|
| Test Runner | Kicks off pytest, applies markers, generates reports, triggers email |
| Test Layer | Declares scenarios, orchestrates page objects, provides fixtures/hooks |
| Page Object | One class per app screen; encapsulates locators + actions |
| Utilities | Appium capabilities, logging, Excel data, email notification |
| Infrastructure | Appium server + physical/virtual Android device under test |

---

## 2. Project Structure

```
MITR_Mobile/
├── main.py                     # IDE-generated placeholder (not used by the suite)
├── run_smoke.py                # Entry point: runs smoke tests then emails result
├── requirements.txt            # Python dependencies
├── report.html / reports.html / smoke_report.html   # Generated reports
│
├── Page_Objects/               # Page Object Model classes (one per app screen)
│   ├── BasePage.py             # Base class: driver + WebDriverWait helpers
│   ├── Page_Login.py           # Mitr_Login_Page   — login, OTP, MPIN, patient select
│   ├── Page_Home.py            # Mitr_Home_Page     — home services, track patient, health check
│   ├── Page_Appointments.py    # Mitr_Appointments  — appointments footer tab
│   ├── Page_Book_Appointments.py # Mitr_Book_Appointment — full booking journey
│   ├── Page_My_Bills.py        # Mitr_My_Bills      — bills footer tab + view bill
│   ├── Page_My_Reports.py      # Mitr_My_Reports    — reports, prescriptions, non-AIG
│   ├── Page_Profile.py         # Mitr_My_Profile    — profile, patient profile, requests
│   ├── Page_Registration.py    # Mitr_Registration  — new-user registration
│   ├── Page_In_Patient.py      # Mitr_IP            — in-patient entry
│   └── Page_patient_dropdown_options.py # Mitr_Patient_Dropdown — switch patient
│
├── testCases/
│   ├── conftest.py             # Fixtures: driver_management, test_data; report hooks
│   └── test_Mitr_Login_Page.py # Test scenarios
│
├── TestData/
│   └── test_data_mitr.xlsx     # Excel test data (e.g. "Staff_with_company" column)
│
├── Utilities/
│   ├── config.py               # Env-driven Appium capabilities, paths, credentials
│   ├── customLogger.py         # LogGen logger factory
│   └── send_mail.py            # Smoke test email notification (via Outlook COM)
│
├── Logs/
│   └── LogReports.log          # Appended log output
│
└── Reports/
    └── smoke_report*.html      # Timestamped HTML smoke reports
```

---

## 3. Execution Flow

What happens from the moment you launch `run_smoke.py`:

```mermaid
flowchart TD
    A["Start: python run_smoke.py"] --> B["subprocess runs pytest<br/>-m smoke on test_Mitr_Login_Page.py"]
    B --> C["pytest collects tests<br/>+ loads conftest.py"]
    C --> D["driver_management fixture:<br/>create Appium Remote session"]
    D --> E["Run @pytest.mark.smoke test:<br/>test_mpin_login"]
    E --> F["Page objects drive the app<br/>screen by screen"]
    F --> G["pytest_runtest_makereport hook<br/>counts pass/fail"]
    G --> H["Session ends: driver.quit()"]
    H --> I["HTML report written to<br/>Reports/smoke_report.html"]
    I --> J["run_smoke.py reads return code<br/>status = PASSED / FAILED"]
    J --> K["send_smoke_test_mail():<br/>email report via Outlook"]
    K --> L["End"]
```

> **Note:** In `run_smoke.py` the email's `passed`/`failed` counts are currently
> hardcoded (`passed=1, failed=0`). See [section 12](#12-known-issues--improvement-notes).

---

## 4. Driver & Fixture Lifecycle

`conftest.py` provides two fixtures and a report hook.

```mermaid
sequenceDiagram
    participant PT as pytest
    participant CF as conftest.py
    participant CFG as config.py
    participant AP as Appium Server
    participant T as Test Method

    PT->>CF: request driver_management (session scope)
    CF->>CFG: load CAPABILITIES + APPIUM_SERVER_URL
    CF->>AP: webdriver.Remote(url, options)
    AP-->>CF: driver session
    CF-->>T: yield driver

    PT->>CF: request test_data (function scope)
    CF->>CF: pd.read_excel(test_data_mitr.xlsx)
    CF-->>T: DataFrame

    T->>T: run assertions / page actions
    PT->>CF: pytest_runtest_makereport
    CF->>CF: increment passed_count / failed_count

    Note over CF,AP: session teardown
    CF->>AP: driver.quit()
```

| Fixture | Scope | Returns | Purpose |
|---------|-------|---------|---------|
| `driver_management` | `session` | Appium `WebDriver` | One shared driver for the whole run; quits at teardown |
| `test_data` | `function` | pandas `DataFrame` | Loads the Excel test data file per test |

The `pytest_runtest_makereport` hookwrapper tallies `passed_count` / `failed_count`
on the `call` phase of each test.

---

## 5. Page Objects Reference

Every page object takes the Appium `driver` in its constructor and builds a
`WebDriverWait(driver, 30)`. Locators are stored as instance attributes and actions
are exposed as methods. Most use `AppiumBy.ANDROID_UIAUTOMATOR`,
`AppiumBy.ACCESSIBILITY_ID`, or `AppiumBy.XPATH`.

```mermaid
classDiagram
    class BasePage {
        +driver
        +wait: WebDriverWait(30)
        +wait_for_visibility(by, locator)
    }

    class Mitr_Login_Page {
        +click_guest_login_button()
        +user_login_button()
        +enter_mobile_number(mobile_number)
        +click_get_otp_button()
        +enter_otp_in_field()
        +click_submit_button()
        +enter_MPIN()
        +confirm_MPIN()
        +select_a_patient(patient_name)
    }

    class Mitr_Home_Page {
        +click_home_button()
        +click_book_appointment()
        +click_track_a_patient()
        +click_pre_health_check()
        +click_home_services()
    }

    class Mitr_Appointments {
        +select_appointments_from_footer()
    }

    class Mitr_Book_Appointment {
        +click_book_appointment()
    }

    class Mitr_My_Reports {
        +select_reports_from_footer()
        +reports_selection_my_reports()
        +prescription()
        +select_non_aig_reports()
    }

    class Mitr_My_Bills {
        +select_bills_from_footer()
    }

    class Mitr_My_Profile {
        +select_profile_from_footer()
    }

    class Mitr_Registration {
        +click_the_register_link()
        +enter_otp_in_field()
        +Enter_MPIN_and_confirm_PIN()
    }

    class Mitr_Patient_Dropdown {
        +click_the_drop_down()
        +click_switch_option()
        +select_patient(patient_name)
    }

    class Mitr_IP {
        +click_in_patient_in_home_screen()
    }

    BasePage <|.. Mitr_Login_Page : (recommended)
    BasePage <|.. Mitr_Home_Page : (recommended)
```

> **Note:** `BasePage` exists and is the recommended parent, but the current page
> objects each re-declare `driver` and `wait` rather than inheriting. New pages
> should extend `BasePage`.

### 5.1 `BasePage` (`BasePage.py`)
Shared helper base. Holds `driver`, a 30s `WebDriverWait`, and `wait_for_visibility(by, locator)`
which waits for and returns a visible element.

### 5.2 `Mitr_Login_Page` (`Page_Login.py`)
Handles all entry paths into the app.

| Method | Action |
|--------|--------|
| `click_guest_login_button()` | Taps "Continue As Guest" |
| `user_login_button()` | Taps "Login" |
| `enter_mobile_number(mobile_number)` | Types mobile number |
| `click_get_otp_button()` | Taps "Get OTP" |
| `enter_otp_in_field()` | Types 6-digit OTP across OTP boxes using `mobile: type` |
| `click_submit_button()` | Selects mobile number, taps "Submit" |
| `enter_MPIN()` | Types 4-digit MPIN into `text-input-outline` boxes |
| `confirm_MPIN()` | Re-enters MPIN into `EditText` instances 4–7 |
| `select_a_patient(patient_name)` | Taps a patient by accessibility id |

### 5.3 `Mitr_Home_Page` (`Page_Home.py`)
The richest page object. Drives home-screen journeys.

| Method | Action |
|--------|--------|
| `click_home_button()` | Returns to Home |
| `click_book_appointment()` | Full "book appointment via Medical Gastro → doctor → request call back → cancel → back ×3" flow |
| `click_track_a_patient()` | Opens Track-a-Patient (endo tracker) then backs out |
| `click_pre_health_check()` | Preventive Health Checkup → Essential Wellness pack → Female option → back ×2 |
| `click_home_services()` | Cycles Nurse / Personal Care / Lab Samples / Physiotherapy requests, cancelling each |

### 5.4 `Mitr_Appointments` (`Page_Appointments.py`)
Single action: `select_appointments_from_footer()` taps the "Appointments" footer tab.
Wrapped in `try/except` for `TimeoutException` / `NoSuchElementException`.

### 5.5 `Mitr_Book_Appointment` (`Page_Book_Appointments.py`)
`click_book_appointment()` runs the complete booking journey: open booking → search by
doctor ("Rakesh Kalapala") → pick doctor → "Tomorrow" → 10:30 AM slot → Pay Online →
Proceed → Pay as per MOU → prints booking-details card values (patient, doctor, amount,
date, time) → "Back to Appointments".

### 5.6 `Mitr_My_Reports` (`Page_My_Reports.py`)

| Method | Action |
|--------|--------|
| `select_reports_from_footer()` | Taps "My Reports" footer tab |
| `reports_selection_my_reports()` | Opens a specific report (LFT), then backs out |
| `prescription()` | Opens Prescription tab → View Prescription → cancel |
| `select_non_aig_reports()` | Opens Non-AIG Reports → View → Close |

All methods guard against `TimeoutException` / `NoSuchElementException`.

### 5.7 `Mitr_My_Bills` (`Page_My_Bills.py`)
`select_bills_from_footer()` taps "My Bills" footer tab → "View" the first bill →
closes it. Guarded with `try/except`.

### 5.8 `Mitr_My_Profile` (`Page_Profile.py`)
`select_profile_from_footer()` taps "Profile" footer → "Patient Profile" (then back) →
"My Requests" (then back).

### 5.9 `Mitr_Registration` (`Page_Registration.py`)

| Method | Action |
|--------|--------|
| `click_the_register_link()` | "Register Here" → enter mobile number → "Get OTP" |
| `enter_otp_in_field()` | Types OTP then taps "Submit" |
| `Enter_MPIN_and_confirm_PIN()` | Types an 8-digit MPIN+confirm sequence |

### 5.10 `Mitr_Patient_Dropdown` (`Page_patient_dropdown_options.py`)

| Method | Action |
|--------|--------|
| `click_the_drop_down()` | Opens the patient dropdown |
| `click_switch_option()` | Taps "Switch" |
| `select_patient(patient_name)` | Scrolls (up to 5 times) to find and select the patient; raises if not found |

### 5.11 `Mitr_IP` (`Page_In_Patient.py`)
`click_in_patient_in_home_screen()` taps the "In Patient" home-screen tile.

---

## 6. Test Cases Reference

Defined in `testCases/test_Mitr_Login_Page.py` inside class `Test_the_Mitr_Login_Page`.

| Test method | Marker | Flow summary |
|-------------|--------|--------------|
| `test_mitr_guest_login` | — | Guest login → book appointment → track a patient |
| `test_mpin_login` | `@smoke` | MPIN login, then loops all patients from Excel through appointments, reports, bills, profile, track patient, pre-health-check |
| `test_registration_page` | — | Register link → enter OTP |
| `test_book_appointments_staff_attached_with_company` | — | MPIN login → select patient → book appointment → switch patient via dropdown |
| `test_click_the_dropdown` | — | MPIN login, loop patients and switch each via dropdown |

Test data: `test_mpin_login` and `test_click_the_dropdown` read the
`Staff_with_company` column from `test_data_mitr.xlsx` and iterate every patient.

---

## 7. Smoke Test Journey (Flow Chart)

This is the main smoke scenario `test_mpin_login` — the one wired into `run_smoke.py`.

```mermaid
flowchart TD
    A["enter_MPIN() — login with MPIN from MITR_MPIN"] --> B["Read patient list from Excel<br/>(Staff_with_company column)"]
    B --> C{"For each patient"}
    C --> D["select_a_patient(name)"]
    D --> E["Appointments footer tab"]
    E --> F["Reports footer tab"]
    F --> G["My Reports → open LFT report"]
    G --> H["Prescription → View → cancel"]
    H --> I["Non-AIG Reports → View → close"]
    I --> J["Bills footer tab → View → close"]
    J --> K["Profile footer → Patient Profile → My Requests"]
    K --> L["Home button"]
    L --> M["Track a Patient → back"]
    M --> N["Home button"]
    N --> O["Pre Health Check → back"]
    O --> P["Home button"]
    P --> C
    C -->|"all patients done"| Q["End test"]

    style A fill:#e3f2fd
    style Q fill:#e8f5e9
```

Each step is logged with `self.logger.info(...)` so the log and HTML report show
exactly where a run is in the journey.

---

## 8. Utilities

### 8.1 `config.py`
Holds the Appium `CAPABILITIES` dict and `APPIUM_SERVER_URL`.

```python
CAPABILITIES = {
    "appium:deviceName": "Redmi A5",
    "appium:udid": "<MITR_UDID>",
    "platformName": "Android",
    "appium:platformVersion": "15",
    "appium:automationName": "UiAutomator2",
    "appium:appPackage": "com.aig.aigmitr",
    "appium:appActivity": "com.aig.aigmitr.MainActivity",
    "noReset": True,
}
APPIUM_SERVER_URL = "http://localhost:4723"
```

> `noReset: True` keeps app state (and login) between sessions — update
> `deviceName` / `udid` / `platformVersion` to match your connected device.

### 8.2 `customLogger.py`
`LogGen.loggen()` returns a root logger that appends to `Logs/LogReports.log` with the
format `timestamp - name - level - message` at `INFO` level.

### 8.3 `send_mail.py`
`send_smoke_test_mail(status, passed, failed)` builds an HTML summary table and sends it
through the local **Outlook** application via COM (`win32com.client`), attaching
`Reports/smoke_report.html`. It waits for the report file size to stabilize before
sending (ensuring the report finished writing).

---

## 9. Reporting & Email Notification

```mermaid
flowchart LR
    A["pytest-html plugin"] --> B["Reports/smoke_report.html<br/>(self-contained)"]
    B --> C["send_smoke_test_mail()"]
    C --> D["Outlook COM"]
    D --> E["Email to AIG recipients<br/>with HTML summary + attachment"]
```

- Reports are generated via `--html=Reports/smoke_report.html --self-contained-html`.
- The email subject encodes status and pass/fail counts, e.g.
  `MITR Smoke Execution - PASSED | Passed:1 | Failed:0`.
- Recipients and CC are configured inside `send_mail.py`.

---

## 10. How to Run

Run commands from the inner project directory `MITR_Mobile`.

**Set up the environment:** see the setup section in section 11.

**Run the full test file:**
```powershell
python -m pytest testCases/test_Mitr_Login_Page.py
```

**Run only smoke tests with an HTML report:**
```powershell
python -m pytest testCases/test_Mitr_Login_Page.py -m smoke --html=Reports/smoke_report.html --self-contained-html
```

**Run the smoke suite and email the result:**
```powershell
python run_smoke.py
```

---

## 11. Prerequisites & Configuration

1. **Start the Appium server** so it listens on port 4723:
   ```powershell
   appium
   ```
2. **Connect the Android device** and confirm it is visible:
   ```powershell
   adb devices
   ```
3. **Configure the device** through environment variables or `.env` (see below).
4. The **AIG Mitr app** (`com.aig.aigmitr`) must be installed on the device.
5. For email: a configured **Outlook desktop** client is required (uses COM automation).

### Setup and environment variables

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

**Dependency versions** (`requirements.txt`):

| Package | Version |
|---------|---------|
| appium-python-client | 5.2.4 |
| selenium | 4.36.0 |
| pytest | 8.4.2 |
| pytest-html | 4.1.1 |
| pandas | 2.2.3 |
| openpyxl, pywin32, python-dotenv | latest |

---

## 12. Known Issues & Improvement Notes

These are observations from the current code — not blockers, but worth addressing:

- **Hardcoded email counts.** `run_smoke.py` passes `passed=1, failed=0` to the email
  regardless of real results. The `passed_count` / `failed_count` tallied in
  `conftest.py` are not wired through. Consider exporting the real counts.
- **`BasePage` not inherited.** Page objects re-declare `driver` and `wait` instead of
  extending `BasePage`. Inheriting would remove duplication.
- **`time.sleep` usage.** Several pages use fixed sleeps (e.g. `time.sleep(5)`). Prefer
  explicit `WebDriverWait` conditions for stability and speed.
- **Hardcoded test values.** Doctor name, slot time, and
  patient names are hardcoded in page objects. Consider moving these to test data/config.
- **Brittle locators.** Many locators rely on `instance(n)` indexes
  (e.g. `ImageView.instance(5)`) and empty-string text, which break easily on UI changes.
  Prefer stable accessibility ids or resource ids where possible.
- **Logger handler duplication.** `LogGen.loggen()` adds a new `FileHandler` on every
  call to the root logger, which can produce duplicate log lines. Guard against adding
  handlers more than once.
- **`main.py`** is the default PyCharm placeholder and is unused by the suite.
```