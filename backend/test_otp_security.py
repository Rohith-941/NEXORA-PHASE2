import tempfile
from pathlib import Path
from datetime import datetime, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.core.database import Base, get_db
from app.models.user import User
import app.api.auth_routes as auth

temp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
temp.close()

engine = create_engine(
    f"sqlite:///{temp.name}",
    connect_args={"check_same_thread": False},
)
TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

sent_emails = []


def fake_email(email, otp):
    sent_emails.append((email, otp))


auth.send_verification_email = fake_email

try:
    with TestingSession() as db:
        user = User(
            name="OTP Test User",
            email="otp-test@example.com",
            hashed_password=auth.hash_password("TestPassword123"),
            role="employee",
            is_email_verified=False,
            email_otp_hash=auth.hash_password("123456"),
            email_otp_expires_at=datetime.utcnow() + timedelta(minutes=10),
            email_otp_last_sent_at=datetime.utcnow() - timedelta(minutes=120),
            email_otp_attempts=0,
        )
        db.add(user)
        db.commit()

    client = TestClient(app)

    print("--- FIVE INCORRECT OTP ATTEMPTS ---")
    for attempt in range(1, 6):
        response = client.post(
            "/api/auth/verify-email",
            json={"email": "otp-test@example.com", "otp": "000000"},
        )
        print(f"Attempt {attempt}: HTTP {response.status_code}")

    with TestingSession() as db:
        user = db.query(User).filter_by(
            email="otp-test@example.com"
        ).first()
        print("OTP invalidated:", user.email_otp_hash is None)
        print("Attempt counter:", user.email_otp_attempts)

    print("\n--- RESEND VERIFICATION ---")
    response = client.post(
        "/api/auth/resend-verification",
        json={"email": "otp-test@example.com"},
    )
    print("Resend:", response.status_code)
    print("Mock emails sent:", len(sent_emails))

    with TestingSession() as db:
        user = db.query(User).filter_by(
            email="otp-test@example.com"
        ).first()
        print("Counter reset:", user.email_otp_attempts == 0)

    print("\n--- RESEND COOLDOWN ---")
    response = client.post(
        "/api/auth/resend-verification",
        json={"email": "otp-test@example.com"},
    )
    print("Immediate resend:", response.status_code)
    print("Expected: 429")

finally:
    app.dependency_overrides.clear()
    engine.dispose()
    Path(temp.name).unlink(missing_ok=True)
    print("\nTemporary test database removed.")
