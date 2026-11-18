import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import wait, expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_Book_Appointment:
   def __init__(self, driver):
       self.driver = driver
       self.wait = WebDriverWait(self.driver, 30)
       self.xpath_for_Book_Appointment_option = 'new UiSelector().className("android.widget.ImageView").instance(5)'
       self.xpath_for_search_option_one = '//android.view.ViewGroup[@content-desc="Doctor, Speciality"]/android.view.ViewGroup[1]'
       self.xpath_for_search_option_two = 'new UiSelector().text("Search by Doctor or Speciality")'
       self.xpath_for_doctors_name_text = 'new UiSelector().text("Dr. Bhanu Prakash Reddy A")'
       self.xpath_for_tomorrow_option = '//android.widget.TextView[@text="Tomorrow"]'
       self.xpath_for_slot_option = '//android.widget.TextView[@text="11:30 AM"]'
       self.xpath_for_pay_online = 'new UiSelector().description("Pay Online")'
       self.xpath_for_proceed_option_in_proceed_with_booking = 'new UiSelector().text("Proceed")'
       self.xpath_for_pay_as_per_MOU = 'new UiSelector().description("Pay as per agreed MOU")'
       self.xpath_for_pay_as_per_FY_tariff = 'new UiSelector().description("Pay as per current FY tariff")'
       self.xpath_for_I_will_visit_front_desk_option = 'new UiSelector().description("Pay as per current FY tariff")'
       self.xpath_for_patients_name_in_booking_details_card = 'new UiSelector().text("Mr. MANIKANTHA PONDURU")'
       self.xpath_for_doctor_name_in_booking_details_card = 'new UiSelector().text("Dr. BHANU PRAKASH")'
       self.xpath_for_amount_in_booking_details_card = 'new UiSelector().text("₹ 0")'
       self.xpath_for_date_of_appointment_in_booking_details_card = 'new UiSelector().className("android.view.ViewGroup").instance(11)'
       self.xpath_for_time_of_appointment_in_booking_details_card = 'new UiSelector().className("android.view.ViewGroup").instance(12)'
       self.xpath_for_Back_to_appointments = 'new UiSelector().description("Back to Appointments")'
       self.xpath_for_proceed_option_in_patient_details_box = 'new UiSelector().description("Proceed")'



   def click_book_appointment(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Book_Appointment_option)))
            book_appointment = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Book_Appointment_option)
            book_appointment.click()
           #click_search_option_one(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_search_option_one)))
            search_one = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_search_option_one)
            search_one.click()

           # click_search_option_two(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_option_two)))
            search_two = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_option_two)
            search_two.send_keys("Bhanu Prakash")

           #  click_doctors_name(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_doctors_name_text)))
            doctor_name = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_doctors_name_text)
            doctor_name.click()

           # click_tomorrow_name(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_tomorrow_option)))
            tomorrow_text = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_tomorrow_option)
            tomorrow_text.click()

           # click_slot_option(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_slot_option)))
            slot_option = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_slot_option)
            slot_option.click()

           # click_pay_online(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_pay_online)))
            pay_online = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_pay_online)
            pay_online.click()

          # click_proceed_option(self):
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_proceed_option_in_proceed_with_booking)))
            proceed_option = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_proceed_option_in_proceed_with_booking)
            proceed_option.click()

            # try:
            #  # click_as_per_MOU_option
            #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_pay_as_per_MOU)))
            #     mou_option = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_pay_as_per_MOU)
            #     mou_option.click()
            #   #
            #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_patients_name_in_booking_details_card)))
            #     pat_name = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_patients_name_in_booking_details_card)
            #     print(pat_name.text)
            #
            #     # self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_doctor_name_in_booking_details_card)))
            #     # doc_name = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,self.xpath_for_doctor_name_in_booking_details_card)
            #     # print(doc_name.text)
            #
            #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_amount_in_booking_details_card)))
            #     amount = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,self.xpath_for_amount_in_booking_details_card)
            #     print(amount.text)
            #
            #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_date_of_appointment_in_booking_details_card)))
            #     date_of_appointment = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_date_of_appointment_in_booking_details_card)
            #     print(date_of_appointment.text)
            #
            #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_time_of_appointment_in_booking_details_card)))
            #     time_of_app = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_time_of_appointment_in_booking_details_card)
            #     print(time_of_app.text)

            # self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Back_to_appointments)))
            # back_option = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Back_to_appointments)
            # back_option.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_proceed_option_in_patient_details_box)))
            proceed_option = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_proceed_option_in_patient_details_box)
            proceed_option.click()

            time.sleep(1)
            print("\n--- Payment screen diagnostics ---")
            print("Package:", self.driver.current_package)
            print("Activity:", self.driver.current_activity)
            print("Contexts:", self.driver.contexts)
            print("Current context:", self.driver.current_context)

            print("\n--- Current screen source ---")
            print(self.driver.page_source[:12000])

            executed_list.append({
                "feature": "Click Book Appointment",
                "status": "PASSED",
                "details": f"Book Appointment flow completed successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Book Appointment",
                "status": "FAILED",
                "details": f"FAILED to complete Book Appointment flow"
            })

















