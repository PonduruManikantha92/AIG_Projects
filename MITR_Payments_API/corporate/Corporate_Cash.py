import os

import requests
from dotenv import load_dotenv

load_dotenv()


class CorporateCashTesting:

    def __init__(self):
        self.base_url = os.environ["BASE_URL"]
        self.token = self.get_token()

    def get_token(self):
        url = f"{self.base_url}/Auth/Login"
        payload = {
            "userName": os.environ["CORPORATE_USERNAME"],
            "password": os.environ["CORPORATE_PASSWORD"],
        }

        response = requests.post(url, json=payload)

        if response.status_code != 200:
            raise Exception(f"Login failed: {response.text}")

        token = response.json().get("access_token")
        if not token:
            raise Exception("Access token not found")
        return token

    def check_the_appointment_eligibility(self):
        url = f"{self.base_url}/FrontOffice/GetpatientAppointmenteligibility"
        uhid = "20815491"

        payload = {"reg": uhid, "iacode": "AIGG"}
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code != 200:
            raise Exception(f"Eligibility failed: {response.text}")

        response_json = response.json()
        company_id = response_json["response"][0]["companyid"]

        print(f"UHID_Eligibility: {response.text}")
        return company_id, uhid

    def book_appointment(self):
        url = f"{self.base_url}/FrontOffice/SavePatientAppointmentwithDoctor"

        company_id, uhid = self.check_the_appointment_eligibility()
        if company_id == 0:
            is_cash = True
        else:
            is_cash = False

        payload = {
            "patientID": f"AIGG.{uhid}",
            "hospCode": "1100",
            "dcotorCode": "10009303",
            "fromDateTime": "2025-12-18T16:30:00.000Z",
            "toDateTime": "2025-12-18T17:00:00.000Z",
            "consultationType": "NEW CONSULTATION",
            "sourceofAppointment": "Mitr Mobile App",
            "appointmentSaveDatetime": "2025-12-13T19:00:00.000Z",
            "savedBy": "AIGMITR",
            "remarks": "MITR",
            "previousAppointmentID": 0,
            "isCashAppointment": is_cash
        }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code != 200:
            raise Exception(f"Booking failed: {response.text}")

        order_id = response.json().get("response", {}).get("orderID")
        if not order_id:
            raise Exception(f"Order ID missing: {response.json()}")

        print("Order ID:", order_id, "UHID:", uhid)
        print(" ")
        print(response.text)
        return order_id, uhid, is_cash
#         175454

    def patient_payment_details(self, order_id, uhid, is_cash):
        url = f"{self.base_url}/FrontOffice/GetPatientPayment"
        payload = {
              "reg": uhid,
              "iaCode": "AIGG",
              "appointId": order_id,
              "fromdate": "2025-09-01T09:48:50.837",
              "HSPLocation": 1100,
              "IsCashAppointment": is_cash,
              "modelItems": []
            }

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }

        response = requests.post(url, json= payload, headers= headers)
        response_json = response.json()

        if not response_json.get("response"):
            raise Exception(f"No payment details found: {response_json}")

        payment_id = response_json["response"][0]["paymentID"]
        totalAmounttobePaid = response_json["response"][0]["totalNetAmountafterScheme"]
        print("payment_details:" f"{response.text}")
        print(" ")
        print(payment_id)
        print(totalAmounttobePaid)
        return payment_id, totalAmounttobePaid

    def create_op_deposit_successfully(self):
        url = f"{self.base_url}/FrontOffice/OPDepositforBookedAppointments"
        # STEP 1: Book appointment ONCE
        order_id, uhid, is_cash = self.book_appointment()
        totalAmounttobePaid, payment_id = self.patient_payment_details(order_id, uhid, is_cash)
        payload = {
          "appointmentId": order_id,
          "cardNumber": 74185293,
          "uhid": f"AIGG.f'{uhid}'",
          "savedBy": "dkt3",
          "locationId": 1100,
          "paymentId": payment_id,
          "orderId": "order_RYsEiwqtBfZK691",
          "txnId": "pay_RYsEnUxL11kLnMVa",
          "amount": totalAmounttobePaid,
          "mop": "DEBIT CARD",
          "cardType": "Visa",
          "cardValidity": "2026-12-05",
          "approvalNumber": "2010000000",
          "bankRRN": "12365478901",
          "bankName": "Bank of Baroda",
          "status": "Success"
        }
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }

        response = requests.post(url, json= payload, headers= headers)
        print("response_of_deposit:" f"{response.text}")

corporate_cash = CorporateCashTesting()
corporate_cash.create_op_deposit_successfully()
