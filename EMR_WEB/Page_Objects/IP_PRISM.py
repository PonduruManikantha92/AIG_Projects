from playwright.sync_api import Page, expect
import re

from api.employee_profile_api import EmployeeProfileAPI
from api.generate_otp_api import GenerateOTPAPI


class IPPrismPage:

    def __init__(self, page: Page):
        self.page = page
        self.xpath_for_clicking_view_button_under_IP_PRISM = "//div[contains(@class,'MuiCard-root')][.//h6[normalize-space()='PRISM IP']]//button[normalize-space()='View']"
        self.xpath_for_search_one_option = "//input[contains(@placeholder,'Search patients...')]"
        self.xpath_for_the_search_placeholder = "//input[@placeholder='Search by UHID, IP No, Bed No, or Name…']"

    def click_open_the_ip_prism(self, executed_list):
        try:
            button = self.page.locator(self.xpath_for_clicking_view_button_under_IP_PRISM)
            button.click()

            executed_list.append({
                "feature": "Open IP PRISM",
                "status": "PASSED",
                "details": f"IP PRISM View button clicked successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Open IP PRISM",
                "status": "FAILED",
                "details": f"Failed to open IP PRISM: {E}"
            })


    def click_the_search_options(self, executed_list):
        try:
            search_one = self.page.locator(self.xpath_for_search_one_option)
            search_one.click()

            executed_list.append({
                "feature": "Open Patient Search",
                "status": "PASSED",
                "details": f"Patient search opened successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Open Patient Search",
                "status": "FAILED",
                "details": f"Failed to open patient search: {E}"
            })

    def enter_the_ip_number_and_select_profile(self, executed_list, ip_id, patient_name):
        try:
            search_two = self.page.locator(self.xpath_for_the_search_placeholder)
            search_two.fill(ip_id)

            xpath_for_patient_name = (
                f"//li[contains(@class,'_resultItem')]"
                f"//div[contains(@class,'_patientName')]"
                f"[normalize-space(.)=normalize-space('{patient_name}')]")

            profile = self.page.locator(xpath_for_patient_name)
            profile.click()

            executed_list.append({
                "feature": f"Search IP No: {ip_id} and Select Profile",
                "status": "PASSED",
                "details": f"Patient profile '{patient_name}' selected successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": f"Search IP No: {ip_id} and Select Profile",
                "status": "FAILED",
                "details": f"Failed to search and select patient profile: {E}"
            })

    def select_the_desired_episode(self, executed_list, doctor_name, ip_id):
        try:
            xpath_for_the_episode = (
                f"//div[contains(@class,'_encounterBody')]"
                f"[.//span[contains(@class,'_encounterDoctor') and normalize-space()=normalize-space('{doctor_name}')]]"
                f"[.//span[contains(@class,'_encounterIdChip') and contains(normalize-space(),'{ip_id}')]]")

            episode = self.page.locator(xpath_for_the_episode)
            episode.click()

            executed_list.append({
                "feature": "Select Episode",
                "status": "PASSED",
                "details": f"Episode for IP {ip_id} under {doctor_name} selected successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Select Episode",
                "status": "FAILED",
                "details": f"Failed to select episode: {E}"
            })

