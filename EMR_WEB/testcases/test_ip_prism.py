import time
import pytest
from Utilities.login_utils import do_login
from Page_Objects.IP_PRISM import IPPrismPage
from Page_Objects.IP_PRISM_Doc_Assess_form import IPPrismDocAssessPage
from Page_Objects.IP_PRISM_Forms import IPPrismFormsPage
from Page_Objects.IP_PRISM_Medications import IPPrismMedications
from Page_Objects.one_aig_page_login import OneAigLoginPage
from playwright.sync_api import Page, expect


class TestIPPrismPage:

    @pytest.fixture(scope="function")
    def test_ip_prism_page(self, page: Page, executed_list, read_excel, login_page):
        # Calling the page objects
        ip_prism_object = IPPrismPage(page)
        # Calling the excel values
        ip_id = str(int(read_excel['IP_ID'].dropna().iloc[0]))
        patient_name = read_excel['Patient_name'].dropna().iloc[0]
        doctor_name = read_excel['Login_Users'].dropna().iloc[1]
        form_name = read_excel['Form_name'].dropna().iloc[0]
        # POM method execution
        ip_prism_object.click_open_the_ip_prism(executed_list)
        ip_prism_object.click_the_search_options(executed_list)
        ip_prism_object.enter_the_ip_number_and_select_profile(executed_list, ip_id, patient_name)
        ip_prism_object.select_the_desired_episode(executed_list, doctor_name, ip_id)

        return ip_prism_object

    @pytest.mark.smoke
    def test_order_medications(self, page: Page, test_ip_prism_page, read_excel, executed_list, browser):
        cp_mobile_number = str(read_excel['Phone_number'].dropna().iloc[2])
        medication_name_one = read_excel['Medication_name'].dropna().iloc[0]
        medication_name_two = read_excel['Medication_name'].dropna().iloc[1]
        desired_frequency = read_excel['Frequency'].dropna().iloc[0]
        ip_id = str(int(read_excel['IP_ID'].dropna().iloc[0]))

        ip_prism_medication_object = IPPrismMedications(page, desired_frequency)
        ip_prism_medication_object.order_active_medication(executed_list, medication_name_one, medication_name_two, ip_id)

        # Step 2: Open a separate browser context for CP
        cp_context = browser.new_context()
        cp_page = cp_context.new_page()

        # Step 3: Login as CP
        do_login(cp_page, executed_list, cp_mobile_number)

    


