# 🧠 Autonomous Financial Intelligence Platform

An enterprise-grade, AI-powered financial reconciliation, data processing, and fraud detection platform. This system automates the ingestion, parsing, normalization, and reconciliation of massive loan books and bank statement datasets using vectorized machine learning and natural language processing.

---

## 🏗️ System Architecture

The platform is designed as a secure, distributed microservices architecture consisting of a React-based frontend dashboard, a Django REST API backend, and a FastAPI AI matching engine.

```mermaid
graph TD
    User([Platform User]) -->|Accesses UI| Frontend[React / Vite UI]
    Frontend -->|Requests via Nginx Proxy| Gateway[Nginx Reverse Proxy]
    
    Gateway -->|API Calls :8000| Backend[Django REST Backend]
    Gateway -->|Inference Calls :8001| AIEngine[FastAPI AI Engine]
    
    Backend -->|Enqueue Job| Redis[(Redis Broker)]
    Redis -->|Process Async Tasks| Celery[Celery Workers]
    
    AIEngine -->|Extract Text Entities| NLP[SpaCy NLP Parser]
    AIEngine -->|Anomaly Detection| IF[Isolation Forest ML Model]
    AIEngine -->|Fuzzy Similarity| Fuzzy[RapidFuzz Matcher]
    
    Backend -->|Read/Write Data| DB[(PostgreSQL / SQLite)]
    Celery -->|Read/Write Records| DB
    
    Prometheus[Prometheus Monitoring] -.->|Scrape Metrics| Backend
    Prometheus -.->|Scrape Metrics| AIEngine
    Grafana[Grafana Dashboard] -->|Visualize Metrics| Prometheus
```

---

## 🌟 Key Features

*   **Vectorized AI Reconciliation Engine**: Performs 1-to-1, 1-to-Many, and Many-to-1 exact and fuzzy transaction matching across millions of records.
*   **NLP Narration Parsing**: Extracts entity tokens (UTR numbers, phone numbers, customer names, loan accounts) from raw bank narrations using custom SpaCy pipelines.
*   **Fuzzy Name Matching**: Integrates RapidFuzz Levenshtein token sorting to prevent transaction mismatches caused by typos or shortnames.
*   **Anomaly & Fraud Scanning**: Outlier detection powered by Scikit-Learn's `Isolation Forest` to tag transaction shortfalls, overpayments, or duplicate UTR numbers in real time.
*   **Role-Based Access Control (RBAC)**: Secure access roles (`SUPER_ADMIN`, `OPERATIONS_ADMIN`, `AUDITOR`, `ANALYST_USER`) managing the dashboard endpoints.
*   **Interactive Analytics Dashboard**: Beautiful charting built with Chart.js showing real-time match rates, pending exception volumes, and anomaly reports.
*   **Asynchronous Batch Pipeline**: High-throughput file parser executing validation, normalization, and bulk imports safely using Celery workers.

---

## 🛠️ Technology Stack

| Component | Tech Stack / Libraries | Role / Function |
| :--- | :--- | :--- |
| **Frontend** | React 18, Vite, TypeScript, Material UI (MUI), Redux Toolkit, Chart.js | Interactive Operations UI & Executive Dashboard |
| **Backend** | Django, Django REST Framework, SimpleJWT, Celery, PostgreSQL | Transaction management, business logic, RBAC, API gateway |
| **AI Engine** | FastAPI, Uvicorn, Pandas, NumPy, SpaCy, RapidFuzz, Scikit-Learn | Vectorized matching, NLP narration parsing, Isolation Forest anomaly scanner |
| **Database & Cache** | PostgreSQL, Redis, SQLite (for zero-config local runs) | Permanent ACID ledger, task broker, and live predictions store |
| **DevOps & Monitoring**| Docker, Docker Compose, Nginx, Prometheus, Grafana | Orchestration, reverse proxy, metrics scraping, and alert visualizers |

---

## 🚀 How to Run the Platform

You can run the entire platform either inside Docker containers using Docker Compose, or locally on your host machine.

### Method 1: Using Docker Compose (All Services)
This is the recommended approach for starting all microservices (Nginx proxy, DB, Redis, Backend, AI Engine, Frontend, Prometheus, and Grafana) simultaneously.

1. Ensure **Docker Desktop** is running.
2. Build and start the services in detached mode:
   ```bash
   docker compose up --build -d
   ```
3. Open your browser and navigate to:
   *   **Frontend Dashboard**: `http://localhost` (via Nginx proxy on Port 80)
   *   **Django Admin API**: `http://localhost/api/admin/` (or `http://localhost:8000/admin/`)
   *   **AI Engine Docs**: `http://localhost/ai/docs` (or `http://localhost:8001/docs`)
   *   **Grafana Monitoring**: `http://localhost:3000` (Default password is `admin`)

---

### Method 2: Running Locally (Zero-Config Development Run)
If you want to run the project locally without Docker, the Django server defaults to a local SQLite database and Celery works synchronously (`CELERY_TASK_ALWAYS_EAGER = True`).

#### 1. Setup Python Environment
Create a virtual environment and install dependencies for the backend and AI Engine:
```bash
# Create and activate virtual environment
python -m venv venv
.\venv\Scripts\activate   # On Windows (PowerShell)
source venv/bin/activate  # On macOS/Linux

# Upgrade pip and install all Python packages
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
pip install -r ai_engine/requirements.txt

# Download the English NLP model for SpaCy
python -m spacy download en_core_web_sm
```

#### 2. Run the Django Backend
From the root directory:
```bash
python backend/manage.py migrate
python backend/manage.py runserver 8000
```
*Accessible at `http://localhost:8000`*

#### 3. Run the FastAPI AI Engine
Open a new terminal, activate the `venv` and run the FastAPI server:
```bash
cd ai_engine
uvicorn api.main:app --host 127.0.0.1 --port 8001
```
*Accessible at `http://localhost:8001`*

#### 4. Run the React Frontend
Open a new terminal and start the Vite dev server:
```bash
cd frontend
npm install
npm run dev
```
*Accessible at `http://localhost:3000` (Vite dev server with built-in proxies for API endpoints)*

---

## 🔒 Security & Data Integrity

*   **Atomic Transactions**: Bulk transaction operations are wrapped in Django's `transaction.atomic()` database context to ensure failure-resilient inserts.
*   **File Hashing Validation**: Compares SHA256 hashes of incoming sheets before queuing them, rejecting duplicate statements immediately.
*   **Structured Logging**: Formatted JSON logging captures user actions, file import pipelines, and match logs under `backend/django.log` for auditable trails.
