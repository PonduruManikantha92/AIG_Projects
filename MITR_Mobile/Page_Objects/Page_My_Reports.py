import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common import NoSuchElementException, TimeoutException
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_My_Reports:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 30)
        self.xpath_for_reports = 'My Reports'

        self.xpath_for_back_button = 'new UiSelector().text("Smart Report")'
        self.xpath_for_prescription_tab = 'new UiSelector().text("Prescription")'
        self.xpath_for_view_prescription = 'new UiSelector().text("View Prescription").instance(0)'
        self.xpath_for_cancel_button = 'new UiSelector().text("")'
        self.xpath_for_non_aig_reports = '	new UiSelector().text("Non-AIG Reports")'.strip()
        self.xpath_for_view_button = 'new UiSelector().text("View").instance(0)'
        self.xpath_for_close_button = 'new UiSelector().text("Close")'
        self.xpath_for_view_button_non_aig_reports = 'new UiSelector().text("View").instance(0)'
        self.xpath_for_close_button_non_aig_reports = 'new UiSelector().description("Close")'
        self.xpath_for_back_button_in_request_call_back_page = 'new UiSelector().text("")'.strip()


    def select_reports_from_footer(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_reports)))
            reports_at_footer = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_reports)
            # start_time = time.perf_counter()
            reports_at_footer.click()

            executed_list.append({
                "feature": "Reports selection at the footer",
                "status": "PASSED",
                "details": f"Reports got selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Appointments selection at the footer",
                "status": "FAILED",
                "details": f"FAILED to select Reports"
            })
        except TimeoutException:
            print("Reports footer element not visible within timeout")

        except NoSuchElementException:
            print("Reports footer element not found")

    def reports_selection_my_reports(self, investigation_name, executed_list):
        try:
            investigation_name = investigation_name
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, investigation_name)))
            report_one = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, investigation_name)
            reports_start_time = time.perf_counter()
            report_one.click()
            # reports_end_time = time.perf_counter()
            # reports_load_time = reports_end_time - reports_start_time
            # print(f'Report One Loading Time: {reports_load_time}')
            time.sleep(1)

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button)))
            back_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button)

            back_button.click()

            executed_list.append({
                "feature": "Reports Selection My Reports",
                "status": "PASSED",
                "details": f"My Reports got selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Reports Selection My Reports",
                "status": "FAILED",
                "details": f"FAILED to select My Reports"
            })
        except TimeoutException:
            print(" ")

        except NoSuchElementException:
            print("Reports not found")



    def prescription(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located
                ((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_prescription_tab)))
            presc_tab = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_prescription_tab)
            presc_tab.click()

            self.wait.until(expected_conditions.visibility_of_element_located
                ((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_prescription)))
            view_presc_tab = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_prescription)
            view_presc_tab.click()
            time.sleep(5)

            self.wait.until \
                (expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_cancel_button)))
            cancel_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_cancel_button)
            cancel_button.click()

            executed_list.append({
                "feature": "Prescription",
                "status": "PASSED",
                "details": f"Prescription viewed successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Prescription",
                "status": "FAILED",
                "details": f"FAILED to view Prescription"
            })
        except TimeoutException:
            print("Prescription not visible within timeout")

        except NoSuchElementException:
            print("Prescription not found")

    def select_non_aig_reports(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located
                ((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_non_aig_reports)))
            non_aig_reports_tab = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_non_aig_reports)
            non_aig_reports_tab.click()
            time.sleep(5)

            self.wait.until(expected_conditions.visibility_of_element_located
                ((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_button_non_aig_reports)))
            view_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_button_non_aig_reports)
            view_button.click()
            time.sleep(5)

            self.wait.until(expected_conditions.visibility_of_element_located
                ((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_close_button_non_aig_reports)))
            close_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_close_button_non_aig_reports)
            close_button.click()

            executed_list.append({
                "feature": "Select Non AIG Reports",
                "status": "PASSED",
                "details": f"Non-AIG Reports selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Select Non AIG Reports",
                "status": "FAILED",
                "details": f"FAILED to select Non-AIG Reports"
            })
        except TimeoutException:
            print("Non Aig reports not visible within timeout")

        except NoSuchElementException:
            print("Non Aig reports not found")