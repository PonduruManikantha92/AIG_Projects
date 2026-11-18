import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_My_Profile:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 30)

        self.xpath_for_profile_in_footer = 'Profile'
        self.xpath_for_patient_profile_tab = 'new UiSelector().text("Patient Profile")'
        self.xpath_for_back_button_in_patient_details_page = 'new UiSelector().text("")'

        self.xpath_for_my_requests = 'new UiSelector().text("My Requests")'
        self.xpath_for_back_button_in_my_request_page = 'new UiSelector().text("")'

    def select_profile_from_footer(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_profile_in_footer)))
            profile_footer = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_profile_in_footer)
            profile_footer.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_patient_profile_tab)))
            patient_profile_tab = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_patient_profile_tab)
            patient_profile_tab.click()

            self.wait.until(expected_conditions.visibility_of_element_located(
                (AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_patient_details_page)))
            back_button_patient_details = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_patient_details_page)
            back_button_patient_details.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_my_requests)))
            my_request = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_my_requests)
            my_request.click()

            self.wait.until(expected_conditions.visibility_of_element_located(
                (AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_my_request_page)))
            back_button_patient_details = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                                                                   self.xpath_for_back_button_in_my_request_page)
            back_button_patient_details.click()

            executed_list.append({
                "feature": "Select Profile From Footer",
                "status": "PASSED",
                "details": f"Profile got selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Select Profile From Footer",
                "status": "FAILED",
                "details": f"FAILED to select Profile"
            })


