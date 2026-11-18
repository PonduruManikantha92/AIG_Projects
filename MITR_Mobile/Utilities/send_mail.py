
import pythoncom
import win32com.client as win32
from datetime import datetime
import os
import time
import html
from Utilities.config import REPORT_DIR, get_mail_to, get_mail_cc
from Utilities.customLogger import LogGen


def send_smoke_test_mail(status, passed, failed, execution_steps):
    print("DEBUG: send_smoke_test_mail() was called")

    mail_to = get_mail_to()
    if not mail_to:
        LogGen.loggen().info("MAIL_TO is not set; skipping smoke test mail.")
        return

    pythoncom.CoInitialize()

    try:
        # HTML report path
        report_path = str(REPORT_DIR / "smoke_report.html")

        # Wait until report generation completes
        for _ in range(10):
            if os.path.exists(report_path):
                size1 = os.path.getsize(report_path)
                time.sleep(1)
                size2 = os.path.getsize(report_path)

                if size1 == size2:
                    break
            else:
                time.sleep(1)

        outlook = win32.Dispatch("Outlook.Application")
        mail = outlook.CreateItem(0)

        # Email recipients
        mail.To = mail_to
        mail.CC = get_mail_cc()

        # Execution details
        current_time = datetime.now().strftime("%d-%m-%Y %H:%M")
        total = passed + failed

        mail.Subject = (
            f"MITR Smoke Execution - {status}"
            f" | Passed: {passed}"
            f" | Failed: {failed}"
        )

        # Build feature-by-feature execution table
        steps_html = ""

        if execution_steps:
            for step in execution_steps:
                feature = html.escape(
                    str(step.get("feature", "Unknown"))
                )
                step_status = html.escape(
                    str(step.get("status", "UNKNOWN"))
                )
                details = html.escape(
                    str(step.get("details", ""))
                )

                # Color the status text for easier reading
                if step_status.upper() == "PASSED":
                    status_html = (
                        '<span style="color:green;'
                        'font-weight:bold;">PASSED</span>'
                    )
                elif step_status.upper() == "FAILED":
                    status_html = (
                        '<span style="color:red;'
                        'font-weight:bold;">FAILED</span>'
                    )
                else:
                    status_html = status_html = step_status

                steps_html += f"""
                    <tr>
                        <td>{feature}</td>
                        <td>{status_html}</td>
                        <td>{details}</td>
                    </tr>
                """
        else:
            steps_html = """
                <tr>
                    <td colspan="3">
                        No feature-level execution results were recorded.
                        Please check the attached HTML report.
                    </td>
                </tr>
            """

        # Email body
        mail.HTMLBody = f"""
        <html>
        <body style="font-family:Arial,sans-serif;font-size:10pt;">

            <h2>MITR Smoke Test Execution Report</h2>

            <table border="1" cellpadding="6" cellspacing="0"
                   style="border-collapse:collapse;">
                <tr style="background-color:#eeeeee;">
                    <th>Total</th>
                    <th>Passed</th>
                    <th>Failed</th>
                    <th>Overall Status</th>
                </tr>
                <tr>
                    <td>{total}</td>
                    <td>{passed}</td>
                    <td>{failed}</td>
                    <td><b>{html.escape(str(status))}</b></td>
                </tr>
            </table>

            <br>

            <h3>Feature-wise Execution Results</h3>

            <table border="1" cellpadding="6" cellspacing="0"
                   style="border-collapse:collapse;width:100%;">
                <tr style="background-color:#eeeeee;">
                    <th>Feature</th>
                    <th>Status</th>
                    <th>Details</th>
                </tr>
                {steps_html}
            </table>

            <br>

            <b>Execution Time:</b> {current_time}

            <br><br>

            Please find the attached HTML report for detailed execution logs.

            <br><br>

            Regards,<br>
            Manikanta

        </body>
        </html>
        """

        # Attach the Pytest HTML report if it exists
        if os.path.exists(report_path):
            mail.Attachments.Add(report_path)
        else:
            print(f"WARNING: HTML report not found: {report_path}")

        # Send email
        mail.Send()

        print("Mail Sent Successfully")

    except Exception as e:
        print(f"Mail sending failed: {e}")

    finally:
        pythoncom.CoUninitialize()
