import time
from Utilities.config import get_otp, get_mpin, get_login_mobile

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

from selenium.webdriver.support import expected_conditions as EC



class Mitr_Login_Page:
    def __init__(self, driver):
        self.driver = driver
        self.xpath_for_continue_as_guest = 'new UiSelector().description("Continue As Guest")'
        self.xpath_for_default_login_button = 'new UiSelector().description("Login")'
        self.xpath_for_enter_mobile_number = 'new UiSelector().text("Enter Mobile Number")'
        self.xpath_for_get_otp_button = 'new UiSelector().description("Get OTP")'
        self.xpath_for_submit_button = 'new UiSelector().description("Submit")'
        self.wait = WebDriverWait(self.driver, 30)

    def click_guest_login_button(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_continue_as_guest)))
            self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_continue_as_guest).click()

            executed_list.append({
                "feature": "Click Guest Login Button",
                "status": "PASSED",
                "details": f"Guest login button clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Guest Login Button",
                "status": "FAILED",
                "details": f"FAILED to click Guest login button"
            })

    def user_login_button(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_default_login_button)))
            self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_default_login_button).click()

            executed_list.append({
                "feature": "User Login Button",
                "status": "PASSED",
                "details": f"User login button clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "User Login Button",
                "status": "FAILED",
                "details": f"FAILED to click User login button"
            })


    def enter_mobile_number(self, mobile_number, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_enter_mobile_number)))
            mobile_number_field = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_enter_mobile_number)
            mobile_number_field.send_keys(mobile_number)

            executed_list.append({
                "feature": "Enter Mobile Number",
                "status": "PASSED",
                "details": f"Mobile number entered successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Enter Mobile Number",
                "status": "FAILED",
                "details": f"FAILED to enter Mobile number"
            })

    def click_get_otp_button(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_get_otp_button)))
            get_otp = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_get_otp_button)
            get_otp.click()

            executed_list.append({
                "feature": "Click Get OTP Button",
                "status": "PASSED",
                "details": f"Get OTP button clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Get OTP Button",
                "status": "FAILED",
                "details": f"FAILED to click Get OTP button"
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

    def click_submit_button(self, executed_list):
        try:
            xpath_for_mobile_number = f'new UiSelector().text("{get_login_mobile()}")'
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, xpath_for_mobile_number)))
            mobile_number = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, xpath_for_mobile_number)
            mobile_number.click()
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_submit_button)))
            submit_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_submit_button)
            submit_button.click()

            executed_list.append({
                "feature": "Click Submit Button",
                "status": "PASSED",
                "details": f"Submit button clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Submit Button",
                "status": "FAILED",
                "details": f"FAILED to click Submit button"
            })

    def enter_MPIN(self, executed_list):
        try:
            mpin = get_mpin()
            for i, digit in enumerate(mpin, start=0):  # instances 9–14
                self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().resourceId("text-input-outline").instance({i})')))
                otp_box = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().resourceId("text-input-outline").instance({i})')
                otp_box.click()
                self.driver.execute_script("mobile: type", {"text": digit})
                # The 'mobile: type' script types text as if entered by the user through the device keyboard.
                time.sleep(0.1)

            executed_list.append({
                "feature": "Enter MPIN",
                "status": "PASSED",
                "details": f"MPIN entered successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Enter MPIN",
                "status": "FAILED",
                "details": f"FAILED to enter MPIN"
            })


    def confirm_MPIN(self, executed_list):
        try:
            mpin = get_mpin()
            for i, digit in enumerate(mpin, start=4):  # instances 9–14
                self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().className("android.widget.EditText").instance({i})')))
                otp_box = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().className("android.widget.EditText").instance({i})')
                otp_box.click()
                self.driver.execute_script("mobile: type", {"text": digit})
                # The 'mobile: type' script types text as if entered by the user through the device keyboard.
                time.sleep(0.3)

            executed_list.append({
                "feature": "Confirm MPIN",
                "status": "PASSED",
                "details": f"MPIN confirmed successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Confirm MPIN",
                "status": "FAILED",
                "details": f"FAILED to confirm MPIN"
            })

    def select_a_patient(self, patient_name, executed_list):
        try:
            patient_name = patient_name.strip()
            print(f"This is the actual print name: {patient_name}")

            patient = self.wait.until(expected_conditions.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, patient_name)))
            patient.click()

            executed_list.append({
                "feature": "Patient Selection",
                "status": "PASSED",
                "details": f"{patient_name} selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Patient Selection",
                "status": "FAILED",
                "details": f"Failed to select {patient_name}"
            })







