from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)

    role = Column(
        String(20),
        nullable=False,
        default="employee",
        server_default="employee",
    )

    employee_id = Column(String(50), unique=True, nullable=True)
    phone = Column(String(30), nullable=True)
    department = Column(String(100), nullable=True)
    designation = Column(String(100), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Email verification fields
    is_email_verified = Column(Boolean, nullable=False, default=False)
    email_otp_hash = Column(String(255), nullable=True)
    email_otp_expires_at = Column(DateTime(timezone=True), nullable=True)
    email_otp_last_sent_at = Column(DateTime(timezone=True), nullable=True)
    email_otp_attempts = Column(Integer, nullable=False, default=0, server_default='0')
