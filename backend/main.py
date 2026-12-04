
from fastapi import FastAPI, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.database import engine
from backend.models.job_application import JobApplication
from backend.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationUpdate,
    JobApplicationResponse
)

from backend.services.job_analyzer import (
    analyze_job_description,
    JobAnalysis
)

from backend.services.job_categorizer import (
    categorize_job_description,
    JobCategory
)

from backend.services.email_generator import (
    generate_follow_up_email,
    EmailDraft,
    EmailType
)


app = FastAPI(
    title="AI-Powered Job Application Automation System",
    description="Manage and automate job applications with local AI.",
    version="1.3.0"
)


# AI Job Description Request Schema
class JobDescriptionRequest(BaseModel):
    job_description: str = Field(
        min_length=20,
        description="Complete job description to analyze"
    )


# AI Email Generation Request Schema
class EmailGenerationRequest(BaseModel):
    job_title: str = Field(
        min_length=2,
        description="Job position title"
    )

    company_name: str = Field(
        min_length=2,
        description="Company name"
    )

    email_type: EmailType = Field(
        description="Type of professional email"
    )

    recipient_name: str | None = Field(
        default=None,
        description="Name of the email recipient"
    )

    context: str | None = Field(
        default=None,
        description="Additional information for the email"
    )


# Database Dependency
def get_db():
    db = Session(engine)
    try:
        yield db
    finally:
        db.close()


# Home Endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to the AI-Powered Job Application Automation System!",
        "status": "running"
    }


# Health Check Endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Job Application API"
    }


# AI Job Description Analyzer
@app.post(
    "/ai/analyze-job",
    response_model=JobAnalysis
)
def analyze_job(request: JobDescriptionRequest):
    try:
        return analyze_job_description(
            request.job_description
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


# AI Job Categorizer
@app.post(
    "/ai/categorize-job",
    response_model=JobCategory
)
def categorize_job(request: JobDescriptionRequest):
    try:
        return categorize_job_description(
            request.job_description
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


# AI Follow-up Email Generator
@app.post(
    "/ai/generate-email",
    response_model=EmailDraft
)
def generate_email(request: EmailGenerationRequest):
    try:
        return generate_follow_up_email(
            job_title=request.job_title,
            company_name=request.company_name,
            email_type=request.email_type,
            recipient_name=request.recipient_name,
            context=request.context
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error


# Create a New Job Application with Duplicate Detection
@app.post(
    "/applications",
    response_model=JobApplicationResponse,
    status_code=201
)
def create_application(
    application: JobApplicationCreate,
    db: Session = Depends(get_db)
):
    application_data = application.model_dump()

    # Normalize the job URL
    job_url = application_data.get("job_url")

    if job_url:
        job_url = job_url.strip() or None

    application_data["job_url"] = job_url

    # Check for an existing application
    duplicate_query = db.query(JobApplication).filter(
        func.lower(func.trim(JobApplication.company_name))
        == application_data["company_name"].strip().lower(),
        func.lower(func.trim(JobApplication.job_title))
        == application_data["job_title"].strip().lower()
    )

    if job_url:
        duplicate_query = duplicate_query.filter(
            func.trim(JobApplication.job_url) == job_url
        )
    else:
        duplicate_query = duplicate_query.filter(
            JobApplication.job_url.is_(None)
        )

    existing_application = duplicate_query.first()

    if existing_application:
        raise HTTPException(
            status_code=409,
            detail="This job application already exists."
        )

    # Save the new application
    new_application = JobApplication(**application_data)

    db.add(new_application)
    db.commit()
    db.refresh(new_application)

    return new_application


# Get Applications with Pagination, Search and Filters
@app.get("/applications")
def get_applications(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: str | None = Query(None),
    status: str | None = Query(None),
    company: str | None = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(JobApplication)

    # Search by company name or job title
    if search:
        search_term = f"%{search.strip()}%"
        query = query.filter(
            (JobApplication.company_name.ilike(search_term)) |
            (JobApplication.job_title.ilike(search_term))
        )

    # Filter by application status
    if status:
        query = query.filter(
            JobApplication.status.ilike(status.strip())
        )

    # Filter by company name
    if company:
        query = query.filter(
            JobApplication.company_name.ilike(
                f"%{company.strip()}%"
            )
        )

    total = query.count()

    total_pages = (total + page_size - 1) // page_size

    applications = (
        query
        .order_by(JobApplication.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "applications": applications
    }


# Update an Existing Job Application
@app.patch(
    "/applications/{application_id}",
    response_model=JobApplicationResponse
)
def update_application(
    application_id: int,
    application: JobApplicationUpdate,
    db: Session = Depends(get_db)
):
    existing_application = db.query(JobApplication).filter(
        JobApplication.id == application_id
    ).first()

    if existing_application is None:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    update_data = application.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(existing_application, field, value)

    db.commit()
    db.refresh(existing_application)

    return existing_application


# Delete a Job Application
@app.delete("/applications/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    existing_application = db.query(JobApplication).filter(
        JobApplication.id == application_id
    ).first()

    if existing_application is None:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    db.delete(existing_application)
    db.commit()

    return {
        "message": "Job application deleted successfully",
        "application_id": application_id
    }
