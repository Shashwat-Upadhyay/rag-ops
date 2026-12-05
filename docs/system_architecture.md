# RAGOps: System Architecture Specification

![RAGOps System Architecture](/C:/Users/shash/.gemini/antigravity/brain/af832997-2dd4-4fc9-ad6c-a6fe9de34b89/ragops_system_architecture_1794935867919.jpg)

*Diagram saved locally in the project repository at [`docs/system_architecture.jpg`](file:///d:/My_Projects/rag-ops/docs/system_architecture.jpg).*

---

## 1. High-Level Architectural Overview

**RAGOps** is a production-grade, observable Retrieval-Augmented Generation (RAG) system engineered for enterprise operational support. It enforces end-to-end MLOps disciplines across the data lifecycle, candidate experimentation, automated quality gates, real-time telemetry, and closed-loop continuous retraining.

The system is organized into **five core structural tiers**:

```mermaid
flowchart TD
    subgraph S1["1. Data Governance & Versioning"]
        Raw["Raw Policy Documents\n(data/raw/)"] --> Reg["Data Registry & Hasher\n(SHA-256 / registry.json)"]
        Reg --> DVC["DVC Pipeline Tracking\n(dvc.yaml)"]
    end

    subgraph S2["2. Feature & Processing Pipeline"]
        DVC --> Ingest["1. Ingestion Engine\n(docs_raw.json)"]
        Ingest --> Validate["2. Quality Validation\n(word count >= 20, deduplication)"]
        Validate --> Clean["3. Normalization\n(strip control chars, whitespace)"]
        Clean --> Chunk["4. Candidate Chunking\n(sliding word window + overlap)"]
    end

    subgraph S3["3. Experimentation & Model Registry"]
        Chunk --> Train["5. Fit Retrievers\n(TF-IDF, Dense BGE, Hybrid)"]
        Train --> Eval["6. Offline Benchmark\n(eval_set.json / Hit Rate, MRR, Rec)"]
        Eval --> MLflow["MLflow Tracking Server\n(mlflow.db)"]
        Eval --> Gate{"7. Quality Gate\nHit Rate >= 75%\nDecision Acc >= 70%"}
        Gate -- Passed --> Promote["Promote to 'production'\n(data/index/ & MLflow Registry)"]
        Gate -- Failed --> Reject["Reject Candidate\n(Retain current index)"]
    end

    subgraph S4["4. Serving & Experience Layer"]
        Promote --> API["FastAPI Backend\n(:8000 /ask, /explain, /feedback)"]
        API --> Gemini["Google Gemini 2.5 Flash\n(Grounded synthesis & citations)"]
        API --> LIME["LIME Explainer\n(Token attribution /explain)"]
        API --> UI_Emp["Streamlit Employee Assistant\n(:8501 / chat & citations)"]
        UI_HR["Streamlit HR Portal\n(:8501 / document ingest)"] -->|X-HR-Token| API
    end

    subgraph S5["5. Observability & Automated Retraining Loop"]
        API --> Prom["Prometheus Metrics\n(:9090 / latency, scores, groundedness)"]
        Prom --> Grafana["Grafana Dashboards\n(:3000 / visual telemetry)"]
        API --> Log["Query Log\n(data/logs/queries.jsonl)"]
        Log --> Drift["Drift Engine (monitoring/drift.py)\nScore drop > 30% or Refusal > 25%"]
        Drift -- "Drift Detected" --> Airflow["Apache Airflow DAG\n(ragops_drift -> ragops_pipeline)"]
        Airflow --> Ingest
    end
```

---

## 2. Deep Dive by Architectural Tier

### Tier 1: Data Governance & Versioning
- **Raw Document Lake (`data/raw/`)**: Stores source documentation in `.md`, `.txt`, and `.pdf` formats.
- **Cryptographic Registry (`data/registry.json`)**: Every document ingested is hashed via **SHA-256**. The registry maintains immutable records of document modification times, active version numbers, and hash states, ensuring reproducible tracking.
- **Data Version Control (DVC)**: Tracks data artifacts and pipeline execution states via `dvc.yaml` and `dvc.lock`, tightly coupled with Git for code and prompt version control (`configs/prompts.yaml`).

### Tier 2: Validated Feature Pipeline
- **Ingestion (`src/ragops/pipeline.py:ingest`)**: Automatically parses documents, extracts raw UTF-8 text, and updates the registry catalog.
- **Validation Stage (`validate`)**: Enforces document integrity by checking minimum word count ($\ge 20$ words) and flagging identical content hashes.
- **Preprocessing (`preprocess`)**: Strips non-printable ASCII and unicode control sequences, regularizes spacing, and removes redundant newlines.
- **Dynamic Chunking (`feature_engineering`)**: Produces chunked representations tailored to each experimental candidate (e.g., 60-word chunks for TF-IDF, 50-word chunks for Dense and Hybrid).

### Tier 3: Experimentation & Model Registry
- **Multi-Candidate Training**:
  - `baseline_tfidf`: Scikit-Learn `TfidfVectorizer` (unigrams + bigrams, sublinear TF).
  - `dense_bge`: FastEmbed embedding transformer (`BAAI/bge-small-en-v1.5`) with cosine similarity.
  - `hybrid`: Convex ensemble combining normalized lexical and dense semantic scores ($0.5 \cdot \text{TFIDF} + 0.5 \cdot \text{Dense}$).
- **Offline Evaluation (`data/eval/eval_set.json`)**: Benchmarks candidates against in-scope policy questions and out-of-scope adversarial prompts. Computes **Hit Rate**, **MRR**, **Context Recall**, and **Decision Accuracy**.
- **Automated Quality Gate**: Candidates must satisfy:
  $$\text{Hit Rate} \ge 0.75 \quad \land \quad \text{Decision Accuracy} \ge 0.70$$
- **MLflow Model Registry**: Runs, parameters, and evaluation metrics are persisted to `mlflow.db`. The top-performing qualifying candidate is promoted with the `production` alias to `data/index/`.

### Tier 4: Production Serving & Application Layer
- **FastAPI Core (`api/main.py`)**: Asynchronous, schema-validated endpoints:
  - `POST /ask`: Queries the active index, injects cited context into prompt templates, invokes Google Gemini 2.5 Flash (or extractive fallback), and computes answer groundedness.
  - `POST /explain`: Invokes a local surrogate model via **LIME** to return token-level importance scores explaining why specific text chunks were retrieved.
  - `POST /feedback`: Ingests binary user satisfaction ratings (`helpful: true/false`).
  - `POST /admin/upload`: Secured by `X-HR-Token` for dynamic document onboarding and pipeline rebuilds.
- **User Experience (Streamlit)**:
  - **Employee Assistant (`frontend/Employee_Assistant.py`)**: Conversational interface with citation badges, collapsible source passages, and transparent LIME explainability.
  - **HR & Ops Nexus (`frontend/pages/HR_Portal.py`)**: Document management dashboard, version audit table, and one-click retraining triggers.

### Tier 5: Closed-Loop Telemetry & Automated Retraining
- **Prometheus & Grafana**:
  - Scrapes metrics: `ragops_requests_total`, `ragops_request_duration_seconds`, `ragops_answers_total`, `ragops_top_retrieval_score`, `ragops_groundedness_score`, and `ragops_drift_detected`.
  - Visualized via real-time Grafana dashboard (`monitoring/grafana/`).
- **Drift Detection Engine (`monitoring/drift.py`)**:
  - Continuously monitors an anonymized sliding query log (`data/logs/queries.jsonl`).
  - Alerts when the mean top retrieval score drops by $> 30\%$ or when unanswered queries spike by $> 25\%$ compared to reference baselines.
- **Airflow Retraining Loop (`airflow/dags/ragops_dag.py`)**:
  - `ragops_drift` checks for drift hourly.
  - When drift is flagged, it automatically triggers `ragops_pipeline` to re-ingest updated documentation, benchmark candidate models, enforce quality gates, and hot-reload the production service.
