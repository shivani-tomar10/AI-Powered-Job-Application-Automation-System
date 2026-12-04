import json

from pydantic import BaseModel, Field, ValidationError

from backend.services.ai_service import generate_ai_response


class JobAnalysis(BaseModel):
    job_title: str = Field(description="Job role or title")
    company_name: str | None = Field(
        default=None,
        description="Company name if mentioned"
    )
    summary: str = Field(description="Short job description summary")
    technical_skills: list[str] = Field(default_factory=list)
    soft_skills: list[str] = Field(default_factory=list)
    experience: str = Field(description="Required experience")
    education: str = Field(description="Education requirements")
    responsibilities: list[str] = Field(default_factory=list)


def analyze_job_description(job_description: str) -> JobAnalysis:
    if not job_description or not job_description.strip():
        raise ValueError("Job description cannot be empty.")

    instructions = """
    You are an expert technical recruiter and job description analyst.

    Analyze the provided job description carefully.

    Return ONLY a valid JSON object.
    Do not include Markdown, code fences, or explanations.

    Follow this exact structure:

    {
        "job_title": "Job title",
        "company_name": null,
        "summary": "One or two sentence summary",
        "technical_skills": ["Python", "SQL"],
        "soft_skills": ["Communication"],
        "experience": "Required experience",
        "education": "Education requirements",
        "responsibilities": ["Responsibility 1"]
    }

    Rules:
    - Use only information explicitly supported by the job description.
    - If company name is not mentioned, use null.
    - Write a useful one or two sentence summary using the
      role, skills, and responsibilities provided.
    - Do not write "Not specified" for summary if the job
      description contains enough information to summarize.
    - If experience is not mentioned, write "Not specified".
    - If education is not mentioned, write "Not specified".
    - Do not invent skills or responsibilities.
    - Preserve degree names exactly as written.
    - Never substitute BCA with BSc or MCA with MSc.
    - Do not use general knowledge to fill missing information.
    - Return all fields in the specified JSON structure.
    """

    ai_response = generate_ai_response(
        instructions=instructions,
        prompt=(
            "Analyze only the following job description. "
            "Preserve qualifications and requirements exactly "
            "as stated:\n\n"
            f"{job_description}"
        )
    )

    try:
        response_data = json.loads(ai_response)
        return JobAnalysis.model_validate(response_data)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"AI returned invalid JSON: {ai_response}"
        ) from error

    except ValidationError as error:
        raise ValueError(
            f"AI response does not match the required schema: {error}"
        ) from error