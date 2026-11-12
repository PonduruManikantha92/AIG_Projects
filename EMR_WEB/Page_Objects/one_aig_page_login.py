from playwright.sync_api import Page, expect
import re

from api.employee_profile_api import EmployeeProfileAPI
from api.generate_otp_api import GenerateOTPAPI


class OneAigLoginPage:

    def __init__(self, page: Page):
        self.page = page
        self.xpath_for_phone_number = '//input[@placeholder="Enter 10 digit mobile number"]'

    def open_login_page(self, executed_list):
        try:
            self.page.goto("https://preprod-oneaig.aighospitals.com/login")
            expect(self.page).to_have_url(re.compile('oneaig'))

            executed_list.append({
                "feature": "Login Page Opened",
                "status": "PASSED",
                "details": f"Login Page opened successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Login Page Opened",
                "status": "FAILED",
                "details": f"Failed to open login page: {E}"
            })

    def enter_phone_number(self, executed_list, mobile_number):
        try:
            phone_number = self.page.locator(self.xpath_for_phone_number)
            phone_number.fill(mobile_number)
            expect(phone_number).to_have_value(mobile_number)

            executed_list.append({
                "feature": f"Enter Phone Number: {mobile_number}",
                "status": "PASSED",
                "details": f"Phone number entered successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Enter Phone Number",
                "status": "FAILED",
                "details": f"Failed to enter phone number: {E}"
            })

    def click_request_otp_button(self, executed_list):
        try:
            with self.page.expect_response(
                    lambda response:
                    GenerateOTPAPI.ENDPOINT in response.url
                    and response.request.method == GenerateOTPAPI.METHOD
            ) as response_info:

                request_otp = self.page.get_by_role("button", name='Request OTP')
                request_otp.click()

            response = response_info.value

            executed_list.append({
                "feature": "Click Request OTP Button",
                "status": "PASSED",
                "details": f"Request OTP button clicked successfully"
            })
            return response
        except Exception as E:

            executed_list.append({
                "feature": "Click Request OTP Button",
                "status": "FAILED",
                "details": f"Failed to click Request OTP button: {E}"
            })
            return None

    def enter_otp(self, executed_list):
        try:
            otp_boxes = self.page.locator('input[inputmode="numeric"]')

            for i in range(6):
                otp_boxes.nth(i).fill("1")

            executed_list.append({
                "feature": "Enter OTP",
                "status": "PASSED",
                "details": f"OTP entered successfully"
            })
        except Exception as E:

            executed_list.append({
                "feature": "Enter OTP",
                "status": "FAILED",
                "details": f"Failed to enter OTP: {E}"
            })

    def click_submit_button(self, executed_list):
        try:
            with self.page.expect_response(
                    lambda response: EmployeeProfileAPI.ENDPOINT in response.url
                    and response.request.method == EmployeeProfileAPI.METHOD
            ) as response_info:
                self.page.get_by_role(
                    "button",
                    name="Submit"
                ).click()

            response = response_info.value
            print(response.url)
            print("URL:", response.url)
            print("METHOD:", response.request.method)

            executed_list.append({
                "feature": "Click Submit Button",
                "status": "PASSED",
                "details": f"Submit button clicked successfully"
            })
            return response
        except Exception as E:

            executed_list.append({
                "feature": "Click Submit Button",
                "status": "FAILED",
                "details": f"Failed to click Submit button: {E}"
            })
            return None

