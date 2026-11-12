import json
from datetime import time
from pathlib import Path
import pandas as pd
import pytest
from playwright.sync_api import Page
from Utilities.login_utils import do_login

from Page_Objects.one_aig_page_login import OneAigLoginPage

# Shared results file consumed by run_smoke.py to build the email report.
# Resolved relative to the project root (one level above this testcases/ dir).
RESULTS_FILE = Path(__file__).resolve().parent.parent / "Reports" / "execution_results.json"

@pytest.fixture
def executed_list():
    """Collects a per-test record of each executed feature/step.

    Page Object methods append dicts of the shape:
        {"feature": str, "status": "PASSED" | "FAILED", "details": str}

    After the test body finishes, we append this test's records to
    Reports/execution_results.json (so run_smoke.py can build the email
    report), print a summary, and fail the test if any step FAILED.
    """
    records = []

    yield records

    # Persist this test's records to the shared results file.
    # run_smoke.py clears this file before the run, so we accumulate
    # across tests by reading what's already there and appending.
    try:
        RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)

        existing = []
        if RESULTS_FILE.exists():
            try:
                with open(RESULTS_FILE, "r", encoding="utf-8") as file:
                    existing = json.load(file)
            except (ValueError, OSError):
                existing = []

        existing.extend(records)

        with open(RESULTS_FILE, "w", encoding="utf-8") as file:
            json.dump(existing, file, indent=2)
    except OSError as exc:
        print(f"WARNING: could not write {RESULTS_FILE}: {exc}")

    # Summary after the test body runs
    print("\n===== Executed Steps Summary =====")
    for entry in records:
        print(f'[{entry["status"]}] {entry["feature"]} - {entry["details"]}')
    print("==================================")

    failed = [entry for entry in records if entry["status"] == "FAILED"]
    if failed:
        failed_features = ", ".join(entry["feature"] for entry in failed)
        pytest.fail(f"The following steps failed: {failed_features}", pytrace=False)


@pytest.fixture
def read_excel():
    file_path = Path(__file__).resolve().parent.parent/"TestData"/"TestData.xlsx"
    df = pd.read_excel(file_path)
    return df




@pytest.fixture(scope='function')
def login_page(page: Page, executed_list, read_excel):

    # Read doctor's mobile number from Excel (index 1)
    mobile_number = str(read_excel['Phone_number'].dropna().iloc[1])

    # Reuse the common login function
    loginPage = do_login(page, executed_list, mobile_number)

    return loginPage
