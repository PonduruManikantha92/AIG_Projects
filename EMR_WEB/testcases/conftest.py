import json
from datetime import time
from pathlib import Path
import pandas as pd
import pytest
from playwright.sync_api import Page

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
    file_path = r"C:\Users\10013887\PycharmProjects\Playwright_OneAig\TestData\TestData.xlsx"
    df = pd.read_excel(file_path)
    return df


@pytest.fixture(scope= 'function')
def login_page(page: Page, executed_list, read_excel):

    mobile_number = str(read_excel['Phone_number'].dropna().iloc[1])
    loginPage = OneAigLoginPage(page)
    loginPage.open_login_page(executed_list)
    loginPage.enter_phone_number(executed_list, mobile_number)

    request_otp_button_response = (loginPage.click_request_otp_button(executed_list))

    if request_otp_button_response is not None:
        # request body or payload
        url_sent_in_request = request_otp_button_response.request.url
        print(f'Url sent to Backend Request: {url_sent_in_request}')
        print(f'Request method is: {request_otp_button_response.request.method == "POST"}')
        data_sent_to_backend = request_otp_button_response.request.post_data_json
        print(f'Request Data sent to Backend: {data_sent_to_backend}')
        headers_sent_to_backend = request_otp_button_response.request.all_headers()
        print(f'Headers sent to Backend: {headers_sent_to_backend}')

        # response body
        print(f'Response Url is: {request_otp_button_response.url}')
        print(f'Response Headers are : {request_otp_button_response.all_headers()}')
        print(f'Response Status is: {request_otp_button_response.status}')
        print(f'Response Status text is: {request_otp_button_response.status_text}')
        print(f'Response content type is: {request_otp_button_response.header_value("content-type")}')
        print(f'Response json value is: {request_otp_button_response.text()}')


    loginPage.enter_otp(executed_list)

    submit_button_response = loginPage.click_submit_button(executed_list)
    if submit_button_response is not None:
        assert submit_button_response.status == 200
        assert submit_button_response.request.method == 'GET'
        headers = submit_button_response.all_headers()
        print(f'Headers:{headers}')

    return loginPage




