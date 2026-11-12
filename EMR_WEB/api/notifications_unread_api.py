

class NotificationsUnreadAPI:

    # Full URL ends with the logged-in doctor's id, e.g. .../unread/20033
    # Kept without the id so it works for any user.
    ENDPOINT = "/api/notifications/notifications/unread"
    METHOD = "GET"

    # Event the app sends after a medication order is saved
    MEDICATION_SENT_EVENT = "MEDICATION_SENT_FOR_CP_APPROVAL"
