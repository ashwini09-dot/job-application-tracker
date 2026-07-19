from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum
from datetime import date, datetime

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class generateOtpRequest(BaseModel):
    email: EmailStr


class verifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    device_name: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class ApplicationCreate(BaseModel):

    company:str
    role:str
    location:str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    status:Optional[str]="Applied"
    notes:Optional[str]=None
    applied_date: Optional[str] = None




class ApplicationUpdate(BaseModel):
    company:Optional[str] = None
    role:Optional[str] = None
    location:Optional[str] = None
    source:Optional[str] = None
    applied_date:Optional[str] = None
    salary_min:Optional[float] = None
    salary_max:Optional[float] = None
    notes:Optional[str] = None




class ApplicationStatus(str, Enum):
    APPLIED = "Applied"
    SCREENING = "Screening"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"

class StatusUpdate(BaseModel):
    status: ApplicationStatus
    note: Optional[str] = None

class StatusHistory(BaseModel):
    status: ApplicationStatus
    changed_at: datetime
    note: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: str
    company: str
    role: str
    location: str
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    notes: Optional[str] = None
    status: ApplicationStatus
    status_history: list[StatusHistory] = []
    applied_date: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ApplicationStatisticsResponse(BaseModel):
    total_applications: int
    applied: int
    screening: int
    interview: int
    offer: int
    accepted: int
    rejected: int