
import pytest
import time

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common import TimeoutException
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from Page_Objects.Page_Appointments import Mitr_Appointments
from Page_Objects.Page_Home import Mitr_Home_Page
from Page_Objects.Page_Login import Mitr_Login_Page
from Page_Objects.Page_My_Bills import Mitr_My_Bills
from Page_Objects.Page_My_Reports import Mitr_My_Reports
from Page_Objects.Page_Profile import Mitr_My_Profile
from Page_Objects.Page_Registration import Mitr_Registration
from Page_Objects.Page_Book_Appointments import Mitr_Book_Appointment
from Page_Objects.Page_patient_dropdown_options import Mitr_Patient_Dropdown
from Utilities.customLogger import LogGen



class Test_the_Mitr_Login_Page:
    logger = LogGen.loggen()

    def test_mitr_guest_login(self, driver_management, executed_list):
        driver = driver_management
        guest_login_object = Mitr_Login_Page(driver)
        guest_appointment_object = Mitr_Home_Page(driver)
        guest_login_object.click_guest_login_button(executed_list)
        guest_appointment_object.click_book_appointment(executed_list)
        guest_appointment_object.click_track_a_patient(executed_list)
        time.sleep(5)
        driver.quit()


    # def test_mitr_login_page(self):
    #     options = self.generate_capabilites()
    #     driver = webdriver.Remote("http://localhost:4723", options=options)
    #     default_login_object = Mitr_Login_Page(driver)
    #     default_login_object.user_login_button()
    #     default_login_object.enter_mobile_number(self.mobile_number)
    #     default_login_object.click_get_otp_button()
    #     default_login_object.enter_otp_in_field()
    #     default_login_object.click_submit_button()
    #     default_login_object.enter_MPIN()
    #     default_login_object.confirm_MPIN()
    #     time.sleep(5)
    #     driver.quit()

    @pytest.mark.smoke
    def test_mpin_login(self, test_data, driver_management, executed_list):
        driver = driver_management
        default_login_object = Mitr_Login_Page(driver)
        object_appointments = Mitr_Appointments(driver)
        object_my_reports = Mitr_My_Reports(driver)
        object_my_bills = Mitr_My_Bills(driver)
        object_my_profile = Mitr_My_Profile(driver)
        object_for_home_icon = Mitr_Home_Page(driver)
        object_for_book_appointment = Mitr_Book_Appointment(driver)
        mobile_number = test_data['Mobile_Number'].dropna().iloc[0]
        investigation_name = test_data['Investigation_Name'].dropna().iloc[0]

        default_login_object.enter_MPIN(executed_list)
        # Get all patients
        patient_name = test_data["Patient_Name"].dropna().iloc[0]

        # for patient_name in patient_list:
        #     self.logger.info(f"===== Starting validation for patient: {patient_name} =====")

        self.logger.info(f"Selecting patient: {patient_name}")
        default_login_object.select_a_patient(patient_name, executed_list)

        self.logger.info("Navigating to Appointments from footer")
        object_appointments.select_appointments_from_footer(executed_list)

        self.logger.info("Navigating to Reports from footer")
        object_my_reports.select_reports_from_footer(executed_list)

        self.logger.info("Selecting My Reports")
        object_my_reports.reports_selection_my_reports(investigation_name, executed_list)

        self.logger.info("Opening Prescription Report")
        object_my_reports.prescription(executed_list)

        self.logger.info("Selecting Non-AIG Reports")
        object_my_reports.select_non_aig_reports(executed_list)

        self.logger.info("Navigating to Bills from footer")
        object_my_bills.select_bills_from_footer(executed_list)

        self.logger.info("Navigating to Profile from footer")
        object_my_profile.select_profile_from_footer(executed_list)

        self.logger.info("Clicking Home button")
        object_for_home_icon.click_home_button(executed_list)

        self.logger.info("Opening Track a Patient")
        object_for_home_icon.click_track_a_patient(executed_list)

        self.logger.info("Returning to Home screen")
        object_for_home_icon.click_home_button(executed_list)

        self.logger.info("Opening Pre Health Check")
        object_for_home_icon.click_pre_health_check(executed_list)

        self.logger.info("Returning to Home screen")
        object_for_home_icon.click_home_button(executed_list)

        # object_for_book_appointment.click_book_appointment(executed_list)

        self.logger.info(f"===== Validation completed successfully for patient: {patient_name} =====")
        # object_for_home_icon.click_home_services()

        time.sleep(0.5)

    # def test_registration_page(self, driver_management, executed_list):
    #     driver = driver_management
    #     object_my_registrations = Mitr_Registration(driver)
    #     object_my_registrations.click_the_register_link(executed_list)
    #     object_my_registrations.enter_otp_in_field(executed_list)
    #     time.sleep(5)
    #
    # def test_book_appointments_staff_attached_with_company(self, driver_management, executed_list):
    #     driver = driver_management
    #     default_login_object = Mitr_Login_Page(driver)
    #     object_appointments = Mitr_Appointments(driver)
    #     object_for_book_appointment = Mitr_Book_Appointment(driver)
    #     object_for_dropdown = Mitr_Patient_Dropdown(driver)
    #
    #     default_login_object.enter_MPIN(executed_list)
    #     default_login_object.select_a_patient(executed_list)
    #     object_for_book_appointment.click_book_appointment(executed_list)
    #     object_for_dropdown.click_the_drop_down(executed_list)
    #     object_for_dropdown.click_switch_option(executed_list)
    #     object_for_dropdown.select_patient(executed_list)
    #
    # def test_click_the_dropdown(self, test_data, driver_management, executed_list):
    #     driver = driver_management
    #     default_login_object = Mitr_Login_Page(driver)
    #     object_appointments = Mitr_Appointments(driver)
    #     object_for_book_appointment = Mitr_Book_Appointment(driver)
    #     object_for_dropdown = Mitr_Patient_Dropdown(driver)
    #     default_login_object.enter_MPIN(executed_list)
    #
    #     # Get all patients
    #     patient_list = test_data["Staff_with_company"].dropna().tolist()
    #     for patient_name in patient_list:
    #         print(f"Selecting patient: {patient_name}")
    #         default_login_object.select_a_patient(patient_name, executed_list)
    #         object_for_dropdown.click_the_drop_down(executed_list)
    #         object_for_dropdown.click_switch_option(executed_list)
    #         object_for_dropdown.select_patient(patient_name, executed_list)
    #
    #     time.sleep(3)

