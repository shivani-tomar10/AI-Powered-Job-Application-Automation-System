
import json
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from backend.services.ai_service import generate_ai_response


class JobCategory(BaseModel):
    job_title: str
    job_category: Literal[
        "AI/ML Engineer",
        "Data Analyst",
        "Data Scientist",
        "Python Developer",
        "Backend Developer",
        "Full Stack Developer",
        "Frontend Developer",
        "Software Engineer",
        "Other"
    ]
    experience_level: Literal[
        "Intern",
        "Fresher/Entry-Level",
        "Junior",
        "Mid-Level",
        "Senior",
        "Not specified"
    ]
    matched_skills: list[str] = Field(default_factory=list)
    reasoning: str


def categorize_job_description(job_description: str) -> JobCategory:
    """
    Categorize a job description using the local Ollama model.
    """

    if not job_description or not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    instructions = """
    You are an expert technical recruiter.

    Analyze the job description and classify the job.

    Return ONLY valid JSON. Do not include Markdown or explanations
    outside the JSON object.

    Use exactly this structure:

    {
        "job_title": "Job title",
        "job_category": "AI/ML Engineer",
        "experience_level": "Intern",
        "matched_skills": ["Python", "Machine Learning"],
        "reasoning": "Short explanation based on the job description"
    }

    Allowed job categories:
    - AI/ML Engineer
    - Data Analyst
    - Data Scientist
    - Python Developer
    - Backend Developer
    - Full Stack Developer
    - Frontend Developer
    - Software Engineer
    - Other

    Allowed experience levels:
    - Intern
    - Fresher/Entry-Level
    - Junior
    - Mid-Level
    - Senior
    - Not specified

    Rules:
    - Choose only one category.
    - Classify based on the main responsibilities and required skills.
    - Do not classify a role only by its title.
    - Use "Other" if no category is a reasonable match.
    - Use only skills explicitly mentioned in the description.
    - Do not invent experience requirements.
    - Use "Not specified" if experience level is unclear.
    - Treat internship explicitly mentioned as "Intern".
    - Return all required fields.
    """

    ai_response = generate_ai_response(
        instructions=instructions,
        prompt=(
            "Categorize only the following job description:\n\n"
            f"{job_description}"
        )
    )

    try:
        response_data = json.loads(ai_response)
        return JobCategory.model_validate(response_data)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"AI returned invalid JSON: {ai_response}"
        ) from error

    except ValidationError as error:
        raise ValueError(
            f"AI response does not match the required schema: {error}"
        ) from error
