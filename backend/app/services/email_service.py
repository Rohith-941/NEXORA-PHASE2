
import json
import logging
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import settings

logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def send_verification_email(recipient: str, otp: str) -> None:
    api_key = settings.brevo_api_key
    sender_email = settings.brevo_sender_email

    if not api_key:
        raise RuntimeError("Brevo API key is not configured.")

    if not sender_email:
        raise RuntimeError("Brevo sender email is not configured.")

    payload = {
        "sender": {
            "name": settings.brevo_sender_name,
            "email": sender_email,
        },
        "to": [{"email": recipient}],
        "subject": "NEXORA - Verify your email address",
        "textContent": (
            "Welcome to NEXORA!\n\n"
            f"Your email verification code is: {otp}\n\n"
            "This code expires in 10 minutes.\n\n"
            "If you did not request this registration, "
            "please ignore this email.\n\n"
            "NEXORA Security Team"
        ),
    }

    request = Request(
        BREVO_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "api-key": api_key,
            "content-type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=20) as response:
            if response.status not in (200, 201, 202):
                raise RuntimeError(
                    f"Brevo returned unexpected HTTP status: {response.status}"
                )

    except HTTPError as exc:
        logger.error("Brevo API returned HTTP %s", exc.code)
        raise RuntimeError(
            f"Brevo email request failed with HTTP {exc.code}."
        ) from exc

    except URLError as exc:
        logger.error("Brevo API connection failed: %s", type(exc.reason).__name__)
        raise RuntimeError("Could not connect to Brevo API.") from exc

