import time
from Utilities.config import get_otp, get_registration_mobile, get_registration_mpin

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

class Mitr_Registration:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 30)
        self.xpath_for_register_here_link = '//android.widget.TextView[@text="Register Here"]'
        self.xpath_for_mobile_number = '//android.widget.EditText[@text="Enter Mobile Number"]'
        self.xpath_for_get_otp_button = '//android.view.ViewGroup[@content-desc="Get OTP"]'
        self.xpath_for_enter_otp = 'new UiSelector().className("android.view.ViewGroup").instance(9)'
        self.xpath_for_submit_button = '//android.view.ViewGroup[@content-desc="Submit"]'



    def click_the_register_link(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_register_here_link)))
            register_here = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_register_here_link)
            register_here.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_mobile_number)))
            mobile_number_field = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_mobile_number)
            mobile_number_field.send_keys(get_registration_mobile())

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_get_otp_button)))
            get_otp_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_get_otp_button)
            get_otp_button.click()

            executed_list.append({
                "feature": "Click The Register Link",
                "status": "PASSED",
                "details": f"Register link clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click The Register Link",
                "status": "FAILED",
                "details": f"FAILED to click Register link"
            })

    def enter_otp_in_field(self, executed_list):
        try:
            otp = get_otp()
            for i, digit in enumerate(otp, start=9):  # instances 9–14
                otp_box = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                    f'new UiSelector().className("android.view.ViewGroup").instance({i})')
                otp_box.click()
                self.driver.execute_script("mobile: type", {"text": digit})
                # The 'mobile: type' script types text as if entered by the user through the device keyboard.
                time.sleep(0.3)

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_submit_button)))
            submit_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_submit_button)
            submit_button.click()

            executed_list.append({
                "feature": "Enter OTP In Field",
                "status": "PASSED",
                "details": f"OTP entered successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Enter OTP In Field",
                "status": "FAILED",
                "details": f"FAILED to enter OTP"
            })

    def Enter_MPIN_and_confirm_PIN(self, executed_list):
        try:
            mpin = get_registration_mpin()
            for i, digit in enumerate(mpin, start = 0):
                xpath_for_mpin_rows = f'new UiSelector().resourceId("text-input-outline").instance({i})'
                mpin_box = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, xpath_for_mpin_rows)
                mpin_box.click()
                self.driver.execute_script("mobile: type", {"text": digit})
                # The 'mobile: type' script types text as if entered by the user through the device keyboard.
                time.sleep(0.3)

            executed_list.append({
                "feature": "Enter MPIN And Confirm PIN",
                "status": "PASSED",
                "details": f"MPIN entered and confirmed successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Enter MPIN And Confirm PIN",
                "status": "FAILED",
                "details": f"FAILED to enter and confirm MPIN"
            })



