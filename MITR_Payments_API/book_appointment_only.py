import os

import requests
from dotenv import load_dotenv

load_dotenv()


class apis_testing:

    def __init__(self):
        self.uhid = "20807261"

    def base_url_method(self):
        return os.environ["BASE_URL"]


    def get_token(self):
        url = f"{self.base_url_method()}/Auth/Login"
        payload = {"userName": os.environ["API_USERNAME"], "password": os.environ["API_PASSWORD"]}
        response = requests.post(url, json=payload)
        print(response.text)
        return response.json().get("access_token")

    def book_appointment(self):
        url = f"{self.base_url_method()}/FrontOffice/SavePatientAppointmentwithDoctor"
        payload = {
            "patientID": f"AIGG.{self.uhid}",
            "hospCode": "1100",
            "dcotorCode": "20033",
            "fromDateTime": "2026-10-14T19:25:00.000Z",
            "toDateTime": "2026-10-14T019:30:00.000Z",
            "consultationType": "NEW CONSULTATION",
            "sourceofAppointment": "AIGMitr_Mobile_nuat",
            "appointmentSaveDatetime": "2025-12-11T19:00:00.000Z",
            "savedBy": "AchalaOneAIG_User",
            "remarks": "Saved by MITR",
            "previousAppointmentID": 0,
            "isCashAppointment": True
        }
        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.get_token()}"
        }

        response = requests.post(url, json=payload, headers=headers)
        print(response.json)
        print("")
        order_id = response.json().get("response", {}).get("orderID")
        if not order_id:
            raise ValueError(f"Booking failed. Response: {response.json()}")
        print(order_id, self.uhid)
        return order_id, self.uhid  # order_id = appointment_id

    def get_patient_payment(self, order_id):
        appointment_id = order_id
        url = f"{self.base_url_method()}/FrontOffice/GetPatientPayment"
        payload = {
            "reg": self.uhid,
            "iaCode": "AIGG",
            "appointId": appointment_id,
            "fromdate": "2026-10-13T19:30:00.000Z",
            "hspLocation": 1100,
            "isCashAppointment": True
        }

        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.get_token()}"
        }

        response = requests.post(url, json=payload, headers=headers)

        print("HTTP Status:", response.status_code)
        print("Response Body:", response.text)

    def create_deposit(self, order_id):
        appointment_id = order_id
        url = f"{self.base_url_method()}/FrontOffice/OPDepositforBookedAppointments"
        payload = {
           "appointmentId": order_id,
           "cardNumber": 74185293,
           "uhid": self.uhid,
           "savedBy": "dkt3",
           "locationId": 1100,
           "paymentId": "PP-202511061207236708",
           "orderId": "order_RYsEiwqtBfZK691",
           "txnId": "pay_RYsEnUxL11LnMVa",
           "amount": 600,
           "mop": "DEBIT CARD",
           "cardType": "Visa",
           "cardValidity": "2027-12-05",
           "approvalNumber": "2010000000",
           "bankRRN": "12365478901",
           "bankName": "Bank of baroda",
           "status": "Success"
        }
        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.get_token()}"
        }

        response = requests.post(url, json=payload, headers=headers)

        print("HTTP Status:", response.status_code)
        print("Response Body:", response.text)

response_body = apis_testing()
order_id, uhid = response_body.book_appointment()
response_body.get_patient_payment(order_id)
response_body.create_deposit(order_id)
