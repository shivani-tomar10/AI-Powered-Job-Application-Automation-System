# JobPilot AI – AI-Powered Job Application Automation System

JobPilot AI is an AI-powered job application management and automation system designed to simplify the job search process. It helps users manage job applications, analyze job descriptions, categorize job opportunities, generate professional emails, and automate application follow-ups.

## Features

### 1. Job Application Management
- Add, view, search, and filter job applications.
- Update application details and status.
- Delete application records.
- Track application activity through a dashboard.

### 2. AI-Powered Job Tools
- **Job Description Analyzer:** Extracts job titles, company names, technical skills, soft skills, experience, education, and responsibilities.
- **Job Categorizer:** Classifies job opportunities by job category and experience level.
- **Email Generator:** Generates professional application follow-up, recruiter follow-up, interview thank-you, and application status inquiry emails.
- Uses a locally hosted Ollama model to avoid paid AI API usage.

### 3. Automation
- **Zapier:** Google Forms → Google Sheets → Gmail notifications.
- **n8n:** Webhook integration with FastAPI for creating and updating job applications.
- **Weekly Follow-up Reminders:** Identifies applications that have remained in Applied status for at least seven days and sends email reminders.

### 4. Interactive Dashboard
- Application statistics and metrics.
- Application status overview.
- Recent application records.
- Search and filtering functionality.
- Integrated AI tools.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL, SQLAlchemy |
| AI Integration | Ollama, Qwen 2.5 3B |
| Automation | n8n, Zapier |
| API Testing | Swagger UI |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Project Architecture

```text
                       User
                         |
                    Streamlit UI
                         |
                      FastAPI
                    /    |     \
                   /     |      \
            PostgreSQL   AI    Automation
                        Ollama   n8n / Zapier
```

## Project Structure

```text
AI-Powered-Job-Application-Automation-System/
│
├── backend/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── database.py
│   ├── init_db.py
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── database/
├── docker/
├── docs/
├── n8n/
├── screenshots/
├── tests/
│
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.13 or compatible version
- Docker Desktop
- Ollama
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/shivani-tomar10/AI-Powered-Job-Application-Automation-System.git
cd AI-Powered-Job-Application-Automation-System
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env` with your own secure PostgreSQL credentials and n8n encryption key.

**Important:** Never commit your `.env` file or expose its secrets.

### 3. Install the Local AI Model

Install Ollama and download the model:

```bash
ollama pull qwen2.5:3b
```

### 4. Start the Application Using Docker

```bash
docker compose up -d --build
```

Check running containers:

```bash
docker compose ps
```

The backend container connects to Ollama running on the host machine.

### 5. Access the Application

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI Backend | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| n8n Automation | http://localhost:5678 |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome route |
| GET | `/health` | Health check |
| POST | `/applications` | Create an application |
| GET | `/applications` | Retrieve applications |
| PATCH | `/applications/{application_id}` | Update an application |
| DELETE | `/applications/{application_id}` | Delete an application |
| POST | `/ai/analyze-job` | Analyze a job description |
| POST | `/ai/categorize-job` | Categorize a job |
| POST | `/ai/generate-email` | Generate a professional email |

## Automation Workflows

### Zapier
Google Forms → Google Sheets → Gmail notifications.

### n8n
- Create job applications through FastAPI webhooks.
- Update application status and send email notifications.
- Schedule weekly follow-up reminders for pending applications.

## Security

- Sensitive configuration is stored in environment variables.
- `.env` is excluded from Git.
- `.dockerignore` excludes local secrets and development files from the Docker build context.
- Local Ollama integration avoids requiring a paid AI API key.

## Future Improvements

- Resume parsing and job-to-resume matching.
- Job portal integrations.
- Enhanced AI-powered job recommendations.
- Additional application analytics and reporting.

## Other Projects

### DocuMind AI – AI-Powered Document Question Answering System

An AI-powered application that enables users to upload documents and ask questions using Retrieval-Augmented Generation (RAG).

**GitHub Repository:** [DocuMind-AI](https://github.com/shivani-tomar10/DocuMind-AI)

## Author

**Shivani Tomar**

Aspiring AI/ML Engineer

- **LinkedIn:** https://www.linkedin.com/in/shivani-tomar10/
- **GitHub:** https://github.com/shivani-tomar10/