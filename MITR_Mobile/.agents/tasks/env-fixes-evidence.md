# Env-var fixes: verification evidence

No secret values are recorded here.

## Install
- `.venv\Scripts\python.exe -m pip install -r requirements.txt`: succeeded. Installed pandas 2.2.3, numpy, openpyxl, pywin32 312, python-dotenv 1.2.4. pytest-html 4.1.1, appium-python-client 5.2.4 and selenium 4.36.0 were already present.
- The old pins could not install on Python 3.13, so they were changed: `pytest==8.4.3` (does not exist, now 8.4.2), `pandas==2.2.0` (no 3.13 wheel, now 2.2.3), `appium-python-client==4.4.0` with `selenium==4.15.0` (conflicting, now 5.2.4 and 4.36.0, the versions already in the .venv). `pyodbc` removed.

## `python -m pytest --collect-only -q`
```
testCases/test_Mitr_Login_Page.py::Test_the_Mitr_Login_Page::test_mitr_guest_login
testCases/test_Mitr_Login_Page.py::Test_the_Mitr_Login_Page::test_mpin_login
2 tests collected in 0.03s
```
No ImportError and no unknown-marker warning. Collection ran with a `.env` present, and no values are read at import time.

## Imports (`python -c "import <module>"`)
OK: Utilities.config, Utilities.send_mail, Utilities.customLogger, Page_Objects.Page_Appointments, Page_Book_Appointments, Page_Home, Page_In_Patient, Page_Login, Page_My_Bills, Page_My_Reports, Page_patient_dropdown_options, Page_Profile, Page_Registration.

## Required variable raised at use time only
With `MITR_MPIN` removed from the environment, `import Utilities.config` succeeded. `config.get_mpin()` then raised `RuntimeError: Required environment variable 'MITR_MPIN' is not set. ...`.

## Secret grep
Searched the repo (excluding .venv, Reports, Logs, *.html, .env, .agents, .idea) for the old UDID, MPIN, OTP, login phone number and email addresses. The first pass found the OTP in `Page_Registration.py`, which was then switched to `get_otp()`. No remaining matches for those values.
Remaining, left unchanged and out of the review's scope: patient/doctor names in `Page_Book_Appointments.py` and `Page_patient_dropdown_options.py`, and a different 8-digit registration MPIN in `Page_Registration.py`.

## Not touched (as instructed)
- `driver.quit()` in `test_mitr_guest_login` on the session-scoped driver, so later tests in the same session fail.
- `main.py` (PyCharm template).
- The mail signature name in `send_mail.py`.
- No device tests were run.

## Iteration 2
Pinned pywin32==312, openpyxl==3.1.5, python-dotenv==1.2.4 in requirements.txt (installed versions). Re-ran pytest --collect-only -q: see result below.
Registration literals in Page_Registration.py left as-is (outside scope; needs user decision).
