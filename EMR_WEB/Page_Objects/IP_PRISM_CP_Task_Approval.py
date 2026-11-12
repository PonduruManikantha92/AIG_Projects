from playwright.sync_api import Page, expect
import re

from api.employee_profile_api import EmployeeProfileAPI
from api.generate_otp_api import GenerateOTPAPI


class CPLoginPage:
    def __init__(self, page: Page):
        xpath_for_task_button = '//a[@href="/ip-prism/tasks"]'
        xpath_for_pending = '//button[text()="Pending"]'
        xpath_for_patient_name = "//div[contains(@class,'_cardInner')]//span[contains(@class,'_patientName') and normalize-space()='Mr. FERRET']"

        xpath_for_select_all_button = "(//input[@type='checkbox'])[1]"
        xpath_for_approve_all_button = "//button[contains(text(),'Approve All')]"


    # def click_task_button(self, page):
    #     self.page.locator(self.)
