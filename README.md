# 💼 JobPilot AI
### AI-Powered Job Application Automation System

JobPilot AI is an AI-powered job application management and automation platform designed to help job seekers organize applications, analyze job descriptions, categorize opportunities, and generate professional follow-up emails.

It combines **FastAPI, PostgreSQL, Streamlit, Ollama, n8n, and Zapier** to provide an integrated job-search workflow.

[![Automated Tests](https://github.com/shivani-tomar10/AI-Powered-Job-Application-Automation-System/actions/workflows/tests.yml/badge.svg)](https://github.com/shivani-tomar10/AI-Powered-Job-Application-Automation-System/actions/workflows/tests.yml)

---

## 🚀 Features

### 1. Job Application Management
- Add, view, update, and delete job applications.
- Store company names, job titles, URLs, locations, statuses, and notes.
- Search and filter application records.
- Prevent duplicate applications.

### 2. AI Job Description Analyzer
- Analyze job descriptions using AI.
- Extract technical skills and soft skills.
- Identify experience and education requirements.
- Generate a concise job summary.

### 3. AI Job Categorizer
- Categorize job opportunities by role.
- Identify experience levels such as Intern, Junior, and Senior.
- Extract matched skills.
- Generate reasoning for the predicted category.

### 4. AI Email Generator
- Generate professional job application emails.
- Create application follow-ups and recruiter emails.
- Support multiple email types.
- Provide a template fallback when AI generation is unavailable.

### 5. Dashboard and Analytics
- Track total applications.
- Monitor application statuses.
- View application statistics and charts.
- Manage job-search activity through a Streamlit dashboard.

### 6. Workflow Automation
- **n8n:** Supports workflow automation and reminders.
- **Zapier:** Connects form submissions with Google Sheets and Gmail workflows.

### 7. Testing and Continuous Integration
- Automated API tests using Pytest.
- SQLite in-memory database for isolated tests.
- GitHub Actions workflow for automated testing on pushes and pull requests.

---

## 🖥️ Application Screenshots

### Dashboard
![JobPilot AI Dashboard](screenshots/dashboard.png)

### Application Management
![Job Application Management](screenshots/applications.png)

### AI Job Description Analyzer
![AI Job Analyzer](screenshots/ai-job-analyzer.png)

### AI Job Categorizer
![Job Categorizer](screenshots/job-categorizer.png)

### AI Email Generator
![Email Generator](screenshots/email-generator.png)

### FastAPI Swagger Documentation
![API Documentation](screenshots/api-docs.png)

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    U[Job Seeker] --> UI[Streamlit Frontend]
    UI --> API[FastAPI Backend]

    API --> DB[(PostgreSQL Database)]

    API --> AI[AI Services]
    AI --> O[Ollama Local LLM]

    API --> N[n8n Automation]
    Z[Zapier Workflows] --> GS[Google Sheets]
    Z --> G[Gmail]

    API --> CRUD[Application CRUD Operations]
    CRUD --> DB
```

### CI/CD Testing Architecture

```mermaid
flowchart TD
    A[Developer] --> B[Git Push or Pull Request]
    B --> C[GitHub Actions]
    C --> D[Install Dependencies]
    D --> E[Run Pytest]
    E --> F{Tests Passed?}
    F -->|Yes| G[Workflow Successful]
    F -->|No| H[Workflow Failed]
```

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| AI / LLM | Ollama |
| API Documentation | Swagger UI |
| Automation | n8n, Zapier |
| Testing | Pytest, HTTPX |
| Containerization | Docker, Docker Compose |
| CI/CD | GitHub Actions |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```text
AI-Powered-Job-Application-Automation-System/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── init_db.py
│   ├── models/
│   ├── schemas/
│   └── services/
│
├── database/
├── docker/
├── docs/
│
├── frontend/
│   └── app.py
│
├── n8n/
├── screenshots/
│   ├── dashboard.png
│   ├── applications.png
│   ├── api-docs.png
│   ├── ai-job-analyzer.png
│   ├── job-categorizer.png
│   └── email-generator.png
│
├── tests/
│   └── test_api.py
│
├── .github/
│   └── workflows/
│       └── tests.yml
│
├── .dockerignore
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.13
- Docker Desktop and Docker Compose
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/shivani-tomar10/AI-Powered-Job-Application-Automation-System.git

cd AI-Powered-Job-Application-Automation-System
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**macOS / Linux**
```bash
source venv/bin/activate
```

**Windows**
```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure your PostgreSQL credentials and required automation settings.

Keep your credentials and API keys private. Never commit your `.env` file to GitHub.

### 5. Start Ollama

Install Ollama and download the configured model:

```bash
ollama pull qwen2.5:3b
```

Start the Ollama service before using the AI features.

### 6. Run the application

Start the backend:

```bash
uvicorn backend.main:app --reload
```

Start the Streamlit frontend in another terminal:

```bash
streamlit run frontend/app.py
```

Open the application:

- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

---

## 🐳 Docker Deployment

JobPilot AI includes Docker and Docker Compose configuration for running its services together.

Start the application:

```bash
docker compose up --build
```

Run services in the background:

```bash
docker compose up --build -d
```

Stop services:

```bash
docker compose down
```

The application uses PostgreSQL, FastAPI, Streamlit, and n8n through the Docker Compose configuration.

**Note:** Ollama runs locally and must be accessible to the backend. Configure its connection appropriately for your environment.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Health check |
| POST | `/ai/analyze-job` | Analyze a job description |
| POST | `/ai/categorize-job` | Categorize a job |
| POST | `/ai/generate-email` | Generate an email |
| GET | `/applications` | Retrieve applications |
| POST | `/applications` | Create an application |
| PATCH | `/applications/{application_id}` | Update an application |
| DELETE | `/applications/{application_id}` | Delete an application |

Explore and test the endpoints using Swagger UI at `/docs`.

---

## 🧪 Automated Testing

The project includes automated backend API tests using Pytest and FastAPI TestClient.

The test suite covers:

- Root and health endpoints.
- Request validation.
- Creating and retrieving applications.
- Duplicate application prevention.
- Updating and deleting applications.
- Handling missing application records.

Run the tests:

```bash
python -m pytest -v
```

**Latest verified result:** 10 tests passed.

### GitHub Actions

The GitHub Actions workflow automatically runs the test suite on pushes and pull requests targeting the `main` branch.

[View GitHub Actions](https://github.com/shivani-tomar10/AI-Powered-Job-Application-Automation-System/actions)

---

## 🔐 Security

- Environment variables are used for sensitive configuration.
- `.env` files are excluded from Git.
- `.gitignore` and `.dockerignore` help prevent accidental exposure of sensitive files.
- Database credentials and automation secrets should never be committed to the repository.

---

## 🔮 Future Improvements

- Cloud deployment.
- Resume parsing and job-resume matching.
- Job recommendation system.
- Application status notifications.
- Enhanced analytics and reporting.
- Improved AI-generated email workflows.
- More comprehensive automated testing.

---

## 👩‍💻 Author

**Shivani Tomar**

Aspiring AI/ML Engineer

- **GitHub:** https://github.com/shivani-tomar10/
- **LinkedIn:** https://www.linkedin.com/in/shivani-tomar10/

### Other Projects

- [DocuMind-AI](https://github.com/shivani-tomar10/DocuMind-AI)

---

⭐ If you find this project interesting, consider giving the repository a star!