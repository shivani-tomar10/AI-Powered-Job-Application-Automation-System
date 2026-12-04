
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr


class JobApplicationCreate(BaseModel):
    company_name: str
    job_title: str
    job_url: str | None = None
    location: str | None = None
    status: str = "Applied"
    applied_date: date | None = None
    recruiter_name: str | None = None
    recruiter_email: EmailStr | None = None
    notes: str | None = None


class JobApplicationResponse(JobApplicationCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class JobApplicationUpdate(BaseModel):
    company_name: str | None = None
    job_title: str | None = None
    job_url: str | None = None
    location: str | None = None
    status: str | None = None
    applied_date: date | None = None
    recruiter_name: str | None = None
    recruiter_email: str | None = None
    notes: str | None = None
