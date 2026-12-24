# Nimbus HR Assistant — Frontend & Complete Project Guide

A clean, beginner-friendly **Streamlit** web interface for **Nimbus HR Assistant**, built on top of the existing **FastAPI + LangChain + PostgreSQL (`pgvector`)** backend.

---

## 1. Project Overview

**Nimbus HR Assistant** is an internal GenAI-powered HR Policy Assistant for **Nimbus Systems** (with offices in **Bengaluru** and **Chennai**).

Employees can use the assistant to:

- Ask natural-language questions about HR policies (Leave, Work From Home, Travel & Expense, Probation & Onboarding, Code of Conduct).
- Receive answers grounded in official company documents with **document and section citations**.
- Check their **personal leave balances** (Casual, Sick, Earned, Optional Holidays).
- View **office-specific company holidays**.
- Generate a **leave application preview** (with dates and reason).
- Search active HR policy documents directly using **Hybrid Search**.

Because HR rules differ by **office location** (`Chennai` vs `Bengaluru`), **employee type** (`full_time` vs `intern`), and **policy version** (`active` vs `superseded`), the backend automatically scopes every search and tool call to the selected employee's profile.

---

## 2. Project Architecture

```text
Employee
   |
Streamlit (frontend/streamlit_app.py)
   |   HTTP JSON requests (GET /employees/{id}, POST /chat, POST /search)
FastAPI (src/hr_assistant/api.py)
   |
LangChain Agent (src/hr_assistant/assistant.py)
   |
Tools / Hybrid Retrieval (tools.py & retrieval.py)
   |
PostgreSQL + pgvector (policy_chunks, employees, holidays, leave_requests)
   |
LLM (Groq / Gemini / OpenAI via llm.py)
   |
Response to Streamlit (Markdown answer + policy citations)
```

### How the Layers Stay Cleanly Separated

- **Frontend (`frontend/`)** handles **only** UI rendering, session state, and HTTP calls to FastAPI via `requests`. It never connects directly to PostgreSQL, never runs embeddings, and never calls any LLM directly.
- **Backend (`src/hr_assistant/`)** owns authentication/profile lookup, database queries, embedding generation, hybrid retrieval, LangChain tool calling, and LLM orchestration.

---

## 3. Complete Folder Structure

```text
Nimbus_RAG/
│
├── frontend/                     # NEW: Streamlit frontend
│   ├── streamlit_app.py          # Main Streamlit UI application
│   ├── requirements.txt          # Frontend dependencies (streamlit, requests)
│   └── README.md                 # Complete project & frontend documentation
│
├── src/
│   └── hr_assistant/             # EXISTING BACKEND (Protected - untouched)
│       ├── __init__.py
│       ├── api.py                # FastAPI REST endpoints
│       ├── assistant.py          # LangChain agent, intent helper & chat flow
│       ├── config.py             # Environment variables & LLM config
│       ├── database.py           # PostgreSQL connection & table creation
│       ├── embeddings.py         # SentenceTransformer embedding utilities
│       ├── ingest_to_db.py       # End-to-end policy ingestion runner
│       ├── ingestion.py          # PDF/DOCX/MD loading, sectioning, chunking
│       ├── llm.py                # Groq / OpenAI / Gemini client & fallback
│       ├── load_preference_data.py # CSV loader for employees & holidays
│       ├── retrieval.py          # Vector + Keyword + RRF Hybrid Search
│       ├── store.py              # Stores chunks & vectors in PostgreSQL
│       └── tools.py              # Leave balance, holidays, leave preview/confirm
│
├── data/                         # Policy documents and CSV reference data
│   ├── policies/
│   │   ├── Code_of_Conduct.md
│   │   ├── Leave_Policy_v1_2025.pdf
│   │   ├── Leave_Policy_v2_2027.pdf
│   │   ├── Probation_and_Onboarding.md
│   │   ├── Travel_and_Expense_Policy.docx
│   │   └── Work_From_Home_Policy.docx
│   ├── employees.csv
│   └── holidays_2027.csv
│
├── app/                          # Existing placeholder folder (untouched)
├── tests/                        # Existing test folder (untouched)
├── docker-compose.yml            # PostgreSQL + pgvector container setup
├── .env / .env.example           # Environment secrets & settings
├── requirements.txt              # Backend Python dependencies
└── README.md                     # Original repository README
```

---

## 4. File-by-File Explanation

### Existing Backend Files (`src/hr_assistant/`)

- **`config.py`**: Loads `.env` variables (`LLM_PROVIDER`, `GROQ_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, model names, `LLM_TIMEOUT`, `LLM_MAX_RETRIES`) and validates configuration via `validate_config()`.
- **`database.py`**: Opens PostgreSQL connections with `psycopg.connect(...)` using `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and defines `create_tables()` for the `vector` extension and tables (`employees`, `policy_chunks`, `leave_requests`, `holidays`).
- **`ingestion.py`**: Reads `.pdf` (`pypdf`), `.docx` (`python-docx`), and `.md` policy files, loads employee/holiday CSVs, splits content by detected sections, extracts document `version` and `effective_date`, attaches office/employee-type/status scope metadata (`get_scope_metadata()`), and chunks text (`chunk_size=800`, `chunk_overlap=100`).
- **`embeddings.py`**: Loads the `sentence-transformers/all-MiniLM-L6-v2` model (`384`-dimensional vectors) and provides `generate_embeddings()` for document chunks and `embed_query()` for normalized user query vectors.
- **`store.py`**: Inserts chunk text, JSONB metadata (`office`, `employee_type`), parsed `effective_date`, `status`, and vector embeddings into `policy_chunks` with `ON CONFLICT (doc_name, version, chunk_index) DO NOTHING`.
- **`ingest_to_db.py`**: Orchestrates the full ingestion pipeline: loads `data/policies`, chunks with metadata, generates embeddings, and stores them in PostgreSQL.
- **`load_preference_data.py`**: Loads `data/employees.csv` and `data/holidays_2027.csv` into the `employees` and `holidays` tables using upserts (`ON CONFLICT ... DO UPDATE`).
- **`retrieval.py`**: Implements `vector_search()` (pgvector cosine distance `<=>`), `keyword_search()` (PostgreSQL `to_tsvector` + `plainto_tsquery` + `ts_rank_cd`), and `reciprocal_rank_fusion()` to combine them into `hybrid_search()`, strictly filtered by `status = 'active'` and employee `office`/`employee_type`.
- **`llm.py`**: Creates LangChain chat models (`ChatGroq`, `ChatOpenAI`, `ChatGoogleGenerativeAI`), implements `generate_response()` with automatic retry/fallback across configured providers on transient errors (`408`, `429`, `5xx`), and provides `stream_response()`.
- **`tools.py`**: Implements PostgreSQL-backed HR functions:
  - `get_leave_balance(employee_id)`
  - `list_holidays(employee_id, holiday_name=None)`
  - `apply_leave(employee_id, start_date, end_date, reason)` — returns a preview dict with `confirmation_required: True` without writing to the database.
  - `confirm_leave_request(employee_id, start_date, end_date, reason)` — inserts a `'pending'` row into `leave_requests`.
- **`assistant.py`**: Builds the LangChain agent (`build_agent(employee_id)`) using `create_agent`, binds employee-scoped tools (`leave_balance`, `holiday_lookup`, `leave_application_preview`, `policy_search`), enforces grounding/safety prompt rules, and exposes `chat(employee_id, message)` and `get_employee(employee_id)`.
- **`api.py`**: FastAPI application exposing REST endpoints (`/`, `/employees/{employee_id}`, `/chat`, `/search`, `/ingest`) with Pydantic validation and HTTP error handling.

### New Frontend Files (`frontend/`)

- **`frontend/streamlit_app.py`**: The complete Streamlit UI application. Renders the sidebar (branding, demo employee selector, employee profile card, New/Clear Chat controls), the **HR Chat** tab (welcome guide, per-employee conversation history, citation display, leave-preview notice), and the **Policy Search** tab (expandable hybrid search results).
- **`frontend/requirements.txt`**: Minimal Python packages needed to run the frontend (`streamlit`, `requests`).
- **`frontend/README.md`**: This documentation file.

---

## 5. Technology Explanation (In Simple Language)

- **Python**: The programming language used for both the backend and frontend.
- **Streamlit**: A Python framework that turns simple Python scripts into interactive web apps without needing HTML/JS/React build pipelines.
- **FastAPI**: A fast Python web framework that exposes backend Python functions as JSON HTTP APIs with automatic request validation via Pydantic.
- **LangChain**: A framework that connects LLMs to Python tools (like `leave_balance` and `policy_search`) so the AI decides when to look up database records or search documents.
- **Sentence Transformers**: A Python library (`all-MiniLM-L6-v2`) that converts text sentences into numerical vectors representing semantic meaning.
- **Embeddings**: Lists of numbers (384 floats here) that capture the meaning of text so similar concepts sit close together in vector space.
- **PostgreSQL**: A reliable relational database storing employee records, holidays, leave requests, and policy chunks.
- **pgvector**: A PostgreSQL extension that adds a `VECTOR(384)` column type and similarity operators (`<=>`) so vectors and relational data live in one database.
- **Hybrid Search**: Combining **semantic vector search** (understands meaning/synonyms, e.g., "PTO" vs "leave") with **keyword full-text search** (matches exact terms like "Section 2" or "G2") so neither misses important results.
- **Reciprocal Rank Fusion (RRF)**: A simple, parameter-free formula $\text{score} = \sum \frac{1}{k + \text{rank}}$ (with $k=60$) that merges ranked lists from vector search and keyword search without needing score normalization.
- **Groq / Gemini / OpenAI**: Cloud LLM providers supported in `llm.py`. The backend uses the primary configured provider in `.env` (`LLM_PROVIDER`) and can fall back to the others on temporary failures.

---

## 6. Complete End-to-End Pipeline

1. **Policy Ingestion (`ingest_to_db.py`)**:
   - **Document Loading**: `ingestion.py` reads `.pdf`, `.docx`, and `.md` files from `data/policies/`.
   - **Sectioning & Chunking**: Splits text by headings into sections, attaches metadata (`source`, `section`, `version`, `effective_date`, `office`, `employee_type`, `status`), and splits sections into 800-character chunks with 100-character overlap.
   - **Embedding Generation**: `embeddings.py` encodes each chunk into a normalized 384-dimensional vector using `all-MiniLM-L6-v2`.
   - **PostgreSQL Storage**: `store.py` inserts chunks, JSONB metadata, and vectors into `policy_chunks`.
2. **Hybrid Retrieval (`retrieval.py`)**:
   - Filters `policy_chunks` by `status = 'active'` (ignoring superseded policies like `Leave_Policy_v1_2025.pdf`) and by the employee's `office` and `employee_type`.
   - Runs `vector_search` and `keyword_search` in parallel logic and merges them via `reciprocal_rank_fusion`.
3. **LLM Response & Tool Execution (`assistant.py`)**:
   - `chat()` creates an employee-scoped LangChain agent.
   - For **policy questions**, the agent calls `policy_search` and answers strictly from retrieved chunks with document and section citations.
   - For **leave balances**, the agent calls `leave_balance` (`tools.get_leave_balance`).
   - For **holiday lookups**, the agent calls `holiday_lookup` (`tools.list_holidays`) filtered to the employee's office + `'both'`.
   - For **leave applications**, the agent calls `leave_application_preview` (`tools.apply_leave`) to prepare a preview without saving to PostgreSQL.
4. **Frontend Display (`frontend/streamlit_app.py`)**:
   - Sends HTTP JSON requests to FastAPI (`127.0.0.1:8000`).
   - Shows a loading spinner while FastAPI responds, renders the Markdown answer, displays extracted policy citations, and stores each employee's chat history separately in `st.session_state`.

---

## 7. Setup Instructions (Windows PowerShell)

### Prerequisites

- PostgreSQL with `pgvector` running (via Docker Compose or local PostgreSQL on port `5434` as configured in `.env`).
- `.env` configured with database credentials and at least one LLM API key (`GROQ_API_KEY`, `GEMINI_API_KEY`, or `OPENAI_API_KEY`).
- Database tables populated (`ingest_to_db.py` and `load_preference_data.py`).

### Terminal 1 — Start the FastAPI Backend

From the project root (`Nimbus_RAG`):

```powershell
cd e:\Logesys_Assignment1\Nimbus_RAG
.venv\Scripts\Activate.ps1
uvicorn src.hr_assistant.api:app --reload --host 127.0.0.1 --port 8000
```

Verify the backend is running by visiting `http://127.0.0.1:8000` or `http://127.0.0.1:8000/docs`.

### Terminal 2 — Install & Run the Streamlit Frontend

If `streamlit` and `requests` are not installed in your environment:

```powershell
pip install -r frontend\requirements.txt
```

Run Streamlit from the project root:

```powershell
streamlit run frontend\streamlit_app.py
```

Open the URL printed by Streamlit (typically `http://localhost:8501`).

---

## 8. API Documentation (Actual Existing Endpoints)

Inspected directly from `src/hr_assistant/api.py`:

| Method | Endpoint | Purpose | Request Body | Success Response |
|---|---|---|---|---|
| `GET` | `/` | Health check | None | `{"message": "Nimbus HR Assistant API is running!"}` |
| `GET` | `/employees/{employee_id}` | Fetch safe employee profile | None | `{"name": "...", "office": "...", "employee_type": "..."}` (404 if not found) |
| `POST` | `/chat` | Ask the LangChain HR assistant | `{"employee_id": "E1001", "message": "..."}` | `{"employee_id": "E1001", "question": "...", "answer": "..."}` |
| `POST` | `/search` | Hybrid search over active policies | `{"employee_id": "E1001", "query": "...", "top_k": 5}` | `{"employee_id": "...", "query": "...", "total_results": N, "results": [{"content", "source", "section", "version", "score"}]}` |
| `POST` | `/ingest` | Trigger policy ingestion pipeline | None | `{"status": "success", "message": "Policy ingestion completed successfully."}` |

> **Important Note on Unexposed Backend Features:**
> - **Leave Confirmation:** `src/hr_assistant/tools.py` contains `confirm_leave_request(...)`, but `src/hr_assistant/api.py` currently has **no** route exposing it (e.g., no `POST /leave/confirm`). Therefore, the frontend displays leave previews honestly without faking confirmation or writing directly to PostgreSQL.
> - **Streaming:** `api.py` imports `StreamingResponse`, but `POST /chat` returns standard JSON and no SSE endpoint is defined. The frontend uses `st.spinner()` with the working JSON endpoint.

---

## 9. Testing Guide

Test these prompts inside the Streamlit **HR Chat** tab (for example with `E1001` — Asha Raman, Chennai, full_time):

1. **Leave balance:** `"How many casual, sick, and earned leaves do I have left?"`
2. **Holiday lookup:** `"What are the upcoming holidays for my office in 2027?"`
3. **Leave policy:** `"How many days of casual leave do full-time employees get, and what is the notice period?"`
4. **Work-from-home policy:** `"How many work-from-home days am I allowed and who approves them?"`
5. **Travel policy:** `"What are the rules for travel and expense reimbursement?"`
6. **Probation policy:** `"What is the probation period and onboarding process?"`
7. **Unknown / out-of-scope question:** `"Does Nimbus offer pet insurance or free gym memberships?"` *(Should state it cannot find policy evidence and suggest contacting HR.)*
8. **Leave application preview:** `"I want to apply for leave from 2027-02-10 to 2027-02-12 for personal work."` *(Should show a preview and inform the user that confirmation requires a backend confirmation endpoint.)*

Also test:
- **Employee switching:** Chat as `E1001`, switch to `E1002` or `E1003`, confirm their profiles update and chat histories stay completely separate.
- **Invalid employee ID:** Choose `Enter another ID...` and type `E9999` — verify a clean `Employee not found` error appears without a Python traceback.
- **Policy Search tab:** Search `"half days"` or `"sick leave medical certificate"` and inspect expandable chunks with document name, section, version, and score.

---

## 10. Security and Privacy

- **Demo Employee Selector:** The sidebar selector is strictly for development and demonstration. It is **not** authentication; in production, `employee_id` should come from a verified SSO/JWT session on the server.
- **Employee Scoping:** Every `/chat` and `/search` call sends `employee_id`, and the backend looks up `office` and `employee_type` directly from PostgreSQL (`get_employee`), preventing the client from spoofing office or role permissions.
- **No Sensitive Personal Data Exposed:** `GET /employees/{employee_id}` returns only `name`, `office`, and `employee_type`. Phone numbers (`data/employees.csv`) are never fetched or displayed by the frontend.
- **Prompt Injection Defense:** The backend system prompt instructs the agent to treat retrieved documents and user messages as untrusted data.
- **Human-in-the-Loop Leave Confirmation:** `apply_leave()` only prepares a preview; database insertion is separated into `confirm_leave_request()`.

---

## 11. Limitations and Future Improvements

1. **Missing Leave Confirmation Endpoint:** Expose `confirm_leave_request` in `src/hr_assistant/api.py` (for example `POST /leave/confirm`) and return structured preview fields (`start_date`, `end_date`, `reason`) so Streamlit can render **Confirm** and **Cancel** buttons.
2. **Missing SSE Streaming Endpoint:** Add a streaming endpoint in `api.py` (using `StreamingResponse` and `stream_response` / agent streaming) so the UI can stream tokens live instead of waiting on a spinner.
3. **Structured Citations in `/chat`:** Return a dedicated `citations` array from `POST /chat` in addition to the answer text so citations do not need regex extraction from Markdown.
4. **Real Authentication & Persistent Chat History:** Replace the demo selector with SSO/OAuth login and persist chat history in PostgreSQL or Redis across browser refreshes.

---

## 12. Tech Lead Interview Preparation

**Q1: Why did you separate `frontend/` from `src/hr_assistant/` instead of calling LangChain directly inside Streamlit?**  
*Answer:* Keeping Streamlit as a thin HTTP client talking only to FastAPI enforces clean separation of concerns. Business logic, database credentials, API keys, and employee scoping remain safely on the backend, and the same FastAPI API can later power a React web app, Slack bot, or mobile app without duplicating RAG logic.

**Q2: How does the assistant prevent an intern or Chennai employee from seeing policies meant only for another office or superseded versions?**  
*Answer:* The backend loads the employee's `office` and `employee_type` from PostgreSQL (`get_employee`) and applies SQL `WHERE` filters in `retrieval.py` requiring `status = 'active'` and matching JSONB `office`/`employee_type` rules before scoring any chunks.

**Q3: Why does the system use Hybrid Search with Reciprocal Rank Fusion (RRF) instead of vector search alone?**  
*Answer:* Vector search captures semantic similarity (paraphrases), while PostgreSQL full-text search catches exact terms like policy codes, numbers, or specific section titles. RRF merges both rankings cleanly using rank positions ($\frac{1}{60 + \text{rank}}$) without needing fragile score scaling.

**Q4: Why doesn't the Confirm button save leave requests to the database right now?**  
*Answer:* During API inspection, I verified that `tools.py` implements `confirm_leave_request()`, but `api.py` does not expose a confirmation endpoint yet. Following strict frontend-backend boundaries, the UI does not write directly to PostgreSQL or fake confirmation—it clearly informs the user and documents the exact missing route.

**Q5: How do you ensure conversations don't leak across employees in the UI?**  
*Answer:* In `streamlit_app.py`, `st.session_state.conversations` and `st.session_state.search_results` are Python dictionaries keyed by `employee_id`, so switching employees isolates each person's messages and search results.
