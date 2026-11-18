import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common import TimeoutException, NoSuchElementException
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_Appointments:
   def __init__(self, driver):
       self.driver = driver
       self.wait = WebDriverWait(self.driver, 30)
       self.xpath_for_appointments = 'Appointments'


   def select_appointments_from_footer(self, executed_list):
       try:
           self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_appointments)))
           appointments_at_footer = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_appointments)
           start_time = time.perf_counter()
           appointments_at_footer.click()

           executed_list.append({
               "feature": "Appointments selection at the footer",
               "status": "PASSED",
               "details": f"Appointments got selected successfully"
           })

       except Exception as e:
           executed_list.append({
               "feature": "Appointments selection at the footer",
               "status": "FAILED",
               "details": f"FAILED to select Appointments"
           })
       except TimeoutException:
           print("Appointments footer element not visible within timeout")

       except NoSuchElementException:
           print("Appointments footer element not found")



