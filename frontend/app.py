
import os
import requests
import streamlit as st
import pandas as pd

from datetime import date


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="JobPilot AI",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

try:
    API_BASE_URL = (
        st.secrets.get("API_BASE_URL")
        or os.getenv("API_BASE_URL")
        or "http://127.0.0.1:8000"
    ).rstrip("/")

except Exception:
    API_BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://127.0.0.1:8000"
    ).rstrip("/")


STATUSES = [
    "Applied",
    "Shortlisted",
    "Interview",
    "Selected",
    "Rejected",
    "Withdrawn"
]

EMAIL_TYPES = [
    "Application Follow-up",
    "Interview Thank You",
    "Recruiter Follow-up",
    "Application Status Inquiry"
]


# --------------------------------------------------
# API HELPER FUNCTIONS
# --------------------------------------------------

def api_request(method, endpoint, **kwargs):
    """
    Send HTTP requests to the FastAPI backend.
    """

    url = f"{API_BASE_URL}{endpoint}"

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=180,
            **kwargs
        )

        if response.status_code >= 400:

            try:
                error_data = response.json()

                error_message = error_data.get(
                    "detail",
                    response.text
                )

            except ValueError:
                error_message = response.text

            st.error(
                f"API Error ({response.status_code}): "
                f"{error_message}"
            )

            return None

        if response.status_code == 204:
            return {}

        return response.json()

    except requests.exceptions.ConnectionError:

        st.error(
            "Cannot connect to FastAPI. "
            "Please check whether your backend is running."
        )

        return None

    except requests.exceptions.Timeout:

        st.error(
            "The request timed out. "
            "The backend may be starting or processing the request."
        )

        return None

    except requests.exceptions.RequestException as error:

        st.error(f"Request failed: {error}")

        return None


def get_all_applications():
    """
    Retrieve all application records using pagination.
    """

    all_applications = []
    page = 1

    while True:

        result = api_request(
            "GET",
            "/applications",
            params={
                "page": page,
                "page_size": 100
            }
        )

        if result is None:
            return None

        applications = result.get("applications", [])

        all_applications.extend(applications)

        if page >= result.get("total_pages", 1):
            break

        page += 1

    return all_applications


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("💼 JobPilot AI")

st.sidebar.caption(
    "AI-Powered Job Application Automation"
)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Applications",
        "AI Job Analyzer",
        "Job Categorizer",
        "Email Generator"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Powered by FastAPI, PostgreSQL and Streamlit"
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("📊 Dashboard")

    st.write(
        "Track your job applications and manage "
        "your job search with AI."
    )

    applications = get_all_applications()

    if applications is None:
        st.stop()

    total = len(applications)

    status_counts = {
        status: sum(
            1 for application in applications
            if (application.get("status") or "").lower()
            == status.lower()
        )
        for status in STATUSES
    }

    applied = status_counts["Applied"]
    interviews = status_counts["Interview"]
    selected = status_counts["Selected"]
    rejected = status_counts["Rejected"]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Applications", total)
    col2.metric("Applied", applied)
    col3.metric("Interviews", interviews)
    col4.metric("Selected", selected)

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Application Status")

        status_data = {
            status: count
            for status, count in status_counts.items()
            if count > 0
        }

        if status_data:

            st.bar_chart(
                pd.DataFrame.from_dict(
                    status_data,
                    orient="index",
                    columns=["Applications"]
                )
            )

        else:

            st.info("No application records available.")

    with right:

        st.subheader("Job Search Summary")

        st.metric("Rejected Applications", rejected)

        companies = len(
            set(
                application.get("company_name")
                for application in applications
                if application.get("company_name")
            )
        )

        st.metric("Companies Applied To", companies)

        st.metric(
            "Other Statuses",
            total - applied - interviews - selected - rejected
        )

    st.divider()

    st.subheader("Recent Applications")

    if applications:

        recent = sorted(
            applications,
            key=lambda item: item.get("id", 0),
            reverse=True
        )[:5]

        recent_data = [
            {
                "Company": item.get("company_name"),
                "Job Title": item.get("job_title"),
                "Status": item.get("status"),
                "Applied Date": item.get("applied_date")
            }
            for item in recent
        ]

        st.dataframe(
            pd.DataFrame(recent_data),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "You haven't added any applications yet. "
            "Go to Applications to get started."
        )


# --------------------------------------------------
# APPLICATION MANAGEMENT
# --------------------------------------------------

elif page == "Applications":

    st.title("📁 Job Applications")

    st.write(
        "Add, search, update and manage your job applications."
    )

    tab1, tab2, tab3 = st.tabs(
        [
            "Add Application",
            "View Applications",
            "Update / Delete"
        ]
    )

    # ----------------------------------------------
    # ADD APPLICATION
    # ----------------------------------------------

    with tab1:

        st.subheader("Add New Application")

        with st.form("add_application_form"):

            company_name = st.text_input(
                "Company Name *"
            )

            job_title = st.text_input(
                "Job Title *"
            )

            job_url = st.text_input(
                "Job URL"
            )

            location = st.text_input(
                "Location"
            )

            status = st.selectbox(
                "Application Status",
                STATUSES
            )

            include_date = st.checkbox(
                "Add application date",
                value=True
            )

            applied_date = st.date_input(
                "Applied Date",
                value=date.today(),
                disabled=not include_date
            )

            recruiter_name = st.text_input(
                "Recruiter Name"
            )

            recruiter_email = st.text_input(
                "Recruiter Email"
            )

            notes = st.text_area(
                "Notes"
            )

            submitted = st.form_submit_button(
                "Save Application",
                use_container_width=True
            )

            if submitted:

                if not company_name.strip():

                    st.error("Company name is required.")

                elif not job_title.strip():

                    st.error("Job title is required.")

                else:

                    payload = {
                        "company_name": company_name.strip(),
                        "job_title": job_title.strip(),
                        "job_url": job_url.strip() or None,
                        "location": location.strip() or None,
                        "status": status,
                        "applied_date": (
                            applied_date.isoformat()
                            if include_date
                            else None
                        ),
                        "recruiter_name": (
                            recruiter_name.strip() or None
                        ),
                        "recruiter_email": (
                            recruiter_email.strip() or None
                        ),
                        "notes": notes.strip() or None
                    }

                    result = api_request(
                        "POST",
                        "/applications",
                        json=payload
                    )

                    if result:

                        st.success(
                            "Application saved successfully!"
                        )

                        st.json(result)


    # ----------------------------------------------
    # VIEW APPLICATIONS
    # ----------------------------------------------

    with tab2:

        st.subheader("All Applications")

        search = st.text_input(
            "Search by company or job title"
        )

        filter_status = st.selectbox(
            "Filter by Status",
            ["All"] + STATUSES
        )

        filter_company = st.text_input(
            "Filter by Company"
        )

        result = api_request(
            "GET",
            "/applications",
            params={
                "page": 1,
                "page_size": 100,
                "search": search or None,
                "status": (
                    filter_status
                    if filter_status != "All"
                    else None
                ),
                "company": filter_company or None
            }
        )

        if result is not None:

            records = result.get("applications", [])

            st.caption(
                f"Total matching applications: "
                f"{result.get('total', 0)}"
            )

            if records:

                display_data = [
                    {
                        "ID": item.get("id"),
                        "Company": item.get("company_name"),
                        "Job Title": item.get("job_title"),
                        "Location": item.get("location"),
                        "Status": item.get("status"),
                        "Applied Date": item.get("applied_date")
                    }
                    for item in records
                ]

                st.dataframe(
                    pd.DataFrame(display_data),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info("No matching applications found.")


    # ----------------------------------------------
    # UPDATE / DELETE APPLICATION
    # ----------------------------------------------

    with tab3:

        st.subheader("Update or Delete Application")

        records = get_all_applications()

        if records is None:
            st.stop()

        if records:

            options = {
                (
                    f"#{item['id']} - "
                    f"{item['company_name']} - "
                    f"{item['job_title']}"
                ): item
                for item in records
            }

            selected_label = st.selectbox(
                "Select Application",
                list(options.keys())
            )

            selected_application = options[selected_label]

            st.write(
                f"Application ID: "
                f"{selected_application['id']}"
            )

            with st.form("update_application_form"):

                updated_company = st.text_input(
                    "Company Name",
                    value=selected_application.get(
                        "company_name", ""
                    ) or ""
                )

                updated_title = st.text_input(
                    "Job Title",
                    value=selected_application.get(
                        "job_title", ""
                    ) or ""
                )

                updated_location = st.text_input(
                    "Location",
                    value=selected_application.get(
                        "location", ""
                    ) or ""
                )

                current_status = selected_application.get(
                    "status", "Applied"
                )

                status_options = list(STATUSES)

                if current_status not in status_options:
                    status_options.append(current_status)

                updated_status = st.selectbox(
                    "Status",
                    status_options,
                    index=status_options.index(current_status)
                )

                updated_url = st.text_input(
                    "Job URL",
                    value=selected_application.get(
                        "job_url", ""
                    ) or ""
                )

                updated_recruiter = st.text_input(
                    "Recruiter Name",
                    value=selected_application.get(
                        "recruiter_name", ""
                    ) or ""
                )

                updated_email = st.text_input(
                    "Recruiter Email",
                    value=selected_application.get(
                        "recruiter_email", ""
                    ) or ""
                )

                updated_notes = st.text_area(
                    "Notes",
                    value=selected_application.get(
                        "notes", ""
                    ) or ""
                )

                update_submitted = st.form_submit_button(
                    "Update Application",
                    use_container_width=True
                )

                if update_submitted:

                    if not updated_company.strip():

                        st.error("Company name is required.")

                    elif not updated_title.strip():

                        st.error("Job title is required.")

                    else:

                        payload = {
                            "company_name": updated_company.strip(),
                            "job_title": updated_title.strip(),
                            "location": updated_location.strip() or None,
                            "status": updated_status,
                            "job_url": updated_url.strip() or None,
                            "recruiter_name": (
                                updated_recruiter.strip() or None
                            ),
                            "recruiter_email": (
                                updated_email.strip() or None
                            ),
                            "notes": updated_notes.strip() or None
                        }

                        result = api_request(
                            "PATCH",
                            f"/applications/{selected_application['id']}",
                            json=payload
                        )

                        if result:

                            st.success(
                                "Application updated successfully!"
                            )

                            st.json(result)

            st.divider()

            st.subheader("Delete Application")

            confirm_delete = st.checkbox(
                "I understand that deleting an application is permanent."
            )

            if st.button(
                "Delete Selected Application",
                type="primary",
                disabled=not confirm_delete
            ):

                result = api_request(
                    "DELETE",
                    f"/applications/{selected_application['id']}"
                )

                if result:

                    st.success(
                        "Application deleted successfully!"
                    )

                    st.rerun()

        else:

            st.info("No applications available to update or delete.")


# --------------------------------------------------
# AI JOB DESCRIPTION ANALYZER
# --------------------------------------------------

elif page == "AI Job Analyzer":

    st.title("🤖 AI Job Description Analyzer")

    st.write(
        "Extract job requirements, skills, education "
        "and responsibilities using AI."
    )

    job_description = st.text_area(
        "Paste Job Description",
        height=300,
        placeholder="Paste the complete job description here..."
    )

    if st.button(
        "Analyze Job Description",
        type="primary"
    ):

        if len(job_description.strip()) < 20:

            st.warning(
                "Please enter a job description "
                "containing at least 20 characters."
            )

        else:

            with st.spinner("Analyzing job description..."):

                result = api_request(
                    "POST",
                    "/ai/analyze-job",
                    json={
                        "job_description": job_description
                    }
                )

            if result:

                st.success("Analysis completed!")

                st.subheader(
                    result.get("job_title", "Job Analysis")
                )

                st.write(
                    f"**Company:** "
                    f"{result.get('company_name') or 'Not specified'}"
                )

                st.divider()

                st.subheader("📋 Job Summary")

                st.write(
                    result.get("summary") or "Not specified"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.subheader("💻 Technical Skills")

                    technical_skills = result.get(
                        "technical_skills", []
                    )

                    if technical_skills:

                        for skill in technical_skills:
                            st.markdown(f"- {skill}")

                    else:

                        st.info("No technical skills identified.")

                    st.subheader("🤝 Soft Skills")

                    soft_skills = result.get(
                        "soft_skills", []
                    )

                    if soft_skills:

                        for skill in soft_skills:
                            st.markdown(f"- {skill}")

                    else:

                        st.info("No soft skills identified.")

                with col2:

                    st.subheader("💼 Experience")

                    st.write(
                        result.get("experience") or "Not specified"
                    )

                    st.subheader("🎓 Education")

                    st.write(
                        result.get("education") or "Not specified"
                    )

                st.divider()

                st.subheader("📝 Key Responsibilities")

                responsibilities = result.get(
                    "responsibilities", []
                )

                if responsibilities:

                    for responsibility in responsibilities:
                        st.markdown(f"- {responsibility}")

                else:

                    st.info("No responsibilities identified.")

                with st.expander("View Complete JSON"):
                    st.json(result)


# --------------------------------------------------
# AI JOB CATEGORIZER
# --------------------------------------------------

elif page == "Job Categorizer":

    st.title("🏷️ AI Job Categorizer")

    st.write(
        "Automatically classify a job and identify "
        "its experience level and matching skills."
    )

    job_description = st.text_area(
        "Paste Job Description",
        height=300,
        placeholder="Paste the complete job description here..."
    )

    if st.button(
        "Categorize Job",
        type="primary"
    ):

        if len(job_description.strip()) < 20:

            st.warning(
                "Please enter a job description "
                "containing at least 20 characters."
            )

        else:

            with st.spinner("Categorizing job..."):

                result = api_request(
                    "POST",
                    "/ai/categorize-job",
                    json={
                        "job_description": job_description
                    }
                )

            if result:

                st.success("Categorization completed!")

                col1, col2 = st.columns(2)

                with col1:

                    st.metric(
                        "Job Category",
                        result.get("job_category")
                    )

                with col2:

                    st.metric(
                        "Experience Level",
                        result.get("experience_level")
                    )

                st.subheader(
                    result.get("job_title", "Job Title")
                )

                st.write("**Matched Skills**")

                st.write(
                    result.get("matched_skills", [])
                )

                st.write("**Reasoning**")

                st.write(result.get("reasoning"))

                with st.expander("View Complete JSON"):
                    st.json(result)


# --------------------------------------------------
# AI EMAIL GENERATOR
# --------------------------------------------------

elif page == "Email Generator":

    st.title("✉️ AI Email Generator")

    st.write(
        "Generate professional job application "
        "and recruitment emails."
    )

    with st.form("email_generator_form"):

        job_title = st.text_input(
            "Job Title",
            placeholder="AI/ML Engineer Intern"
        )

        company_name = st.text_input(
            "Company Name",
            placeholder="Company name"
        )

        email_type = st.selectbox(
            "Email Type",
            EMAIL_TYPES
        )

        recipient_name = st.text_input(
            "Recipient Name",
            placeholder="Hiring Manager"
        )

        context = st.text_area(
            "Additional Context",
            placeholder="Enter any additional information..."
        )

        generate_email = st.form_submit_button(
            "Generate Email",
            type="primary",
            use_container_width=True
        )

    if generate_email:

        if not job_title.strip() or not company_name.strip():

            st.warning(
                "Job title and company name are required."
            )

        else:

            with st.spinner("Generating professional email..."):

                result = api_request(
                    "POST",
                    "/ai/generate-email",
                    json={
                        "job_title": job_title,
                        "company_name": company_name,
                        "email_type": email_type,
                        "recipient_name": recipient_name or None,
                        "context": context or None
                    }
                )

            if result:

                st.success("Email generated successfully!")

                st.caption(
                    f"Generation method: "
                    f"{result.get('generation_method', 'Not specified')}"
                )

                st.subheader("Email Subject")

                st.code(
                    result.get("subject", ""),
                    language=None
                )

                st.subheader("Email Body")

                email_body = result.get("email_body", "")

                st.text_area(
                    "Generated Email",
                    value=email_body,
                    height=250,
                    key="generated_email_body"
                )

                st.caption(
                    "Copy the email and personalize it "
                    "before sending."
                )

                with st.expander("View Complete JSON"):
                    st.json(result)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "JobPilot AI | Version 1.0.0"
)

st.sidebar.caption(
    "Backend: Render | Database: Neon"
)

st.sidebar.caption(
    "Local AI inference: Ollama"
)
