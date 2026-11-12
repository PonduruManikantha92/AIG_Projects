import os

import pytest
import requests
from dotenv import load_dotenv

load_dotenv()

@pytest.fixture
def base_url_method():
    return os.environ["BASE_URL"]

@pytest.fixture
def get_token(base_url_method):
    url = f"{base_url_method}/Auth/Login"
    payload = {"userName": os.environ["API_USERNAME"], "password": os.environ["API_PASSWORD"]}
    response = requests.post(url, json=payload)
    return response.json().get("access_token")

@pytest.fixture
def book_appointment(base_url_method, get_token):
    url = f"{base_url_method}/FrontOffice/SavePatientAppointmentwithDoctor"
    uhid = "20807268"
    payload = {
        "patientID": f"AIGG.{uhid}",
        "hospCode": "1100",
        "dcotorCode": "20242",
        "fromDateTime": "2025-12-15T12:40:00.000Z",
        "toDateTime": "2025-12-15T12:45:00.000Z",
        "consultationType": "NEW CONSULTATION",
        "sourceofAppointment": "Mitr Mobile App",
        "appointmentSaveDatetime": "2025-12-11T19:00:00.000Z",
        "savedBy": "AIGMITR",
        "remarks": "MITR",
        "previousAppointmentID": 0,
        "isCashAppointment": True
    }
    headers = {
        "accept": "*/*",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {get_token}"
    }

    response = requests.post(url, json=payload, headers=headers)
    order_id = response.json().get("response", {}).get("orderID")
    if not order_id:
        raise ValueError(f"Booking failed. Response: {response.json()}")
    return order_id, uhid
