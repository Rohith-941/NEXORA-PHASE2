import os

from app.models.user import User
from app.services.auth_service import hash_password


def bootstrap_admin(db):
    email = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    name = os.getenv("BOOTSTRAP_ADMIN_NAME", "").strip()
    password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")

    if not email or not name or not password:
        print("Admin bootstrap skipped: configuration not provided.")
        return

    if len(password) < 8:
        raise ValueError("Bootstrap admin password must be at least 8 characters.")

    existing = db.query(User).filter(User.email == email).first()

    if existing:
        print("Admin bootstrap skipped: account already exists.")
        return

    admin = User(
        name=name,
        email=email,
        hashed_password=hash_password(password),
        role="admin",
        is_email_verified=True,
    )

    db.add(admin)
    db.commit()

    print("Bootstrap administrator created successfully.")