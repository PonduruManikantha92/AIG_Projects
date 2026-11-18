import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_IP:
   def __init__(self, driver):
       self.driver = driver
       self.wait = WebDriverWait(self.driver, 30)
       self.xpath_for_in_patient_option = 'In\nPatient'



   def click_in_patient_in_home_screen(self, executed_list):
       try:
           self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_in_patient_option)))
           in_patient = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_in_patient_option)
           in_patient.click()

           executed_list.append({
               "feature": "Click In Patient In Home Screen",
               "status": "PASSED",
               "details": f"In Patient option got clicked successfully"
           })

       except Exception as e:
           executed_list.append({
               "feature": "Click In Patient In Home Screen",
               "status": "FAILED",
               "details": f"FAILED to click In Patient option"
           })






