# Nimbus HR Policy Assistant

An AI-powered HR Policy Assistant built using Python, LangChain, FastAPI, PostgreSQL, pgvector and Streamlit.

The application helps employees access HR policies, check leave balances, view office holidays and submit leave requests through a conversational interface.

The system uses Retrieval-Augmented Generation (RAG) to generate answers grounded in official HR policy documents, with document-level citations to improve transparency and reliability.

## Project Overview

Nimbus Systems is a software company with offices in Bengaluru and Chennai. Its HR policies are distributed across multiple documents and vary depending on office location, employee type and policy version.

The goal of this project is to build an intelligent assistant that retrieves relevant HR information and provides accurate, context-aware responses.

### Key Objectives

- Answer employee questions using official HR policy documents.
- Retrieve relevant information using hybrid search.
- Generate answers with document and section citations.
- Check employee-specific leave balances.
- Display office-wise holidays.
- Allow employees to submit leave applications with explicit confirmation.
- Prevent unsupported answers and unauthorized employee data access.

## Architecture

The project is divided into four major development parts.

### Part 1: Data Ingestion and Preprocessing

- Load PDF, DOCX and Markdown policy documents.
- Extract and preprocess document text.
- Split documents into manageable chunks.
- Attach metadata such as document name, section, office, employee type, version and effective date.

### Part 2: PostgreSQL, pgvector and Retrieval

- Store policy chunks and embeddings in PostgreSQL.
- Use pgvector for semantic similarity search.
- Implement PostgreSQL full-text search.
- Combine keyword and vector search using Reciprocal Rank Fusion (RRF).
- Apply office, employee-type and policy-version filters.

### Part 3: Gen AI Assistant and FastAPI

- Integrate an LLM using a configurable provider client.
- Implement structured intent classification.
- Build the assistant using LangChain.
- Implement HR tools for leave balances, holidays and leave applications.
- Generate grounded responses with citations.
- Expose functionality through FastAPI.
- Support token streaming using Server-Sent Events (SSE).

### Part 4: Streamlit, Testing and Evaluation

- Build an interactive employee chat interface.
- Display streamed responses and citations.
- Add confirmation and cancellation for leave applications.
- Write automated tests using pytest.
- Evaluate retrieval using Recall@5 and Mean Reciprocal Rank (MRR).
- Document the results and limitations.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core development language |
| LangChain | LLM integration and tool calling |
| FastAPI | Backend API |
| Streamlit | Frontend application |
| PostgreSQL | Relational database |
| pgvector | Vector storage and similarity search |
| Embedding Model | Text vector generation |
| LLM Provider | Natural language understanding and generation |
| Pydantic | Data validation and structured output |
| pytest | Automated testing |
| Git and GitHub | Version control and collaboration |

## Project Structure

```text
Nimbus_RAG/
│
├── data/
│   ├── policies/
│   ├── employees.csv
│   └── holidays_2027.csv
│
├── src/
│   └── hr_assistant/
│       ├── __init__.py
│       ├── config.py
│       ├── ingestion.py
│       ├── database.py
│       ├── retrieval.py
│       ├── llm.py
│       ├── assistant.py
│       ├── tools.py
│       └── api.py
│
├── app/
│   └── streamlit_app.py
│
├── tests/
├── eval/
├── screenshots/
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
├── CONTRIBUTIONS.md
└── retrieval.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd Nimbus_RAG
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the provided example:

```powershell
Copy-Item .env.example .env
```

Add the required database and LLM provider configuration to `.env`.

Never commit real API keys or database passwords.

### 5. Run the application

Application startup commands will be documented here as the backend and frontend are implemented.

## Project Safety and Reliability

The application is designed with the following principles:

- **Grounded responses:** Answers must be based on retrieved policy documents or validated tool results.
- **No hallucinated policies:** When evidence is unavailable, the assistant must acknowledge the limitation and suggest contacting HR.
- **Employee isolation:** Employees can only access their own records.
- **Policy versioning:** Superseded policy documents must not be used as current policy evidence.
- **Human confirmation:** Leave applications require employee confirmation before being saved.
- **Prompt injection protection:** User messages and retrieved documents are treated as untrusted input.
- **Reliable LLM integration:** Model calls include timeout, retry and fallback handling.
- **Privacy-aware logging:** Sensitive personal information must not appear in logs.

## Testing and Evaluation

The project will include automated tests for ingestion, retrieval, assistant behaviour and HR tools.

Retrieval performance will be evaluated using at least 20 labelled questions.

The following approaches will be compared:

1. Keyword search
2. Vector search
3. Hybrid search

Evaluation metrics:

- Recall@5
- Mean Reciprocal Rank (MRR)

Results and observations will be documented in `retrieval.md`.

## Development Roadmap

| Part | Status |
|---|---|
| Part 1: Data ingestion | Planned |
| Part 2: PostgreSQL and retrieval | Planned |
| Part 3: Gen AI assistant and API | Planned |
| Part 4: Streamlit and evaluation | Planned |

## Documentation

- `README.md` – Project overview and setup instructions.
- `CONTRIBUTIONS.md` – Development responsibilities and Git history.
- `retrieval.md` – Retrieval evaluation and performance comparison.

## Learning Objective

This project is developed as a hands-on Gen AI Engineering assignment.

The focus is on understanding the complete workflow, from document ingestion and embeddings to RAG, LLM integration, tool calling, backend APIs and frontend integration.

The implementation prioritizes simplicity, readability, modularity and a clear understanding of every component.

---

**Project:** Nimbus HR Policy Assistant  
**Category:** Generative AI / RAG  
**Development:** Python-based end-to-end application