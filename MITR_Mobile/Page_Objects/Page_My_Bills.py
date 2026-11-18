import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_My_Bills:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 30)

        self.xpath_for_bills = 'My Bills'
        self.xpath_for_view_button_in_my_bills = 'new UiSelector().text(" View").instance(0)'
        self.xpath_for_x_button_in_my_bills = 'new UiSelector().text("")'

    def select_bills_from_footer(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_bills)))
            bills_at_footer = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_bills)
            start_time = time.perf_counter()
            bills_at_footer.click()
            # end_time = time.perf_counter()
            # load_time = end_time - start_time
            # print(f'My Bills Loading Time: {load_time}')

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_button_in_my_bills)))
            view_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_view_button_in_my_bills)
            view_button.click()
            time.sleep(5)

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_x_button_in_my_bills)))
            x_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_x_button_in_my_bills)
            x_button.click()

            executed_list.append({
                "feature": "Select Bills From Footer",
                "status": "PASSED",
                "details": f"Bills got selected successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Select Bills From Footer",
                "status": "FAILED",
                "details": f"FAILED to select Bills"
            })
        except TimeoutException:
            print("Bills not visible within timeout")

        except NoSuchElementException:
            print("Bills not found")



