import os
import sys
import json
from Utilities.send_mail import send_smoke_test_mail

import pandas as pd
import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from Utilities.config import get_capabilities, APPIUM_SERVER_URL, TEST_DATA_FILE, REPORT_DIR


sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))



@pytest.fixture
def test_data():
    df = pd.read_excel(TEST_DATA_FILE)
    return df


@pytest.fixture(scope="session")
def driver_management():
    options = UiAutomator2Options().load_capabilities(get_capabilities())
    driver =webdriver.Remote(APPIUM_SERVER_URL, options=options)
    yield driver
    driver.quit()





passed_count = 0
failed_count = 0


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    global passed_count
    global failed_count

    if report.when == "call":

        if report.passed:
            passed_count += 1

        elif report.failed:
            failed_count += 1


@pytest.fixture
def executed_list(request):
    steps = []

    yield steps

    report_dir = REPORT_DIR
    report_dir.mkdir(parents=True, exist_ok=True)

    result_file = report_dir / "execution_results.json"

    with open(result_file, "w", encoding="utf-8") as file:
        json.dump(steps, file, indent=4, ensure_ascii=False)

    print(f"\nExecution results saved to: {result_file}")
    print(f"Total recorded steps: {len(steps)}")
