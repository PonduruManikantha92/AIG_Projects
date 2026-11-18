"""Central settings. Values come from environment variables / the repo-root .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")


def _path(name, default):
    value = Path(os.getenv(name) or default)
    return value if value.is_absolute() else ROOT_DIR / value


# Application under test (HIS)
HIS_URL = os.getenv("HIS_URL", "")
HIS_USERNAME = os.getenv("HIS_USERNAME", "")
HIS_PASSWORD = os.getenv("HIS_PASSWORD", "")

# RIS application (HIS_UAT/Inventory/ris.py)
RIS_URL = os.getenv("RIS_URL", "")
RIS_USERNAME = os.getenv("RIS_USERNAME", "")
RIS_PASSWORD = os.getenv("RIS_PASSWORD", "")
RIS_SEARCH_ID = os.getenv("RIS_SEARCH_ID", "")
RIS_TEST_PHONE = os.getenv("RIS_TEST_PHONE", "")

# Input data files
INVENTORY_TEST_DATA_PATH = _path("INVENTORY_TEST_DATA_PATH", "Excel_Test_Data/Inventory_Test_Data.xlsx")
HIS_TEST_DATA_PATH = _path("HIS_TEST_DATA_PATH", "TestData/HIS_DATA_WorkBook.xlsx")
HRMS_USERS_XLSX = _path("HRMS_USERS_XLSX", Path.home() / "Downloads" / "one_aig_active_users.xlsx")
HIS_USERS_XLSX = _path("HIS_USERS_XLSX", Path.home() / "Downloads" / "HIS_Finale.xlsx")
COMMON_IDS_OUTPUT_XLSX = _path("COMMON_IDS_OUTPUT_XLSX", Path.home() / "Downloads" / "common_employee_ids.xlsx")

# Output locations
REPORTS_DIR = _path("REPORTS_DIR", "Reports")
LOG_DIR = _path("LOG_DIR", "Logs")
LOG_FILE_NAME = os.getenv("LOG_FILE_NAME", "LogReports.log")
SCREENSHOT_DIR = _path("SCREENSHOT_DIR", "Screenshots")
SMOKE_REPORT_NAME = os.getenv("SMOKE_REPORT_NAME", "smoke_report.html")
EXECUTION_RESULTS_NAME = "execution_results.json"

# Browser and timeouts
BROWSER = os.getenv("BROWSER", "chrome")
IMPLICIT_WAIT_SECONDS = int(os.getenv("IMPLICIT_WAIT_SECONDS", "10"))
EXPLICIT_WAIT_SECONDS = int(os.getenv("EXPLICIT_WAIT_SECONDS", "30"))

# Report metadata and mail
TESTER_NAME = os.getenv("TESTER_NAME", "Mani")
MAIL_TO = os.getenv("MAIL_TO", "")
MAIL_CC = os.getenv("MAIL_CC", "")

SMOKE_REPORT_PATH = REPORTS_DIR / SMOKE_REPORT_NAME
LOG_FILE = LOG_DIR / LOG_FILE_NAME


def screenshot_path(file_name):
    """Return the full screenshot path as a string, creating the folder if needed."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    return str(SCREENSHOT_DIR / file_name)
