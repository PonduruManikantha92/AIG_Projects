import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_Patient_Dropdown:
    def  __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 30)

        self.xpath_for_switch_option = 'new UiSelector().text("Switch")'

    def click_the_drop_down(self, executed_list):
        try:
            patient_name = 'Mr. Manikantha Ponduru'
            xpath_for_dropdown = f'new UiSelector().descriptionContains("{patient_name}")'
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, xpath_for_dropdown)))
            dropdown = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, xpath_for_dropdown)
            dropdown.click()

            executed_list.append({
                "feature": "Click The Drop Down",
                "status": "PASSED",
                "details": f"Patient dropdown clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click The Drop Down",
                "status": "FAILED",
                "details": f"FAILED to click patient dropdown"
            })

    def click_switch_option(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_switch_option)))
            option = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_switch_option)
            option.click()

            executed_list.append({
                "feature": "Click Switch Option",
                "status": "PASSED",
                "details": f"Switch option clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Switch Option",
                "status": "FAILED",
                "details": f"FAILED to click Switch option"
            })

    def select_patient(self, patient_name, executed_list):
        try:
            for _ in range(5):
                elements = self.driver.find_elements(
                    AppiumBy.ANDROID_UIAUTOMATOR,
                    f'new UiSelector().descriptionContains("{patient_name}")'
                )

                if elements:
                    elements[0].click()
                    executed_list.append({
                        "feature": "Select Patient",
                        "status": "PASSED",
                        "details": f"{patient_name} selected successfully"
                    })
                    return

                size = self.driver.get_window_size()
                self.driver.execute_script("mobile: scrollGesture", {
                    "left": size['width'] * 0.1,
                    "top": size['height'] * 0.2,
                    "width": size['width'] * 0.8,
                    "height": size['height'] * 0.6,
                    "direction": "down",
                    "percent": 0.8
                })

            raise Exception(f"❌ Patient '{patient_name}' not found after scrolling")

        except Exception as e:
            executed_list.append({
                "feature": "Select Patient",
                "status": "FAILED",
                "details": f"Failed to select {patient_name}"
            })



