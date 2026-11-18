import config as app_config
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options as EdgeOptions
import pandas as pd
import pyodbc
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import json


def pytest_addoption(parser):
    parser.addoption("--browser", action="store", default=app_config.BROWSER,
                     help="Type in browser name e.g. chrome or edge")


@pytest.fixture(scope="class")
def browser(request):
    return request.config.getoption("--browser")


@pytest.fixture(scope="class")
def browser_setup(browser):
    if browser == "edge":
        edge_options = EdgeOptions()
        edge_options.add_argument("--ignore-certificate-errors")
        edge_options.add_argument("--allow-running-insecure-content")  # Allow HTTP content instead of https content
        edge_options.add_argument("--disable-features=BlockInsecurePrivateNetworkRequests")
        edge_options.add_argument("--disable-features=SSLHandshake")
        driver = webdriver.Edge(options=edge_options)
    elif browser == "chrome":
        chrome_options = ChromeOptions()
        chrome_options.add_argument("--disable-features=SSLHandshake")
        chrome_options.add_argument("--allow-running-insecure-content")  # Allow HTTP content instead of https content
        chrome_options.add_argument("--ignore-certificate-errors")
        chrome_options.add_argument("--disable-features=BlockInsecurePrivateNetworkRequests")
        driver = webdriver.Chrome(options=chrome_options)

    else:
        raise ValueError(f"Unsupported browser: {browser}")

    driver.implicitly_wait(app_config.IMPLICIT_WAIT_SECONDS)
    driver.maximize_window()
    yield driver
    driver.quit()


########## PyTest HTML Report ############
def pytest_configure(config):
    # Check if pytest-html is being used
    if hasattr(config, 'metadata'):
        config.metadata['Project Name'] = 'HIS'
        config.metadata['Module Name'] = 'LoginTesting'
        config.metadata['Tester'] = app_config.TESTER_NAME


@pytest.hookimpl(optionalhook=True)
def pytest_metadata(metadata):
    # Your existing hook logic
    pass


@pytest.fixture(scope="class")
def pandas_excel():
    def _load_data(sheet_name):
        file_path = str(app_config.HIS_TEST_DATA_PATH)
        return pd.read_excel(file_path, sheet_name=sheet_name)
    return _load_data


@pytest.fixture(scope="session")
def executed_list(request):
    steps = []

    yield steps

    report_dir = app_config.REPORTS_DIR
    report_dir.mkdir(parents=True, exist_ok=True)

    result_file = report_dir / app_config.EXECUTION_RESULTS_NAME

    with open(result_file, "w", encoding="utf-8") as file:
        json.dump(steps, file, indent=4, ensure_ascii=False)

    print(f"\nExecution results saved to: {result_file}")
    print(f"Total recorded steps: {len(steps)}")
