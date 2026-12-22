import smtplib
import ssl
import certifi
from email.message import EmailMessage

from app.core.config import settings


def send_verification_email(recipient: str, otp: str) -> None:
    message = EmailMessage()
    message["Subject"] = "NEXORA - Verify your email address"
    message["From"] = settings.smtp_username
    message["To"] = recipient

    message.set_content(
        f"""
Welcome to NEXORA!

Your email verification code is:

{otp}

This code expires in 10 minutes.

If you did not request this registration, please ignore this email.

NEXORA Security Team
"""
    )

    context = ssl.create_default_context(cafile=certifi.where())

    with smtplib.SMTP(
        settings.smtp_host,
        settings.smtp_port,
        timeout=20,
    ) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(message)
