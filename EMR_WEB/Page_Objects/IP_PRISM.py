from playwright.sync_api import Page, expect
import re

from api.employee_profile_api import EmployeeProfileAPI
from api.generate_otp_api import GenerateOTPAPI


class IPPrismPage:

    def __init__(self, page: Page):
        self.page = page
        self.xpath_for_clicking_view_button_under_IP_PRISM = "(//button[normalize-space()='View'])[2]"
        self.xpath_for_search_one_option = "//input[contains(@placeholder,'Search patients...')]"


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

        search_one = self.page.locator(self.xpath_for_search_one_option)
        search_one.click()


