import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load .env once. Real environment variables take precedence over .env values.
load_dotenv(PROJECT_ROOT / ".env", override=False)


def get_required_env(name):
    """Return the env var value, or raise a clear error naming the missing variable."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Required environment variable '{name}' is not set. "
            f"Set it in the environment or in {PROJECT_ROOT / '.env'} (see .env.example)."
        )
    return value


def resolve_path(value):
    """Resolve a path against the project root unless it is already absolute."""
    path = Path(value)
    return path if path.is_absolute() else PROJECT_ROOT / path


def get_capabilities():
    return {
        "appium:deviceName": os.getenv("MITR_DEVICE_NAME", "Galaxy F36 5G"),
        "appium:udid": get_required_env("MITR_UDID"),
        "platformName": "Android",
        "appium:platformVersion": os.getenv("MITR_PLATFORM_VERSION", "16"),
        "appium:automationName": "UiAutomator2",
        "appium:appPackage": os.getenv("MITR_APP_PACKAGE", "com.aig.aigmitr"),
        "appium:appActivity": os.getenv("MITR_APP_ACTIVITY", "com.aig.aigmitr.MainActivity"),
        "noReset": os.getenv("MITR_NO_RESET", "true").strip().lower() in ("1", "true", "yes", "on"),
    }


APPIUM_SERVER_URL = os.getenv("APPIUM_SERVER_URL", "http://localhost:4723")

LOG_DIR = resolve_path(os.getenv("MITR_LOG_DIR", "Logs"))
REPORT_DIR = resolve_path(os.getenv("MITR_REPORT_DIR", "Reports"))
TEST_DATA_FILE = resolve_path(os.getenv("MITR_TEST_DATA_FILE", "TestData/test_data_mitr.xlsx"))


def get_mpin():
    return get_required_env("MITR_MPIN")


def get_otp():
    return get_required_env("MITR_OTP")


def get_login_mobile():
    return get_required_env("MITR_LOGIN_MOBILE")


def get_registration_mobile():
    return get_required_env("MITR_REGISTRATION_MOBILE")


def get_registration_mpin():
    return get_required_env("MITR_REGISTRATION_MPIN")


def get_mail_to():
    return os.getenv("MAIL_TO", "").strip()


def get_mail_cc():
    return os.getenv("MAIL_CC", "").strip()
