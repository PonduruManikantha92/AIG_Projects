from playwright.sync_api import Page, expect
import re

from api.employee_profile_api import EmployeeProfileAPI
from api.generate_otp_api import GenerateOTPAPI


class IPPrismFormsPage:

    def __init__(self, page: Page):
        self.page = page
        self.xpath_for_forms = "//button[normalize-space()='Forms']"
        self.xpath_for_search_field = "//input[@placeholder='Search by form name…']"


    def click_forms_button_and_search_option(self, executed_list, form_name):
        try:
            button = self.page.locator(self.xpath_for_forms)
            button.click()

            search_field = self.page.locator(self.xpath_for_search_field)
            search_field.fill(form_name)

            executed_list.append({
                "feature": f"Open Forms and Search: {form_name}",
                "status": "PASSED",
                "details": f"Forms opened and '{form_name}' searched successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": f"Open Forms and Search: {form_name}",
                "status": "FAILED",
                "details": f"Failed to open Forms and search '{form_name}': {E}"
            })

    def click_assessment_form(self, executed_list, form_name):
        try:
            xpath_for_assessment_form = f"//p[contains(@class,'_formName') and normalize-space()='{form_name}']"
            form = self.page.locator(xpath_for_assessment_form)
            form.click()

            executed_list.append({
                "feature": f"Open Assessment Form: {form_name}",
                "status": "PASSED",
                "details": f"Assessment form '{form_name}' opened successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": f"Open Assessment Form: {form_name}",
                "status": "FAILED",
                "details": f"Failed to open assessment form '{form_name}': {E}"
            })


