# Problem 1 — AI Hiring Assistant

## Overview

This project implements a web-based AI Hiring Assistant using Hunar.AI Voice AI Agents.

The application is designed around a recruiter workflow where candidates have already applied for a job. A recruiter can view open roles, review applicants, initiate an AI screening call for a candidate, and view the structured screening result returned by the Hunar.AI agent.

The implementation focuses on integrating the Hunar.AI voice screening workflow into a simple recruiter-facing application rather than recreating functionality already handled by the Hunar platform.

## Deployed Application

**Frontend:**  
https://hunar-ai-assignment.vercel.app

**Backend:**  
https://hunar-ai-assignment.onrender.com

**API Documentation:**  
https://hunar-ai-assignment.onrender.com/docs

---

## Problem Interpretation

The hiring assistant was approached as a screening workflow for candidates who have already entered the recruitment pipeline.

The implemented flow is:

1. A recruiter creates or selects a job.
2. Existing applicants for the job are displayed.
3. The recruiter selects a candidate.
4. An AI screening call is initiated using the Hunar.AI API.
5. Hunar.AI conducts the screening conversation using the configured voice agent.
6. The application retrieves and stores the structured screening result.
7. The recruiter can review the result from the dashboard.

The system intentionally keeps the recruiter involved in the process. Screening results are presented as decision-support information rather than being used to automatically reject or advance candidates.

---

## Features

### Job Management

Recruiters can:

- View available jobs
- Create a new job
- Associate a Hunar.AI screening agent with the job

The selected Hunar agent is stored with the job so that candidate screening can be initiated without requiring the recruiter to configure the agent again.

### Applicant Management

Candidates are represented independently from their applications.

An `applications` table links candidates and jobs, allowing the same candidate to apply for multiple roles without duplicating candidate information.

For this assignment, synthetic candidate profiles are seeded into the database to represent applicants that would normally already exist in a recruitment system.

### AI Voice Screening

A recruiter can initiate an AI screening call directly from the candidate screening page.

The backend sends the candidate information and configured agent ID to Hunar.AI.

The selected screening agent requires:

- `callee_name`
- `mobile_number`

No additional custom variables are required for the selected agent, so the application sends an empty `custom_data` object.

### Screening Results

Screening results returned by Hunar.AI are stored as JSON rather than being split into a large number of database columns.

The recruiter dashboard currently displays relevant fields such as:

- Overall score
- Technical score
- Experience score
- Role-fit score
- Communication score
- Recommendation
- Interest level
- Candidate summary
- Strengths
- Concerns
- Next steps

The complete result remains stored in the database so that the backend is not tightly coupled to a single result schema.

### Screening Status Synchronization

Screening call status can be manually refreshed from the recruiter interface.

Automatic polling was intentionally avoided for the current scope. Manual synchronization keeps the implementation simpler while still demonstrating the complete API integration.

Completed screening results are treated as final and are not overwritten by subsequent incomplete API responses.

---

## Architecture

```text
React / Vite Frontend
        |
        | REST API
        v
FastAPI Backend
        |
        +--------------------+
        |                    |
        v                    v
PostgreSQL / Neon        Hunar.AI API
                              |
                              v
                       Voice Screening Agent
```

### Frontend

- React
- Vite
- Axios
- React Router

The frontend provides the recruiter-facing workflow and communicates only with the FastAPI backend.

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pydantic
- HTTPX

The backend handles application logic, database persistence, and communication with Hunar.AI.

The Hunar API key is never exposed to the frontend.

### Database

- PostgreSQL
- Neon PostgreSQL for the deployed environment

Main tables:

```text
jobs
candidates
applications
screening_calls
```

### Deployment

- Frontend — Vercel
- Backend — Render
- Database — Neon PostgreSQL

---

## Data Model

### Candidate

Stores candidate-level information such as name, phone number, and email.

### Job

Stores job information together with the Hunar.AI agent assigned to that role.

### Application

Links a candidate to a job and tracks the status of the screening process.

This intermediate table was used instead of directly associating candidates with jobs because a candidate may apply to more than one position.

### ScreeningCall

Stores information related to a Hunar.AI screening call, including:

- Hunar call ID
- Request ID
- Call status
- Lifecycle status
- Structured screening result

The complete Hunar result is stored using a JSON column.

---

## Hunar.AI Integration

The Hunar.AI integration is handled only by the backend.

The application uses the API for:

- Retrieving available agents
- Creating screening calls
- Retrieving call information
- Synchronizing screening status and result data

An existing Hunar.AI screening agent was used instead of creating a new voice agent.

This was mainly a scope decision. The assignment application is responsible for integrating the screening workflow, while the screening conversation, questions, and evaluation logic remain the responsibility of the configured Hunar agent.

Agent prompts and detailed result schemas are not stored in the repository or exposed unnecessarily through the application.

---

## Design Decisions

### Existing Applicants Are Assumed

The application begins at the screening stage of the recruitment pipeline.

Candidate sourcing and outreach are not included in Problem 1 because those responsibilities are addressed separately in Problem 2.

Synthetic applicants are used to simulate candidate records that would normally already exist in a production recruitment system.

### Agent Configuration Belongs to the Job

Each job stores its Hunar agent ID and agent name.

This allows different roles to use different screening agents without hard-coding one global screening agent into the application.

### Agent-Agnostic Result Storage

Hunar screening results are stored as JSON.

A normalized schema containing every possible screening result field would make the database tightly dependent on the configuration of one agent.

JSON storage allows different Hunar agents to return different structured outputs while retaining the complete response.

### Human Review Is Retained

The application does not automatically reject candidates based on an AI-generated score or recommendation.

The screening output is presented to the recruiter for review.

### Manual Synchronization

Screening status is refreshed manually instead of using continuous frontend polling.

For the scope of the assignment, this reduced unnecessary API requests and kept synchronization behavior explicit.

A production implementation could instead use webhook-based event updates or controlled background polling.

---

## API Structure

Important application endpoints include:

```text
GET  /health

GET  /agents

POST /jobs
GET  /jobs
GET  /jobs/{job_id}/applications

POST /applications/{application_id}/screen
GET  /applications/{application_id}/screening

POST /screening-calls/{screening_call_id}/sync
```

Interactive API documentation is available through FastAPI Swagger:

```text
https://hunar-ai-assignment.onrender.com/docs
```

---

## Local Setup

### Backend

Create a Python virtual environment and install the dependencies:

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file:

```env
HUNAR_API_KEY=<your_hunar_api_key>
HUNAR_BASE_URL=https://api.voice.hunar.ai/external/v1
DATABASE_URL=<postgresql_connection_string>
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### Frontend

```bash
cd frontend
npm install
```

Create a frontend `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the application:

```bash
npm run dev
```

---

## Development Notes and Issues Encountered

A few integration issues were encountered while building the application.

### Hunar Call Scheduling

An initial screening call was successfully created through the API but remained in a scheduled/in-progress state without starting.

The call configuration showed that the organization had calling guardrails configured for approximately:

```text
08:00 – 21:00
Timezone: Asia/Kolkata
```

The test had been performed outside this calling window.

This helped distinguish a scheduling restriction from an API authentication or provisioning problem.

### `custom_data` Validation

The initial Swagger-generated test payload contained placeholder values inside `custom_data`.

Hunar returned a `422` response because custom variable values are expected to be strings.

The backend request schema was updated to:

```python
custom_data: dict[str, str]
```

### Upstream API Errors

Initially, an HTTP error returned by Hunar was converted into a generic `500 Internal Server Error` by the backend.

Explicit handling for HTTPX errors was added so that relevant upstream status codes and error details can be returned more accurately.


### SQLAlchemy Seed Scripts

When running standalone seed scripts, SQLAlchemy initially raised foreign-key metadata errors because referenced models had not been imported into the metadata context.

The required models were explicitly imported before running the seed operations.

### Screening Refresh

During development, refreshing a seeded completed screening attempted to synchronize against an earlier real Hunar call and replaced the locally stored result with an incomplete response.

Completed screening records are now treated as terminal, and existing results are not replaced when the upstream API returns a null result.

---

## Initial API Exploration

The repository contains a small `hunar_test/` directory.

This was used during the initial integration stage to understand the Hunar.AI API independently before incorporating the API calls into the FastAPI application.

The exploratory code was useful for verifying:

- API authentication
- Agent discovery
- Call creation
- Call-status responses
- Calling guardrails

It has intentionally been retained to show the integration process, but it is not part of the deployed application.

No API credentials are included in this directory or committed to the repository.

---

## Limitations and Possible Improvements

The current implementation is intentionally limited to the main hiring-assistant workflow required for the assignment.

Possible extensions include:

- Hunar webhook integration for asynchronous call updates
- Automatic background synchronization
- More detailed candidate profiles
- Authentication and recruiter accounts
- Pagination for larger applicant pools
- Search and filtering across applicants
- Additional job-management functionality
- Generic rendering of results from different Hunar agents
- Automated tests for backend endpoints and API integration

These were kept outside the current scope so that the implementation remained focused on the core Hunar.AI screening workflow.

---

## Repository Structure

```text
hunar-ai-assignment/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── requirements.txt
│   └── seed_*.py
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   └── services/
│   └── package.json
│
└── hunar_test/
    └── test_hunar.py
```

---

## Summary

The implementation demonstrates the main flow of integrating a Hunar.AI voice screening agent into a recruiter-facing hiring application.

The focus was kept on maintaining a clear separation between the recruiter interface, backend application logic, persistent recruitment data, and the external voice-agent system.

Production concerns such as authentication, webhooks, and automated synchronization have been left as possible extensions so that the submitted implementation remains focused on the requested screening workflow.
