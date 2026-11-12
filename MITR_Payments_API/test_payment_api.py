import requests

class TestPaymentAPIMethods:
    payment_id = None

    def test_get_patient_payment_details(self, base_url_method, get_token, book_appointment):
        order_ID, uhid = book_appointment
        url = f"{base_url_method}/FrontOffice/GetPatientPayment"

        payload = {
            "reg": uhid,
            "iaCode": "AIGG",
            "appointId": int(order_ID),
            "fromdate": "2025-09-01T09:48:50.837",
            "HSPLocation": 1100,
            "IsCashAppointment": True,
            "modelItems": [{"itemCode": "dummy", "quantity": 1}]
        }

        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {get_token}"
        }

        response = requests.post(url, json=payload, headers=headers)
        data =response.json()

        payment_id = data.get("response", [])[0].get("paymentID")
        print("PAYMENT ID:", payment_id)
        TestPaymentAPIMethods.payment_id = payment_id

    def test_deposit_creation(self, base_url_method, get_token, book_appointment):
        payment_id = TestPaymentAPIMethods.payment_id
        order_ID, uhid = book_appointment
        url = f"{base_url_method}/FrontOffice/OPDepositforBookedAppointments"
        payload = {
            "appointmentId": int(order_ID),
            "cardNumber": 74185293,
            "uhid": f"AIGG.{uhid}",
            "savedBy": "dkt3",
            "locationId": 1100,
            "paymentId": f"{payment_id}",
            "orderId": "order_RYsEiwqtBfZK691",
            "txnId": "pay_RYsEnUxL11kLnMVa",
            "amount": 1,
            "mop": "DEBIT CARD",
            "cardType": "Visa",
            "cardValidity": "2026-12-05T00:00:00",
            "approvalNumber": "2010000000",
            "bankRRN": "12365478901",
            "bankName": "Bank of Baroda",
            "status": "Success"
        }
        headers = {
            "accept": "*/*",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {get_token}"
        }
        response = requests.post(url, json=payload, headers=headers)
        data = response.json()
        print(data)
