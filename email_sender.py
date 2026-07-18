"""
Sends the generated Excel report as an email attachment via Gmail SMTP.
Requires three environment variables (set as GitHub Actions secrets):
  EMAIL_FROM           - your Gmail address
  EMAIL_APP_PASSWORD   - a Gmail "App Password" (NOT your normal password)
  EMAIL_TO             - recipient address (can be same as EMAIL_FROM)
"""
import os
import smtplib
from email.message import EmailMessage
from datetime import datetime


def send_email_with_attachment(file_path: str, subject: str = None):
    sender = os.environ["EMAIL_FROM"]
    password = os.environ["EMAIL_APP_PASSWORD"]
    recipient = os.environ["EMAIL_TO"]

    msg = EmailMessage()
    msg["Subject"] = subject or f"Weekly NSE Band Report - {datetime.now().strftime('%d %b %Y')}"
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(
        "Attached is your weekly NSE volatility band report.\n\n"
        "Each sheet (1W, 2W, 1M, 3M, 6M, 12M, 3Y) is sorted with the "
        "thinnest band (% of price) at the top."
    )

    with open(file_path, "rb") as f:
        file_data = f.read()
        file_name = os.path.basename(file_path)

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=file_name,
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)

    print(f"Email sent to {recipient}.")
