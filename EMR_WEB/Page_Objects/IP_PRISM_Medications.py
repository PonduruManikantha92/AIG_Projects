from datetime import datetime, timedelta

from playwright.sync_api import Page, expect
import re

from pywin.dialogs.login import PasswordDlg

from api.cpoe_orders import ProcessCPOEOrdersAPI
from api.patient_drug_orders import PatientDrugOrdersAPI
from api.notifications_unread_api import NotificationsUnreadAPI


class IPPrismMedications:

    def __init__(self, page: Page, desired_frequency):
        self.page = page
        self.frequency = desired_frequency

        self.xpath_for_expand_button = "(//div[.//p[text()='Medication']]//button[@title='Expand'])[2]"
        self.xpath_for_add_button = "//button[text()='Add']"
        self.xpath_for_add_button_one = "//button[@title='Add medication']"
        self.xpath_for_medication_type_field = "(//div[contains(@class,'189tz_219')]/span[text()='Regular Medication'])[1]"
        self.xpath_for_regular_medication = "(//div[contains(@class,'189tz_219')]/span[text()='Regular Medication'])[2]"
        self.xpath_for_medication_name = "//input[@placeholder='Search medication name…']"
        #
        self.xpath_for_dose = "//input[@placeholder='Dose']"
        self.xpath_for_save_order = "//button[text()='Save Order']"
        self.xpath_for_frequency = "(//input[@role='combobox'])[2]"
        self.xpath_for_desired_frequency = f"//li[text()='{desired_frequency.strip()}']"

    def order_active_medication(self, executed_list, medication_name_one, medication_name_two, ip_id):

        try:
            expand_button = self.page.locator(self.xpath_for_expand_button)
            expand_button.click()

            medication_names = [medication_name_one, medication_name_two]

            for i in range(2):

                try:
                    add_button = self.page.locator(self.xpath_for_add_button)
                    add_button.click()

                except:

                    self.page.locator("button[title='Add medication']").click()

                medication_type = self.page.locator(self.xpath_for_medication_type_field)
                medication_type.click()

                regular_medication = self.page.locator(self.xpath_for_regular_medication)
                regular_medication.click()

                medication_field = self.page.locator(self.xpath_for_medication_name)
                medication_field.click()

                medicine_name = medication_names[i].strip()
                medication_field.fill(medicine_name)
                self.page.locator(f"//div[text()='{medicine_name}']").click()

                try:
                    xpath_for_cims_response = "//button[text()='Override and continue']"
                    over_ride_button = self.page.locator(xpath_for_cims_response)
                    over_ride_button.click()

                except:
                    pass

                try:
                    self.page.get_by_role("button", name="Start with today's remaining doses").click()

                except:
                    pass

                frequency = self.page.locator(self.xpath_for_frequency)
                frequency.click()

                desired_frequency = self.page.locator(self.xpath_for_desired_frequency)
                desired_frequency.click()

                dose_field = self.page.locator(self.xpath_for_dose)
                dose_field.clear()
                dose_field.fill("1")

            save_order = self.page.locator(self.xpath_for_save_order)

            # Anything ordered from here on belongs to this run.
            # 2 minutes of slack in case this PC's clock and the server's clock differ a little.
            clicked_at = datetime.now().astimezone() - timedelta(minutes=2)

            # Click Save Order once and catch the 3 API calls that follow it
            with self.page.expect_response(
                    lambda response: ProcessCPOEOrdersAPI.ENDPOINT in response.url
                    and response.request.method == ProcessCPOEOrdersAPI.METHOD,
                    timeout=20000) as save_info, \
                 self.page.expect_response(
                    lambda response: PatientDrugOrdersAPI.ENDPOINT in response.url
                    and response.request.method == PatientDrugOrdersAPI.METHOD,
                    timeout=20000) as drug_orders_info, \
                 self.page.expect_response(
                    lambda response: NotificationsUnreadAPI.ENDPOINT in response.url
                    and response.request.method == NotificationsUnreadAPI.METHOD,
                    timeout=20000) as notification_info:
                save_order.click()
            print("Save button clicked")

            executed_list.append({
                "feature": "Order Medications",
                "status": "PASSED",
                "details": f"Ordered {medication_name_one.strip()} and {medication_name_two.strip()} successfully"
            })

        except Exception as E:
            executed_list.append({
                "feature": "Order Medications",
                "status": "FAILED",
                "details": f"Medication order failed: {E}"
            })
            return

        medication_names = [medication_name_one.strip(), medication_name_two.strip()]

        # Each check adds its own row to the report / mail
        self.verify_cpoe_order_request(executed_list, save_info.value, medication_names, ip_id)
        self.verify_patient_drug_orders(executed_list, drug_orders_info.value, medication_names, clicked_at)
        self.verify_medication_notification(executed_list, notification_info.value, ip_id)

    def verify_cpoe_order_request(self, executed_list, save_response, medication_names, ip_id):
        # process-cpoe-orders (POST) is the actual save call.
        # Check it returned 200 and that it sent the right patient and medicines.
        try:
            payload = save_response.request.post_data_json
            sent_names = [drug["itemName"] for drug in payload["drugOrders"]]

            problems = []
            if save_response.status != 200:
                problems.append(f"status {save_response.status}")
            if str(payload["ipNo"]) != str(ip_id):
                problems.append(f"sent for IP {payload['ipNo']} (expected {ip_id})")
            for name in medication_names:
                if name not in sent_names:
                    problems.append(f"{name} not in the request")

            executed_list.append({
                "feature": "Verify Save Order API (process-cpoe-orders)",
                "status": "FAILED" if problems else "PASSED",
                "details": "; ".join(problems) if problems else
                           f"Status {save_response.status} - sent {', '.join(sent_names)} for IP {payload['ipNo']}"
            })

        except Exception as E:
            executed_list.append({
                "feature": "Verify Save Order API (process-cpoe-orders)",
                "status": "FAILED",
                "details": f"Could not read the save order call: {E}"
            })

    def verify_patient_drug_orders(self, executed_list, drug_orders_response, medication_names, clicked_at):
        # getAll-patient-drug-orders returns ALL active orders for the patient,
        # including ones from earlier runs. So only look at orders made after the click.
        try:
            drug_orders = drug_orders_response.json()
            expected_frequency = self.frequency.strip().split()[0]   # "OD (Once Daily)" -> "OD"

            for name in medication_names:
                new_orders = [order for order in drug_orders
                              if order["itemName"] == name
                              and datetime.fromisoformat(order["orderedDateAndTime"]) >= clicked_at]

                if not new_orders:
                    executed_list.append({
                        "feature": f"Verify Order Saved - {name}",
                        "status": "FAILED",
                        "details": f"No new order for {name} in the patient's drug list "
                                   f"(status {drug_orders_response.status}, {len(drug_orders)} orders in list)"
                    })
                    continue

                order = new_orders[0]
                problems = []
                if order["frequencyCode"] != expected_frequency:
                    problems.append(f"frequency {order['frequencyCode']} (expected {expected_frequency})")
                if order["isCancelled"] or order["isDeleted"]:
                    problems.append("order is cancelled or deleted")

                executed_list.append({
                    "feature": f"Verify Order Saved - {name}",
                    "status": "FAILED" if problems else "PASSED",
                    "details": "; ".join(problems) if problems else
                               f"Order id {order['id']}, frequency {order['frequencyCode']}, "
                               f"CP status {order['cpStatus']}, ordered at {order['orderedDateAndTime']}"
                })

        except Exception as E:
            executed_list.append({
                "feature": "Verify Order Saved",
                "status": "FAILED",
                "details": f"Could not read the patient drug orders: {E}"
            })

    def verify_medication_notification(self, executed_list, notification_response, ip_id):
        # notifications/unread returns all UNREAD notifications for this doctor.
        # Look for the "sent for CP approval" one for this patient's encounter.
        try:
            notifications = notification_response.json()

            matches = [n for n in notifications
                       if n["event"] == NotificationsUnreadAPI.MEDICATION_SENT_EVENT
                       and f"Encounter: {ip_id}" in n["message"]]

            if matches:
                # Newest one, in case older unread ones for the same encounter are still there
                latest = max(matches, key=lambda n: n["createdAt"])
                executed_list.append({
                    "feature": "Verify Medication Notification",
                    "status": "PASSED",
                    "details": f"{latest['title']}: {latest['message']} (created {latest['createdAt']})"
                })
            else:
                executed_list.append({
                    "feature": "Verify Medication Notification",
                    "status": "FAILED",
                    "details": f"No CP approval notification found for encounter {ip_id} "
                               f"(status {notification_response.status}, {len(notifications)} unread)"
                })

        except Exception as E:
            executed_list.append({
                "feature": "Verify Medication Notification",
                "status": "FAILED",
                "details": f"Could not read the notifications: {E}"
            })






