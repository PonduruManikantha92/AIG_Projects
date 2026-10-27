# EMR_WEB — QA Automation Framework

UI + API test automation for the AIG **OneAIG / EMR (HIS)** web application, built with
[Playwright](https://playwright.dev/python/) and [pytest](https://docs.pytest.org/),
using the Page Object Model. It runs a smoke suite, produces an HTML report, and emails
the result via Outlook.

> This project lives inside the `qa_automation` GitLab repo. The git repo root is the
> parent folder (`QA_Automation/`); all the automation code is under `EMR_WEB/`.

---

## Table of contents

- [What it does](#what-it-does)
- [Project structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup](#setup)
- [Test data (important)](#test-data-important)
- [Running the tests](#running-the-tests)
- [How it works](#how-it-works)
- [Reports and email](#reports-and-email)
- [What is and isn't committed](#what-is-and-isnt-committed)
- [Troubleshooting](#troubleshooting)

---

## What it does

The current smoke test (`testcases/test_ip_prism.py`) exercises the critical login +
navigation path:

1. Open the OneAIG login page.
2. Enter a mobile number (read from the test-data Excel file).
3. Request an OTP (and validate the backend request/response).
4. Enter the OTP and submit (and validate the employee-profile API response).
5. Open the **IP PRISM** section.

Every step records a PASSED/FAILED entry. After the run, results are written to JSON,
rendered into an HTML report, and emailed to the team.

---

## Project structure

```
EMR_WEB/
├── api/                        # API contract constants used to match network calls
│   ├── employee_profile_api.py #   endpoint + method for the post-login profile call
│   └── generate_otp_api.py     #   endpoint + method for the OTP request call
├── Page_Objects/               # Page Object Model classes (UI locators + actions)
│   ├── one_aig_page_login.py   #   login flow: open page, phone, OTP, submit
│   └── IP_PRISM.py             #   IP PRISM page actions
├── testcases/
│   ├── conftest.py             # pytest fixtures (test data, login flow, result logging)
│   └── test_ip_prism.py        # the smoke test
├── Utilities/
│   └── send_mail.py            # builds + sends the Outlook email report (Windows only)
├── TestData/
│   ├── TestData.template.xlsx  # COMMITTED template — copy this to create your own
│   └── TestData.xlsx           # YOUR real data (git-ignored, never committed)
├── Reports/                    # generated reports + results JSON (git-ignored)
├── run_smoke.py                # entry point: runs the smoke suite + emails the report
├── requirements.txt            # Python dependencies
├── pytest.ini                  # registers the `smoke` marker
├── README.md                   # this file
├── CONCEPTS.md                 # Python / Playwright / pytest concepts used, mapped to files
├── FLOWCHART.md                # Mermaid flowchart of the end-to-end execution flow
└── .gitignore
```

See also: [CONCEPTS.md](CONCEPTS.md) for a concept-to-file map, and
[FLOWCHART.md](FLOWCHART.md) for a visual flowchart of the whole run. Keep both updated
alongside code changes.

---

## Prerequisites

- **Windows** — the email step (`Utilities/send_mail.py`) uses Outlook via `pywin32`,
  so emailing only works on Windows with a configured Outlook desktop client.
- **Python 3.10+**
- **Microsoft Edge** installed — the smoke runner launches Chromium using the `msedge`
  channel in headed mode.
- Network access to the OneAIG NUAT environment (`https://nuat-oneaig.aighospitals.com`).

---

## Setup

From the `EMR_WEB/` folder:

```powershell
# 1. (recommended) create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. install dependencies
pip install -r requirements.txt

# 3. download the Playwright browser binaries
playwright install
```

---

## Test data (important)

The tests read login data from `TestData/TestData.xlsx`. **That real file is
git-ignored and never committed** (it may contain sensitive values), so after cloning
you must create your own from the committed template:

```powershell
# from EMR_WEB/
Copy-Item TestData\TestData.template.xlsx TestData\TestData.xlsx
```

Then open `TestData/TestData.xlsx` and fill in real values. The sheet is named
`Sheet1` and has these columns:

| Column         | Used by the tests? | Notes                                                        |
| -------------- | ------------------ | ------------------------------------------------------------ |
| `Login_Users`  | No (reference only)| Human-friendly label for the row.                            |
| `Phone_number` | **Yes**            | The login mobile number. The code reads the **2nd** row's value (`dropna().iloc[1]`), so keep at least two rows. |
| `IP_ID`        | No (reference only)| Patient/IP identifier, for future use.                       |

> Because the code uses `.iloc[1]`, the value that is actually used for login is the
> one in the **second** data row (row 3 in Excel, counting the header). Keep two rows.

The test-data file is located automatically relative to the repo
(`EMR_WEB/TestData/TestData.xlsx`), so no path editing is needed on any machine.

---

## Running the tests

### Full smoke run with report + email (normal use)

```powershell
# from EMR_WEB/
python run_smoke.py
```

This runs the smoke suite in a headed Edge browser, writes
`Reports/smoke_report.html`, and emails the result through Outlook.

### Just the tests (no email), handy while developing

```powershell
# from EMR_WEB/
pytest -v -s testcases/test_ip_prism.py -m smoke --browser chromium --browser-channel msedge --headed
```

The `smoke` marker is registered in `pytest.ini`.

---

## How it works

**Page Object Model.** Each page is a class under `Page_Objects/` that holds the
locators and the actions for that page. Tests call these methods instead of touching
locators directly, which keeps selectors in one place.

**Fixtures (`testcases/conftest.py`):**

- `read_excel` — loads `TestData/TestData.xlsx` into a pandas DataFrame, using a path
  resolved relative to the repo (works on any machine).
- `login_page` — runs the full login flow (open page → phone → request OTP → enter OTP
  → submit) and asserts the backend responses along the way. Tests that depend on being
  logged in just request this fixture.
- `executed_list` — a per-test list that page methods append PASSED/FAILED records to.
  After the test body finishes, the fixture appends these records to
  `Reports/execution_results.json`, prints a summary, and **fails the test if any step
  failed**.

**API contract checks.** `api/generate_otp_api.py` and `api/employee_profile_api.py`
hold the endpoint + HTTP method for key calls. The login page object waits for the
matching network response when clicking **Request OTP** and **Submit**, so the test
validates the API behavior, not just the UI.

> Note: the OTP entry fills a fixed value (`1` in each box), which works against the
> NUAT test environment. Adjust `enter_otp` in `one_aig_page_login.py` if that changes.

---

## Reports and email

- **`Reports/smoke_report.html`** — self-contained pytest-html report (open in a browser).
- **`Reports/execution_results.json`** — the feature-by-feature PASSED/FAILED records,
  consumed by `run_smoke.py` to build the email summary. Cleared at the start of each run.
- **Email** — `run_smoke.py` calls `Utilities/send_mail.py`, which composes an HTML
  summary table and sends it through the local Outlook client, attaching the HTML report.
  Recipients are currently hard-coded in `send_mail.py` (`mail.To` / `mail.CC`) — edit
  there to change them.

Allure is also available (`allure-pytest` is installed); results would go under
`Reports/allure-results/`.

---

## What is and isn't committed

Committed (safe): all source code, `requirements.txt`, `pytest.ini`,
`TestData/TestData.template.xlsx`.

Git-ignored (local only — see `.gitignore`): `.venv/`, `__pycache__/`, `.pytest_cache/`,
`.idea/`, `Reports/`, `allure-results/`, `allure-report/`, `corp-ca-bundle.pem`,
`_install_browsers.ps1`, and the **real** `TestData/TestData.xlsx`.

Rule of thumb: never commit real test data or machine-specific files. If you add new
sensitive files, add them to `.gitignore` first and verify with
`git check-ignore <path>` before staging.

---

## Troubleshooting

- **`FileNotFoundError` for `TestData.xlsx`** — you haven't created it yet. Copy the
  template (see [Test data](#test-data-important)).
- **Browser won't launch / channel error** — make sure Microsoft Edge is installed, and
  that you ran `playwright install`.
- **Email not sent / `pywin32` errors** — the email step only works on Windows with a
  configured Outlook desktop client. The tests themselves still run without it; only the
  final mail step is affected.
- **Login fails at OTP** — confirm the NUAT environment still accepts the fixed test OTP
  and that the `Phone_number` in row 2 of your `TestData.xlsx` is valid.
