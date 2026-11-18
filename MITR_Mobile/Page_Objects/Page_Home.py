import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait


class Mitr_Home_Page:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 30)
        self.xpath_for_book_appointments_locator = 'new UiSelector().className("android.widget.ImageView").instance(5)'
        self.xpath_for_search_field_in_appointments = 'new UiSelector().className("android.view.ViewGroup").instance(17)'
        self.xpath_for_search_field_after_clicking_search_appointments = 'new UiSelector().text("Search by Doctor or Speciality")'
        self.xpath_for_doc_name = 'new UiSelector().description("Dr. Bhanu Prakash Reddy A, Internal Medicine")'
        self.xpath_for_tomorrow = '//android.widget.TextView[@text="Tomorrow"]'
        self.xpath_for_slot_time = 'new UiSelector().text("03:25 PM")'
        self.xpath_for_Pay_online_button = '//android.view.ViewGroup[@content-desc="Pay Online"]'
        self.xpath_for_proceed_button_in_booking_pop_up = '//android.widget.TextView[@text="Proceed"]'

        self.xpath_for_preventive_health_checkup = "Preventive Health\nCheckup".strip()
        self.xpath_for_track_a_patient = 'new UiSelector().className("android.widget.ImageView").instance(9)'
        self.xpath_for_home_button = '//android.view.View[@content-desc="Home"]'
        self.xpath_for_Home_services_icon = 'new UiSelector().className("android.widget.ImageView").instance(11)'
        self.xpath_for_nurse_home_services_request = '//android.view.ViewGroup[@content-desc="Nurse"]/android.widget.ImageView[1]'
        self.xpath_for_cancel_in_home_services = '//android.view.ViewGroup[@content-desc="Cancel"]'
        self.xpath_for_personal_care_assist_in_home_services = '//android.view.ViewGroup[@content-desc="Personal Care Assistant"]/android.widget.ImageView[1]'
        self.xpath_for_lab_sample_in_home_services = '//android.view.ViewGroup[@content-desc="Lab Samples"]/android.widget.ImageView[1]'
        self.xpath_for_physio_in_home_services = '//android.view.ViewGroup[@content-desc="Physiotherapy"]/android.widget.ImageView[1]'
        self.xpath_for_medical_gastro_icon = 'new UiSelector().className("android.widget.ImageView").instance(5)'
        self.xpath_for_doctor_icon = '(//android.widget.TextView[@text=""])[3]'
        self.xpath_for_request_call_back = 'new UiSelector().description("Request Call Back")'
        self.xpath_for_login_in_new_user_pop_up = 'new UiSelector().text("Login")'
        self.xpath_for_cancel_in_new_user_pop_up = 'new UiSelector().text("Cancel")'
        self.xpath_for_back_button_in_request_call_back_page = 'new UiSelector().text("")'.strip()
        self.xpath_for_essential_well_pack_pre_health_checkup = '//android.view.ViewGroup[@content-desc="AIG ESSENTIAL WELLNESS PACKAGE, ₹ 8000/-"]/android.widget.ImageView'
        self.xpath_for_Female_option_pre_health_checkup = '//android.widget.TextView[@text="Female"]'
        self.xpath_for_request_package_button = 'new UiSelector().description("Request Package - Rs. 8000/-")'
        self.xpath_for_cancel_button = '//android.view.ViewGroup[@content-desc="Cancel"]'



    def click_home_button(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_home_button)))
            home_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_home_button)
            home_button.click()

            executed_list.append({
                "feature": "Click Home Button",
                "status": "PASSED",
                "details": f"Home button got clicked successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Home Button",
                "status": "FAILED",
                "details": f"FAILED to click Home button"
            })

    def click_book_appointment(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_book_appointments_locator)))
            start_time = time.perf_counter()
            self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_book_appointments_locator).click()
            # end_time = time.perf_counter()
            # load_time = end_time - start_time
            # print(f"click_book_appointment_response_time:{load_time}")
            # Get some performance data
            # cpu_data = self.driver.get_performance_data("com.aig.aigmitr", "cpuinfo", 5)
            # memory_data = self.driver.get_performance_data("com.aig.aigmitr", "memoryinfo", 5)
            # print("CPU data:", cpu_data)
            # print("Memory data:", memory_data)

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_medical_gastro_icon)))
            med_gaestro_icon = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_medical_gastro_icon)
            med_gaestro_icon.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_doctor_icon)))
            doc_icon = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_doctor_icon)
            doc_icon.click()

            self.wait.until(expected_conditions.visibility_of_element_located(
                (AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_request_call_back)))
            req_call = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_request_call_back)
            req_call.click()

            self.wait.until(expected_conditions.visibility_of_element_located(
                (AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_cancel_in_new_user_pop_up)))
            cancel_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_cancel_in_new_user_pop_up)
            cancel_button.click()

            # Clicking the back button 3 times, using for loop to avoid code duplication
            for _ in range(3):
                self.wait.until(expected_conditions.visibility_of_element_located(
                    (AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)))
                back_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)
                back_button.click()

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

    def click_track_a_patient(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_track_a_patient)))
            track_a_patient_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_track_a_patient)
            track_a_patient_button.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)))
            back_button_endo_tracker = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)
            back_button_endo_tracker.click()

            executed_list.append({
                "feature": "Click Track A Patient",
                "status": "PASSED",
                "details": f"Track A Patient opened successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Track A Patient",
                "status": "FAILED",
                "details": f"FAILED to open Track A Patient"
            })

    def click_pre_health_check(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ACCESSIBILITY_ID, self.xpath_for_preventive_health_checkup)))
            pre_health_checkup = self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, self.xpath_for_preventive_health_checkup)
            pre_health_checkup.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_essential_well_pack_pre_health_checkup)))
            check_up_option = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_essential_well_pack_pre_health_checkup)
            check_up_option.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_Female_option_pre_health_checkup)))
            fem_option = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_Female_option_pre_health_checkup)
            fem_option.click()

            # self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_request_package_button)))
            # request_pack_button = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_request_package_button)
            # request_pack_button.click()

           # Click the back button twice
            for i in range(2):
                self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)))
                back_button_pre_health_check = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)
                back_button_pre_health_check.click()

            executed_list.append({
                "feature": "Click Pre Health Check",
                "status": "PASSED",
                "details": f"Pre Health Check opened successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Pre Health Check",
                "status": "FAILED",
                "details": f"FAILED to open Pre Health Check"
            })

    def click_home_services(self, executed_list):
        try:
            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Home_services_icon)))
            home_ser_icon = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_Home_services_icon)
            home_ser_icon.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_nurse_home_services_request)))
            nurse_ser_icon = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_nurse_home_services_request)
            nurse_ser_icon.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)))
            cancel_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)
            cancel_button.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_personal_care_assist_in_home_services)))
            personal_icon = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_personal_care_assist_in_home_services)
            personal_icon.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)))
            cancel_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)
            cancel_button.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_lab_sample_in_home_services)))
            lab_sample = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_lab_sample_in_home_services)
            lab_sample.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)))
            cancel_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)
            cancel_button.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_physio_in_home_services)))
            physio_option = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_physio_in_home_services)
            physio_option.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)))
            cancel_button = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_cancel_in_home_services)
            cancel_button.click()

            self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_back_button_in_request_call_back_page)))
            back_button_home_services = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR,
                                                                    self.xpath_for_back_button_in_request_call_back_page)
            back_button_home_services.click()

            executed_list.append({
                "feature": "Click Home Services",
                "status": "PASSED",
                "details": f"Home Services flow completed successfully"
            })

        except Exception as e:
            executed_list.append({
                "feature": "Click Home Services",
                "status": "FAILED",
                "details": f"FAILED to complete Home Services flow"
            })

    # def book_only_Appointment(self):
    #
    #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_book_appointments_locator)))
    #     book_appointments = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_book_appointments_locator)
    #     book_appointments.click()
    #
    #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_field_in_appointments)))
    #     search_field = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_field_in_appointments)
    #     search_field.click()
    #
    #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_field_after_clicking_search_appointments)))
    #     search_field = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_search_field_after_clicking_search_appointments)
    #     search_field.send_keys("Bhanu Prakash")
    #
    #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_doc_name)))
    #     doctor_name = self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, self.xpath_for_doc_name)
    #     doctor_name.click()
    #
    #     self.wait.until(expected_conditions.visibility_of_element_located((AppiumBy.XPATH, self.xpath_for_tomorrow)))
    #     tomorrow_option = self.driver.find_element(AppiumBy.XPATH, self.xpath_for_tomorrow)
    #     tomorrow_option.click()




