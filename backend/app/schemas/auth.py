from pydantic import BaseModel, ConfigDict, Field


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=8, max_length=128)


class EmployeeCreateRequest(RegisterRequest):
    employee_id: str = Field(min_length=2, max_length=50)
    phone: str = Field(min_length=7, max_length=30)
    department: str = Field(min_length=2, max_length=100)
    designation: str = Field(min_length=2, max_length=100)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: str
    employee_id: str | None = None
    phone: str | None = None
    department: str | None = None
    designation: str | None = None


class VerifyEmailRequest(BaseModel):
    email: str
    otp: str = Field(min_length=6, max_length=6)


class ResendVerificationRequest(BaseModel):
    email: str
