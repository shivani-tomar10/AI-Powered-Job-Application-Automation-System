
import json
import re
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    field_validator
)

from backend.services.ai_service import generate_ai_response


EmailType = Literal[
    "Application Follow-up",
    "Interview Thank You",
    "Recruiter Follow-up",
    "Application Status Inquiry"
]

GenerationMethod = Literal[
    "AI-generated",
    "Template fallback"
]


class EmailDraft(BaseModel):
    subject: str = Field(min_length=5)
    email_body: str = Field(min_length=50)
    email_type: EmailType
    tone: str
    generation_method: GenerationMethod

    @field_validator("subject")
    @classmethod
    def validate_subject(cls, value):
        value = value.strip()

        if value.lower() == "email subject":
            raise ValueError("Placeholder subject detected.")

        return value

    @field_validator("email_body")
    @classmethod
    def validate_email_body(cls, value):
        value = value.strip()
        lower_value = value.lower()

        formatting_errors = [
            "internposition",
            "areany",
            "theai/ml",
            "thepython",
            "thedata",
            "tofollow",
            "qualificationsfurther",
            "regardingthe",
            "nextsteps",
            "inthis",
            "ofthis",
            "aboutthis"
        ]

        for phrase in formatting_errors:
            if phrase in lower_value:
                raise ValueError(
                    f"Formatting error detected: {phrase}"
                )

        unsupported_phrases = [
            "a few days ago",
            "few days ago",
            "a week ago",
            "last week",
            "two weeks ago",
            "a month ago",
            "yesterday",
            "submitted my application materials",
            "submitted my application on",
            "since submitting my application",
            "innovative projects",
            "exciting projects",
            "cutting-edge projects",
            "industry-leading projects",
            "projects and initiatives",
            "your company's reputation",
            "your company culture",
            "your company's mission",
            "my background in",
            "my programming experience",
            "my qualifications further"
        ]

        for phrase in unsupported_phrases:
            if phrase in lower_value:
                raise ValueError(
                    f"Unsupported information detected: {phrase}"
                )

        if "[submission date]" in lower_value:
            raise ValueError("Unsupported date placeholder.")

        if "[your name]" not in lower_value:
            raise ValueError("Missing [Your Name] placeholder.")

        if not any(
            greeting in lower_value
            for greeting in ["dear ", "hello ", "hi "]
        ):
            raise ValueError("Email greeting is missing.")

        if not any(
            closing in lower_value
            for closing in [
                "best regards",
                "kind regards",
                "sincerely"
            ]
        ):
            raise ValueError("Professional closing is missing.")

        return value


def clean_context(context: str | None) -> str | None:
    """Normalize whitespace and common joined words in user context."""

    if not context or not context.strip():
        return None

    cleaned = " ".join(context.split())

    joined_words = {
        "inthis": "in this",
        "ofthis": "of this",
        "aboutthis": "about this",
        "forthis": "for this",
        "tothis": "to this",
        "withthis": "with this"
    }

    for incorrect, corrected in joined_words.items():
        cleaned = re.sub(
            re.escape(incorrect),
            corrected,
            cleaned,
            flags=re.IGNORECASE
        )

    return cleaned


def build_safe_email(
    job_title: str,
    company_name: str,
    email_type: EmailType,
    recipient_name: str | None = None,
    context: str | None = None
) -> EmailDraft:

    recipient = (
        recipient_name.strip()
        if recipient_name and recipient_name.strip()
        else "Hiring Manager"
    )

    if email_type == "Application Follow-up":
        subject = f"Application Follow-up - {job_title}"

        body = (
            f"Dear {recipient},\n\n"
            f"I am writing to follow up on my application "
            f"for the {job_title} position at {company_name}. "
            f"I remain interested in this opportunity. "
            f"Please let me know if any additional information "
            f"is required or if there are updates regarding the next steps.\n"
        )

    elif email_type == "Interview Thank You":
        subject = f"Thank You - {job_title} Interview"

        body = (
            f"Dear {recipient},\n\n"
            f"Thank you for the opportunity to interview "
            f"for the {job_title} position at {company_name}. "
            f"I appreciate your time and consideration. "
            f"Please let me know if you need any additional "
            f"information from me.\n"
        )

    elif email_type == "Recruiter Follow-up":
        subject = f"Follow-up Regarding {job_title} Opportunity"

        body = (
            f"Dear {recipient},\n\n"
            f"I am reaching out regarding the {job_title} "
            f"opportunity at {company_name}. "
            f"I would appreciate any updates or guidance "
            f"regarding the next steps. "
            f"Please let me know if any additional information "
            f"is required.\n"
        )

    else:
        subject = f"Application Status Inquiry - {job_title}"

        body = (
            f"Dear {recipient},\n\n"
            f"I am writing to inquire about the status of "
            f"my application for the {job_title} position "
            f"at {company_name}. "
            f"I would appreciate any updates you can share "
            f"regarding my application.\n"
        )

    cleaned_context = clean_context(context)

    if cleaned_context:
        body += (
            f"\nAdditional information: "
            f"{cleaned_context}\n"
        )

    body += "\nBest regards,\n[Your Name]"

    return EmailDraft(
        subject=subject,
        email_body=body,
        email_type=email_type,
        tone="Professional and polite",
        generation_method="Template fallback"
    )


def generate_follow_up_email(
    job_title: str,
    company_name: str,
    email_type: EmailType,
    recipient_name: str | None = None,
    context: str | None = None
) -> EmailDraft:

    if not job_title or not job_title.strip():
        raise ValueError("Job title cannot be empty.")

    if not company_name or not company_name.strip():
        raise ValueError("Company name cannot be empty.")

    job_title = job_title.strip()
    company_name = company_name.strip()
    context = clean_context(context)

    instructions = """
    You are a professional recruitment email writer.

    Return ONLY valid JSON with these fields:

    {
        "subject": "Email subject",
        "email_body": "Complete email body",
        "email_type": "Application Follow-up",
        "tone": "Professional and polite"
    }

    Rules:
    - Use only supplied information.
    - Never invent company projects or achievements.
    - Never invent applicant experience or qualifications.
    - Never invent dates or previous interactions.
    - Never assume interview details.
    - Use proper word spacing.
    - Include a greeting.
    - Include a professional closing.
    - End with [Your Name].
    - Return valid JSON only.
    """

    prompt = f"""
    Job title: {job_title}
    Company: {company_name}
    Email type: {email_type}
    Recipient: {recipient_name or "Hiring Manager"}
    Context: {context or "No additional context provided"}

    Generate a complete professional email.
    Use only the information supplied.
    """

    try:
        ai_response = generate_ai_response(
            instructions=instructions,
            prompt=prompt
        )

        response_data = json.loads(ai_response)
        response_data["generation_method"] = "AI-generated"

        return EmailDraft.model_validate(response_data)

    except (
        json.JSONDecodeError,
        ValidationError,
        RuntimeError,
        TypeError
    ):
        return build_safe_email(
            job_title=job_title,
            company_name=company_name,
            email_type=email_type,
            recipient_name=recipient_name,
            context=context
        )
