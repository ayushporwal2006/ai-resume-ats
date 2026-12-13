# ATS Resume Scorer

A web app that scores how well a resume matches a job description and returns actionable feedback. Built with FastAPI + Streamlit, using spaCy and Sentence Transformers for NLP and the Groq API for LLM-generated suggestions.

## What it does

1. Upload a resume (PDF / DOC / DOCX) and paste a job description.
2. The backend parses the resume, extracts skills and experience, and compares them to the JD using semantic similarity.
3. You get an ATS score, a breakdown by category (formatting, keywords, content, skill validation, ATS compatibility), and LLM-written suggestions for what to improve.
4. Past analyses are saved to your account so you can revisit them.

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI (Python)
- **NLP:** spaCy (`en_core_web_md`), Sentence Transformers (`all-MiniLM-L6-v2`)
- **LLM:** Groq API (OpenAI GPT-OSS 20B)
- **Auth + Database:** Supabase (email/password and Google OAuth)
- **PDF report export:** WeasyPrint + Jinja2

## Project structure

```
ATS_SCORER/
├── backend/              FastAPI app, NLP services, API routes
├── frontend/             Streamlit app, views, components
├── jupyter notebooks/    Research and dataset prep (not used at runtime)
├── ml model/             Exported ML artifacts
├── requirements.txt      Combined backend + frontend dependencies
├── .env.example          Template for environment variables
└── supabase/schema.sql   Supabase analyses table
```

## Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd ATS_SCORER
python -m venv venv
source venv/bin/activate         # Windows PowerShell: .\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

On Windows, `requirements.txt` installs `python-magic-bin` with its bundled libmagic library. The parser also recognizes PDF, DOC, and DOCX signatures when libmagic is unavailable, and PDF text extraction falls back from pdfplumber to PyPDF2.

PDF reports use WeasyPrint when its native libraries are available; on Windows, ReportLab provides a fallback renderer without GTK dependencies.

WeasyPrint needs system libraries on Linux:

```bash
# Fedora
sudo dnf install -y cairo pango gdk-pixbuf2 libffi

# Debian / Ubuntu
sudo apt install -y libcairo2 libpango-1.0-0 libpangoft2-1.0-0 libffi-dev
```

### 3. Configure environment variables

Create a Supabase project, then copy the template and fill in the project values:

```bash
Copy-Item .env.example .env   # Windows PowerShell
# Or: cp .env.example .env    # macOS / Linux
```

In Supabase, open **Project Settings → API** to find the project URL, anon key, and service-role key. Set:

- `SUPABASE_URL`: the Project URL.
- `SUPABASE_ANON_KEY`: the anon/public key.
- `SUPABASE_KEY`: the service-role key. This is a secret; keep it only in the backend `.env` and never expose it in the frontend or commit it.
- `GROQ_API_KEY`: optional; get one from [console.groq.com](https://console.groq.com).

In the Supabase **SQL Editor**, run [`supabase/schema.sql`](./supabase/schema.sql) to create the table used for analysis history. The backend verifies Supabase access tokens using the project's JWKS endpoint; `SUPABASE_JWT_SECRET` is only needed for projects using HS256 JWT signing.

Email/password auth is enabled by default. Configure Google OAuth in Supabase if you want Google sign-in.

### Deploying the backend to Render

The local `.env` file is ignored by Git and is not copied to Render. In the
Render dashboard, open the `ai-resume-ats-api` service and set these
environment variables:

- `SUPABASE_URL`: your Supabase Project URL. This is required for the backend
  to verify access tokens using Supabase's JWKS endpoint.
- `SUPABASE_KEY`: the service-role key, required for analysis history.
- `SUPABASE_ANON_KEY`: the anon/public key.
- `SUPABASE_JWT_SECRET`: only needed if your Supabase project signs tokens with
  HS256; newer asymmetric signing keys are verified using `SUPABASE_URL`.
- `GROQ_API_KEY`: optional.

Save the variables and redeploy the service. If an authenticated request returns
`Auth not configured on the server`, check that `SUPABASE_URL` is set on the
backend service (or `SUPABASE_JWT_SECRET` for HS256 tokens). Do not commit these
values to the repository.

### 4. Run the backend

From the project root:

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```

The API is now at `http://127.0.0.1:8001`. Port 8000 is already occupied on
this machine. Set `BACKEND_URL=http://127.0.0.1:8001` in `.env` to override the
Streamlit frontend's default backend URL.

### 5. Run the frontend

In a new terminal (with the venv activated):

```bash
python -m streamlit run frontend/streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

The app opens at `http://localhost:8501`.

## MLOps evaluation

The integrated `mlops_agent/` package evaluates the ATS ranking model against
`mlops_agent/evaluation/test_dataset.csv`. Open the **MLOps** page in Streamlit
and select **Inspect pipeline** to run the Pipeline Inspector Agent or
**Run evaluation** to evaluate model ranking metrics.

Evaluation metrics are logged to a local SQLite-backed MLflow store by default.
Set the MLOps variables in `.env` as needed:

```dotenv
MLFLOW_TRACKING_URI=sqlite:///mlflow.db
MLFLOW_EXPERIMENT_NAME=AI-Resume-ATS-MLOps
GROQ_API_KEY=
```

To use a remote MLflow server instead, set `MLFLOW_TRACKING_URI` to its URL and
ensure that server is reachable before running evaluation.
