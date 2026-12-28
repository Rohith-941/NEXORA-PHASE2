import logging
from datetime import datetime, timedelta, timezone
import secrets

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limiter import limiter
from app.models.user import User
from app.models.revoked_token import RevokedToken
from app.schemas.auth import (
    RegisterRequest,
    EmployeeCreateRequest,
    LoginRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
    ResendVerificationRequest,
)
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.services.email_service import send_verification_email

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer(auto_error=False)


@router.post("/register")
@limiter.limit("5/hour")
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()

    existing = db.query(User).filter(User.email == email).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered.",
        )

    otp = f"{secrets.randbelow(1000000):06d}"

    user = User(
        name=payload.name.strip(),
        email=email,
        hashed_password=hash_password(payload.password),
        role="employee",
        employee_id=None,
        phone=None,
        department=None,
        designation=None,
        is_email_verified=False,
        email_otp_hash=hash_password(otp),
        email_otp_expires_at=datetime.utcnow() + timedelta(minutes=10),
        email_otp_last_sent_at=datetime.utcnow(),
    )

    try:
        db.add(user)
        db.commit()
        send_verification_email(email, otp)

    except Exception as exc:
        logger.exception(
            "Registration failed: %s",
            type(exc).__name__,
        )
        db.rollback()

        if user.id is not None:
            db.delete(user)
            db.commit()

        raise HTTPException(
            status_code=503,
            detail="Registration email could not be sent. Check Gmail SMTP settings.",
        )

@router.post("/resend-verification")
@limiter.limit("3/hour")
def resend_verification(
    payload: ResendVerificationRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=404, detail="Registration not found.")

    if user.is_email_verified:
        raise HTTPException(status_code=400, detail="Email is already verified.")

    now = datetime.utcnow()

    if user.email_otp_last_sent_at:
        last_sent = user.email_otp_last_sent_at.replace(tzinfo=None)
        elapsed = (now - last_sent).total_seconds()

        if elapsed < 60:
            remaining = max(1, int(60 - elapsed))
            raise HTTPException(
                status_code=429,
                detail=f"Please wait {remaining} seconds before requesting another code.",
            )

    otp = f"{secrets.randbelow(1000000):06d}"

    try:
        send_verification_email(email, otp)

    except Exception as exc:
        logger.exception(
            "Resend verification failed: %s",
            type(exc).__name__,
        )
        raise HTTPException(
            status_code=503,
            detail="Verification email could not be sent. Please try again later.",
        )

    user.email_otp_hash = hash_password(otp)
    user.email_otp_expires_at = now + timedelta(minutes=10)
    user.email_otp_last_sent_at = now
    user.email_otp_attempts = 0
    db.commit()
    return {
        "message": "A new verification code has been sent to your email.",
        "email": email,
    }


@router.post("/verify-email")
@limiter.limit("5/10minutes")
def verify_email(
    payload: VerifyEmailRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(status_code=404, detail="Registration not found.")

    if user.is_email_verified:
        return {"message": "Email is already verified."}

    if not user.email_otp_hash or not user.email_otp_expires_at:
        raise HTTPException(status_code=400, detail="Request a new verification code.")

    if user.email_otp_attempts >= 5:
        user.email_otp_hash = None
        user.email_otp_expires_at = None
        db.commit()
        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Request a new verification code.",
        )

    expires_at = user.email_otp_expires_at.replace(tzinfo=None)
    if datetime.utcnow() > expires_at:
        user.email_otp_hash = None
        user.email_otp_expires_at = None
        db.commit()
        raise HTTPException(
            status_code=400,
            detail="Verification code expired. Request a new verification code.",
        )

    if not verify_password(payload.otp, user.email_otp_hash):
        user.email_otp_attempts += 1

        if user.email_otp_attempts >= 5:
            user.email_otp_hash = None
            user.email_otp_expires_at = None

        db.commit()

        if user.email_otp_attempts >= 5:
            raise HTTPException(
                status_code=429,
                detail="Too many incorrect attempts. Request a new verification code.",
            )

        raise HTTPException(
            status_code=400,
            detail=f"Incorrect verification code. {5 - user.email_otp_attempts} attempts remaining.",
        )

    user.is_email_verified = True
    user.email_otp_hash = None
    user.email_otp_expires_at = None
    user.email_otp_last_sent_at = None
    user.email_otp_attempts = 0
    db.commit()

    return {"message": "Email verified successfully. You can now sign in."}


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Please verify your Gmail address before signing in.",
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required.")

    payload = decode_access_token(credentials.credentials)

    if not payload or "sub" not in payload or not payload.get("jti"):
        raise HTTPException(status_code=401, detail="Invalid or expired token.")

    revoked = db.query(RevokedToken).filter(
        RevokedToken.jti == payload["jti"]
    ).first()

    if revoked:
        raise HTTPException(
            status_code=401,
            detail="Session has been revoked. Please sign in again.",
        )

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token.")

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found.")

    return user

def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )
    return user


@router.get("/me", response_model=UserResponse)
def get_profile(user: User = Depends(get_current_user)):
    return user


@router.post("/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    payload = decode_access_token(credentials.credentials)

    if not payload or not payload.get("jti") or not payload.get("exp"):
        raise HTTPException(status_code=401, detail="Invalid token.")

    existing = db.query(RevokedToken).filter(
        RevokedToken.jti == payload["jti"]
    ).first()

    if not existing:
        expires_at = datetime.fromtimestamp(
            payload["exp"],
            tz=timezone.utc,
        )

        db.add(
            RevokedToken(
                jti=payload["jti"],
                expires_at=expires_at,
            )
        )
        db.commit()

    return {"message": "Logged out successfully. Session revoked."}

@router.get("/admin/employees", response_model=list[UserResponse])
def list_employees(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return (
        db.query(User)
        .filter(User.role == "employee")
        .order_by(User.id.desc())
        .all()
    )


@router.post("/admin/employees", response_model=UserResponse, status_code=201)
def create_employee(
    payload: EmployeeCreateRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()
    employee_id = payload.employee_id.strip()

    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email already registered.")

    if db.query(User).filter(User.employee_id == employee_id).first():
        raise HTTPException(status_code=409, detail="Employee ID already exists.")

    employee = User(
        name=payload.name.strip(),
        email=email,
        hashed_password=hash_password(payload.password),
        role="employee",
        employee_id=employee_id,
        phone=payload.phone.strip(),
        department=payload.department.strip(),
        designation=payload.designation.strip(),
        is_email_verified=True,
    )

    db.add(employee)
    db.commit()
    db.refresh(employee)
    return employee

