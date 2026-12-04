<p align="center">
  <img src="./netshield_banner.png" alt="NetShield AI NIDS Banner" width="100%" />
</p>

<div align="center">

# 🛡️ NetShield: AI-Powered Network Intrusion Detection System

### High-Throughput Defensive Security Telemetry & Real-Time Cyber Attack Classification

> *Zero-Leakage ML Pipeline + High-Throughput FastAPI Microservice + Modern React SOC Dashboard*

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.128.8-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/React-18.3+-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React" />
  <img src="https://img.shields.io/badge/TypeScript-5.7+-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript" />
  <img src="https://img.shields.io/badge/Vite-6.1+-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-3.4+-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/XGBoost-2.1.4-EB5424?style=flat-square" alt="XGBoost" />
  <img src="https://img.shields.io/badge/Host_Capture-tcpdump_%2B_SQLite-0EA5E9?style=flat-square" alt="Host Capture" />
  <img src="https://img.shields.io/badge/Docker-20+-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/Nginx-1.27_Alpine-009639?style=flat-square&logo=nginx&logoColor=white" alt="Nginx" />
  <img src="https://img.shields.io/badge/CI%2FCD-GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/Tests-69_Pytest_%2B_20_Frontend-10B981?style=flat-square" alt="Tests" />
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/gopaljilab/NetShield-?style=social" alt="Stars" />
  <img src="https://img.shields.io/github/forks/gopaljilab/NetShield-?style=social" alt="Forks" />
  <img src="https://img.shields.io/github/issues/gopaljilab/NetShield-?style=social" alt="Issues" />
</p>

</div>

<p align="center">
  A production-grade, machine learning-powered <strong>Network Intrusion Detection System (NIDS)</strong> engineered to classify high-velocity network flow telemetry into <strong>Benign (Normal)</strong> or <strong>Malicious (Attack)</strong> traffic in real time.<br />
  Combines an audited <strong>zero-leakage ML pipeline</strong> with an asynchronous <strong>FastAPI inference gateway</strong> and a modern <strong>Security Operations Center (SOC) dashboard</strong>.
</p>

> [!WARNING]
> **Defensive Security & Academic Disclaimer** — This system is engineered strictly for **defensive network security monitoring, educational exploration, and academic research** under Course Code `BCS586`. It does **not** contain offensive exploitation scripts or attack automation tools and must only be operated on network telemetry you are authorized to monitor.

---

## 📑 Table of Contents

- [💡 Why NetShield?](#-why-netshield)
- [✨ Key Features](#-key-features)
- [🏗 Architecture](#-architecture)
- [🛠 Tech Stack](#-tech-stack)
- [🚀 Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [🐳 Fast Setup with Docker (Recommended)](#-fast-setup-with-docker-recommended)
  - [⚙️ Manual Installation & Setup](#️-manual-installation--setup)
- [📁 Project Structure](#-project-structure)
- [📡 API Reference](#-api-reference)
- [📡 Host Packet Capture & Live Collector](#-host-packet-capture--live-collector)
- [🧠 ML Pipeline & Benchmark Audit](#-ml-pipeline--benchmark-audit)
  - [Audited Model Comparison](#audited-model-comparison-matrix)
  - [XGBoost Selection Defense](#why-xgboost-was-chosen-as-production-champion)
  - [Anti-Leakage Protocol](#anti-leakage-protocol)
  - [The 42 Evaluated Features](#the-42-evaluated-features)
- [🔬 Single-Flow & Batch Prediction (CLI)](#-single-flow--batch-prediction-cli)
- [🧪 Testing & Verification](#-testing--verification)
- [🔄 CI/CD Pipeline & DevOps Automation](#-cicd-pipeline--devops-automation)
- [🔑 Environment Variables](#-environment-variables)
- [❓ Troubleshooting](#-troubleshooting)
- [🗺 Roadmap](#-roadmap)
- [🤝 Contributing](#-contributing)
- [👥 Project Team & Academic Credits](#-project-team--academic-credits)
- [👤 Author](#-author)
- [📚 References & Bibliography](#-references--bibliography)
- [⚖️ License & Ethical Disclaimer](#-license--ethical-disclaimer)

---

## 💡 Why NetShield?

Modern enterprise networks ingest gigabits of telemetry every second. Traditional signature-based detection systems struggle against zero-day variants, while naive machine learning NIDS implementations often suffer from training leakage, high false positive rates, and high inference latency:

| Traditional / Naive NIDS Challenge | The NetShield Approach |
|---|---|
| **Synthetic Accuracy Spikes** caused by ground-truth leakage (`id`, `attack_cat`) | **Strict Anti-Leakage Boundary** rejecting ground-truth labels and fitting transformers exclusively on training partitions |
| **Alert Fatigue** from noisy classifiers triggering endless false positives | **Production Champion XGBoost** audited at **2.10% False Positive Rate** with calibrated probability scores |
| **Inference Bottlenecks** that stall packet ingestion queues | **Sub-millisecond inference** (**0.394 ms / 1,000 flows**) powered by vectorized scikit-learn & XGBoost C++ backends |
| **Opaque Black Boxes** lacking actionable triage context | **SOC Telemetry Dashboard** with threat severity categorization, packet inspection modals, and live telemetry charts |
| **Deployment Fragility** requiring complicated manual dependency setups | **Zero-Config Docker Compose** orchestration with automated GitHub Actions CI/CD matrix testing |

---

## ✨ Key Features

### 🛡️ Real-Time Flow Classification & Host Capture
- Ingests **42-dimensional NetFlow / IPFIX telemetry tuples** (duration, protocols, TTL, jitter, window sizes, byte rates) via `/api/v1/predict` and `/api/v1/predict/batch`.
- Supports **live non-root packet capture and PCAP replay** via `collector/live_capture.py` (`tcpdump` + SQLite spool) and `/api/v1/capture/*` scored by `capture_tree.joblib` on 7 capture-observable flow features.
- Synchronizes recent predictions (`GET /api/v1/predictions/recent`) and calibrated probability confidence scores across dashboard views.

### 🎛️ Comprehensive SOC Dashboard Views (7 Pages)

<table>
<tr>
<td width="50%">

**📊 Security Operations Center (`/`)**
- Live telemetry KPI cards (Total flows, Benign rate, Attack alerts, Active model).
- Real-time ingestion response-time timeline chart.
- Traffic distribution ratio donut chart with live percentages.
- Empty states with one-click test telemetry dispatchers.

</td>
<td width="50%">

**🚨 Threat Detection Center (`/detections`)**
- Isolated malicious flow triage table.
- Threat severity classification: `CRITICAL` / `HIGH` / `ELEVATED` / `LOW`.
- Deep-dive packet modal displaying the entire 42-feature telemetry tuple.
- Filter by model confidence, timestamp, or protocol.

</td>
</tr>
<tr>
<td width="50%">

**📡 Traffic Monitor & Host Capture (`/traffic`)**
- Live flow stream table synced with `/api/v1/predictions/recent` (*All*, *Normal*, *Attacks* filters).
- Instant preset dispatch for verified UNSW-NB15 flows (Backdoors, DoS, Exploits, Normal HTTP, Reconnaissance).
- Integrated **Host Packet Capture (`CaptureMonitor`)** panel with operator-token control, OS interface selector, live packet/flow/spool counters, directional byte-rate chart, and Live vs. PCAP replay feed.

</td>
<td width="50%">

**🧪 Prediction Playground (`/playground`), Performance (`/performance`), Settings (`/settings`) & Academic (`/academic`)**
- **Interactive Form & CSV Batch Upload:** 42-feature manual entry and PapaParse CSV ingestion with automatic leakage stripping.
- **Model Performance & Settings:** Benchmark comparisons, active model selection, runtime API base URL config, and academic citation overview (`BCS586`).

</td>
</tr>
</table>

### ⚡ Enterprise SaaS Usability
- **Command Palette (`⌘K` / `Ctrl+K`):** Fast keyboard-driven page navigation, quick model switching, and action dispatch.
- **Keyboard Shortcuts Cheatsheet (`?`):** Quick-reference modal for hotkeys (`1`–`7` for pages, `R` to refresh, `ESC` to close).
- **First-Run Onboarding Tour:** Interactive 4-step modal introducing core dashboard telemetry to new SOC operators.
- **Zero-Flicker Layout:** Sub-pixel stable sidebar and navigation tabs with no layout jumps or flicker during telemetry polling.

---

## 🏗 Architecture

```mermaid
flowchart TD
    subgraph Client["🖥️ Frontend SOC Dashboard (React 18 + TypeScript + Vite)"]
        UI_Dash["Security Operations Center (Port 3001)"]
        UI_Traffic["Traffic Monitor, Preset Dispatch & CaptureMonitor"]
        UI_Detections["Detection Center & Threat Triage"]
        UI_Playground["Playground (Single Flow & CSV Batch)"]
        UI_Bench["Model Performance, Settings & Academic Showcase"]
    end

    subgraph Collector["🛰️ Host Packet Collector (Non-Root tcpdump + SQLite Spool)"]
        Tcpdump["collector/live_capture.py + pcap.py (Live / PCAP)"]
        Spool["collector/spool.py (SQLite Retry Queue)"]
    end

    subgraph API["⚙️ Backend Inference & Capture Gateway (FastAPI + Uvicorn)"]
        Router["API Gateway / Router (Port 8000)"]
        Val["Pydantic v2 Validation (42-Feature & 15-Field Capture Flow)"]
        AntiLeak["Anti-Leakage Boundary (Drops id, attack_cat, label)"]
        Inference["Prediction Service, Timer & Recent Ring Buffer (/predictions/recent)"]
        CaptureAPI["Capture Controller (/api/v1/capture/* + Bearer Auth)"]
        CaptureDB["SQLite Persistence ($NETSHIELD_STATE_DIR/predictions.sqlite)"]
    end

    subgraph Models["🧠 Machine Learning Engine (Joblib / Scikit-Learn / XGBoost)"]
        Prep["NetShieldPreprocessor (OneHotEncoder + StandardScaler)"]
        XGB["XGBoost Classifier (Production Champion)"]
        RF["Random Forest, Decision Tree, Logistic Regression, Linear SVC"]
        CaptureTree["capture_tree.joblib (7 Capture Features)"]
    end

    subgraph Data["📂 Benchmark Datasets & Artifact Store"]
        UNSW["UNSW-NB15 Benchmark (175,341 Train / 82,332 Test Flows)"]
        JoblibArtifacts["ml/saved_models/*.joblib"]
    end

    UI_Dash -->|HTTP Polling + /predictions/recent| Router
    UI_Playground -->|POST /api/v1/predict & /batch| Router
    UI_Traffic -->|Bearer NETSHIELD_CAPTURE_TOKEN /capture/*| CaptureAPI
    Tcpdump --> Spool -->|POST /api/v1/capture/flows| CaptureAPI
    Router --> Val --> AntiLeak --> Inference
    Inference --> Prep --> XGB & RF
    CaptureAPI --> CaptureTree
    CaptureAPI --> CaptureDB
    JoblibArtifacts -.->|Lifespan Load| Prep & XGB & RF & CaptureTree
    UNSW -.->|Offline Training Only| Models
```

---

## 🛠 Tech Stack

<table>
  <thead>
    <tr>
      <th>Layer</th>
      <th>Technology</th>
      <th>Purpose</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="6"><strong>Frontend</strong></td>
      <td>React 18 + TypeScript 5.7+</td>
      <td>Modern reactive UI with strict static type safety</td>
    </tr>
    <tr>
      <td>Vite 6.1+</td>
      <td>Ultra-fast development server (port 3001) & `/api` proxy</td>
    </tr>
    <tr>
      <td>Tailwind CSS 3.4+</td>
      <td>Cybersecurity dark-theme design system with sub-pixel borders</td>
    </tr>
    <tr>
      <td>Lucide React</td>
      <td>Modern cybersecurity and telemetry iconography</td>
    </tr>
    <tr>
      <td>Recharts 2.15+</td>
      <td>Interactive area timelines, capture rate charts & donut gauges</td>
    </tr>
    <tr>
      <td>PapaParse</td>
      <td>High-speed client-side CSV parsing with memory streaming</td>
    </tr>
    <tr>
      <td rowspan="6"><strong>Backend & Capture</strong></td>
      <td>FastAPI 0.128.8</td>
      <td>Asynchronous, high-throughput REST API microservice</td>
    </tr>
    <tr>
      <td>Pydantic 2.11.7 (v2)</td>
      <td>Strict schema validation, type casting & defensive payload checks</td>
    </tr>
    <tr>
      <td>Uvicorn 0.39.0</td>
      <td>Lightning-fast ASGI production web server</td>
    </tr>
    <tr>
      <td>NumPy & Pandas</td>
      <td>Vectorized telemetry manipulation & batch feature transformation</td>
    </tr>
    <tr>
      <td>tcpdump + SQLite Spool</td>
      <td>Non-root host packet decoding, retry spooling & capture history</td>
    </tr>
    <tr>
      <td>Pytest 8.4.1</td>
      <td>Automated test suite covering API, ML pipeline, spool & capture UI</td>
    </tr>
    <tr>
      <td rowspan="4"><strong>ML Pipeline</strong></td>
      <td>XGBoost 2.1.4</td>
      <td>Gradient boosted trees — 42-feature Production Champion (0.394 ms / 1k flows)</td>
    </tr>
    <tr>
      <td>Scikit-Learn 1.6.1</td>
      <td>Random Forest, Decision Tree, Logistic Regression, Linear SVC & 7-feature <code>capture_tree</code></td>
    </tr>
    <tr>
      <td>Joblib 1.5.3</td>
      <td>High-speed serialization & deserialization of trained pipelines</td>
    </tr>
    <tr>
      <td>UNSW-NB15</td>
      <td>Modern cybersecurity benchmark dataset (257k+ total flows)</td>
    </tr>
    <tr>
      <td rowspan="4"><strong>DevOps</strong></td>
      <td>Docker 20+</td>
      <td>Multi-stage containerization with non-root security boundaries</td>
    </tr>
    <tr>
      <td>Docker Compose v2+</td>
      <td>Multi-container orchestration & persistent SQLite volume</td>
    </tr>
    <tr>
      <td>Nginx 1.27 Alpine</td>
      <td>High-performance reverse proxy, gzip compression & SPA routing</td>
    </tr>
    <tr>
      <td>GitHub Actions</td>
      <td>Automated CI/CD matrix testing (Python 3.10/3.11, Node 20.x/22.x)</td>
    </tr>
  </tbody>
</table>

---

## 🚀 Getting Started

### Prerequisites

| Tool | Version | Verification Command | Official Link |
|---|---|---|---|
| **Docker** | 20.10+ | `docker --version` | [docker.com](https://www.docker.com) |
| **Docker Compose** | v2.0+ | `docker compose version` | [docs.docker.com/compose](https://docs.docker.com/compose/) |
| **Python** | 3.10+ | `python3 --version` | [python.org](https://python.org) |
| **Node.js** | 20+ LTS | `node -v` | [nodejs.org](https://nodejs.org) |
| **Git** | 2.0+ | `git --version` | [git-scm.com](https://git-scm.com) |
| **tcpdump** *(optional)* | Host OS binary | `tcpdump --version` | Required only for live host packet capture / PCAP collector |

---

## 🐳 Fast Setup with Docker (Recommended)

If you have Docker and Docker Compose installed, you can launch the complete NetShield stack without installing Python, Node.js, or virtual environments locally.

### 1. Launching the Stack
Clone the repository and run:

```bash
git clone https://github.com/gopaljilab/NetShield-.git
cd NetShield-
docker compose up --build -d
```

This single command will:
* Build the multi-stage Python 3.11 backend container running under a secure non-root `netshield` user (`HOME=/home/netshield`, state dir `/home/netshield/.netshield` backed by the persistent `capture-history` volume).
* Pre-load all 5 pre-trained 42-feature UNSW-NB15 model artifacts plus `capture_tree.joblib` into memory.
* Configure `NETSHIELD_CAPTURE_TOKEN` (keep `NETSHIELD_HOST_CONTROL` disabled in Docker; run live host capture natively on the host machine or via `collector/live_capture.py`).
* Build the React frontend distribution and serve it through high-performance Nginx 1.27 Alpine, proxying `/api/` traffic from port `3001` to port `8000`.

### 2. Access the Live Services
Once started, open your browser:
* **Frontend SOC Dashboard:** [http://localhost:3001](http://localhost:3001)
* **Interactive OpenAPI Docs (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Backend Health Check:** [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

### 3. Containerized Local Development (with Hot-Reload)
To develop locally with live file sync and Vite hot-reloading (`NETSHIELD_PROXY_TARGET=http://backend-dev:8000`):
```bash
docker compose -f docker-compose.dev.yml up
```

### 4. Stopping the Stack
To shut down containers while preserving workspace and capture volume state:
```bash
docker compose down
```

---

## ⚙️ Manual Installation & Setup

If you prefer to run services natively on your host machine (required for UI-managed live host packet capture):

### 1. 📥 Clone the Repository

```bash
git clone https://github.com/gopaljilab/NetShield-.git
cd NetShield-
```

### 2. 🐍 Backend Setup & Launch

<details>
<summary><strong>🐧 Linux / 🍎 macOS</strong></summary>

```bash
# 1. Create a Python virtual environment
python3 -m venv venv

# 2. Activate virtual environment
source venv/bin/activate

# 3. Upgrade pip and install pinned dependencies
pip install --upgrade pip
pip install -r backend/requirements.txt

# 4. Start the FastAPI ASGI server (bind 127.0.0.1 when enabling host capture)
export NETSHIELD_HOST_CONTROL=1
export NETSHIELD_CAPTURE_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
python3 -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

> Copy the generated `NETSHIELD_CAPTURE_TOKEN` and paste it into the **Operator token** field in **Traffic Monitor -> Host packet capture**. Never run the backend as `root` (`os.geteuid() == 0` is blocked by `capture.py`).

</details>

<details>
<summary><strong>🪟 Windows (PowerShell)</strong></summary>

```powershell
# 1. Create a Python virtual environment
python -m venv venv

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Upgrade pip and install pinned dependencies
python -m pip install --upgrade pip
pip install -r backend\requirements.txt

# 4. Start the FastAPI ASGI server
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

</details>

### 3. ⚛️ Frontend Setup & Launch

Open a separate terminal window:

```bash
cd frontend
npm install
npm run dev
```

### 4. 🌐 Service Endpoints Summary

| Service | Host URL | Description |
|---|---|---|
| **Frontend SOC Dashboard** | [http://localhost:3001](http://localhost:3001) | Security Operations Center React UI (proxies `/api/*` to backend) |
| **Backend API Gateway** | [http://localhost:8000](http://localhost:8000) | FastAPI ASGI microservice |
| **Swagger UI Documentation** | [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive REST API tester |
| **ReDoc Documentation** | [http://localhost:8000/redoc](http://localhost:8000/redoc) | Alternative API documentation |

---

## 📁 Project Structure

```
NetSheild/
├── dataset/                             # Benchmark datasets
│   ├── UNSW_NB15_training-set.csv       # Official UNSW-NB15 training partition (175,341 rows)
│   ├── UNSW_NB15_testing-set.csv        # Official UNSW-NB15 testing partition (82,332 rows)
│   └── NUSW-NB15_features.csv           # Feature dictionary & data type mappings
├── collector/                           # Non-root host packet capture & PCAP collector
│   ├── live_capture.py                  # CLI entrypoint & tcpdump subprocess runner
│   ├── pcap.py                          # Binary libpcap & Ethernet/IPv4/IPv6/TCP/UDP/ICMP parser
│   ├── runtime.py                       # Bidirectional flow aggregation & API delivery runtime
│   └── spool.py                         # SQLite outbound retry spool
├── docs/                                # Capture subsystem operational documentation
│   ├── host-capture.md                  # Operator token, ChmodBPF, CLI & UI capture guide
│   └── capture-features.md              # 42-feature UNSW-NB15 vs 7-feature capture mapping contract
├── ml/                                  # Machine learning pipeline
│   ├── preprocessing.py                 # Leak-free NetShieldPreprocessor transformer
│   ├── train.py                         # Training script for 5 42-feature UNSW-NB15 models
│   ├── train_capture.py                 # Training script for 7-feature capture_tree model
│   ├── evaluate.py                      # Evaluation & audit metrics generator
│   └── saved_models/                    # Serialized Joblib artifacts
│       ├── preprocessor.joblib          # Fitted OneHotEncoder + StandardScaler
│       ├── xgboost.joblib               # Production champion model (0.394 ms latency)
│       ├── random_forest.joblib         # Random forest classifier
│       ├── decision_tree.joblib         # Decision tree classifier
│       ├── logistic_regression.joblib   # Logistic regression classifier
│       ├── linear_svc.joblib            # Linear SVC classifier
│       └── capture_tree.joblib          # 7-feature live/PCAP capture decision tree
├── backend/                             # FastAPI REST microservice
│   ├── app/
│   │   ├── main.py                      # App entrypoint, lifespan loader, shutdown capture stop & CORS
│   │   ├── config.py                    # Environment-aware settings
│   │   ├── schemas/                     # Pydantic v2 validation models
│   │   │   ├── prediction.py            # 42-feature input, single, batch & recent schemas
│   │   │   ├── health.py                # Health check response schema
│   │   │   ├── models.py                # Model discovery schemas
│   │   │   └── statistics.py            # Telemetry counters schema
│   │   ├── services/                    # Business logic
│   │   │   ├── model_service.py         # Artifact discovery & metadata lookup
│   │   │   └── prediction_service.py    # Inference orchestration, recent ring buffer & metrics
│   │   └── api/routes/                  # Route handlers (/predict, /capture, /health, /models, /statistics)
│   │       └── capture.py               # Host capture control, Bearer auth & SQLite store
│   ├── tests/                           # Pytest backend API test suite (45 tests total)
│   │   ├── test_edge_cases.py           # Extreme payloads, traversal/XSS guards & model coverage
│   │   ├── test_health.py               # Healthcheck probes
│   │   ├── test_models.py               # Model discovery & metadata
│   │   ├── test_predict.py              # Single flow predictions
│   │   ├── test_batch_predict.py        # High-throughput batch inference
│   │   ├── test_statistics.py           # Telemetry counters & /predictions/recent sync
│   │   └── test_validation.py           # Anti-leakage boundary enforcement
│   ├── Dockerfile                       # Multi-stage Python 3.11 container (non-root netshield user)
│   └── requirements.txt                 # Pinned backend Python dependencies
├── frontend/                            # React + TypeScript + Vite dashboard
│   ├── src/
│   │   ├── pages/                       # 7 views (Overview, Traffic, Detections, Playground, Performance, Settings, Academic)
│   │   ├── components/                  # Layout, CaptureMonitor, Charts, Playground & Common UI
│   │   ├── context/AppContext.tsx       # Global state management & telemetry/recent sync polling
│   │   ├── api/client.ts                # Type-safe Fetch API client (same-origin /api/v1 proxy default)
│   │   ├── types/                       # TypeScript interfaces for flows, models & telemetry
│   │   └── tests/
│   │       ├── test_frontend.mjs        # Frontend contract & bundle test runner (20 tests)
│   │       └── capture_browser.mjs      # Chrome browser verification for CaptureMonitor UI
│   ├── package.json                     # Frontend npm configuration & scripts
│   ├── tailwind.config.js               # Cybersecurity dark-theme color palette
│   ├── nginx.conf                       # Production Nginx reverse proxy configuration
│   ├── Dockerfile                       # Multi-stage Node 20 builder + Nginx runner
│   └── vite.config.ts                   # Port 3001 dev server & /api proxy (NETSHIELD_PROXY_TARGET)
├── .github/
│   └── workflows/ci.yml                 # GitHub Actions CI/CD matrix pipeline
├── docker-compose.yml                   # Production multi-container composition + capture-history volume
├── docker-compose.dev.yml               # Local containerized development with hot-reload
├── research/                            # Academic documentation & audit reports
│   ├── 01_PROJECT_FILE_INVENTORY.md     # Discovery audit across all workspace files
│   ├── 05_UNSW_NB15_DATASET_ANALYSIS.md # Feature distribution & protocol analysis
│   ├── 10_REFERENCES.md                 # IEEE formatted bibliography
│   └── reports/                         # CSV audit metrics & phase benchmark reports
├── tests/                               # Root ML & host-capture integration tests (26 tests total)
│   ├── test_preprocessing.py            # Transformer serialization & anti-leakage checks
│   ├── test_pipeline.py                 # End-to-end model inference checks
│   ├── test_capture_control.py          # Spool recovery, auth guards & host capture lifecycle tests
│   └── test_live_capture.py             # Binary libpcap parsing, CLI & dashboard replay tests
└── README.md                            # Master project documentation (this file)
```

---

## 📡 API Reference

All backend endpoints are prefixed with `/api/v1`. Interactive documentation and schema testing are available at `/docs`.

| Method | Endpoint | Description | Sample Response / Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service health, uptime, loaded models & artifact status | `{"status": "healthy", "version": "1.0.0"}` |
| `GET` | `/api/v1/models` | Whitelisted models, metadata, audited accuracy & default model | Model catalog with UNSW-NB15 audit metrics |
| `POST` | `/api/v1/predict` | Single 42-feature network flow classification (`?model_name=...&source=...`) | `{"prediction_id": "...", "prediction": 1, "label": "Attack", ...}` |
| `POST` | `/api/v1/predict/batch` | High-throughput vectorized batch classification (up to 5,000 flows) | Itemized array of predictions + batch metrics |
| `GET` | `/api/v1/predictions/recent` | Newest-first recent predictions synced with UI history (`?limit=100`) | `{"total_available": N, "predictions": [...]}` |
| `GET` | `/api/v1/statistics` | Ephemeral telemetry counters (total flows, normal vs attack counts) | Ingested flow counters & model usage breakdown |
| `POST` | `/api/v1/capture/flows` | Classify & SQLite-persist batched capture flows (`Bearer NETSHIELD_CAPTURE_TOKEN`) | Classified `live_capture` / `pcap` batch via `capture_tree` |
| `GET` | `/api/v1/capture/interfaces` | Enumerate OS interfaces when `NETSHIELD_HOST_CONTROL=1` (`Bearer` auth) | `{"interfaces": [...]}` |
| `POST` | `/api/v1/capture/start` | Start managed non-root live packet capture (`202 Accepted`, `Bearer` auth) | Active capture worker metadata |
| `POST` | `/api/v1/capture/stop` | Stop managed live packet capture (`Bearer` auth) | Stopped capture status |
| `GET` | `/api/v1/capture/status` | Live collector packet/flow/spool counters and directional byte-rate telemetry | Live capture status & time series |
| `GET` | `/api/v1/capture/stats` | SQLite-backed counts and recent flows (`?source=live_capture\|pcap`) | Persisted capture totals & recent rows |
| `GET` | `/docs` | Interactive Swagger UI / OpenAPI documentation | Interactive API tester |

### Sample Single Flow Request (`POST /api/v1/predict?model_name=xgboost`)

```bash
curl -X POST "http://localhost:8000/api/v1/predict?model_name=xgboost" \
  -H "Content-Type: application/json" \
  -d '{
    "dur": 0.000011,
    "proto": "udp",
    "service": "-",
    "state": "INT",
    "spkts": 2,
    "dpkts": 0,
    "sbytes": 496,
    "dbytes": 0,
    "rate": 90909.0902,
    "sttl": 254,
    "dttl": 0,
    "sload": 180363632.0,
    "dload": 0.0,
    "sloss": 0,
    "dloss": 0,
    "sinpkt": 0.011,
    "dinpkt": 0.0,
    "sjit": 0.0,
    "djit": 0.0,
    "swin": 0,
    "stcpb": 0,
    "dtcpb": 0,
    "dwin": 0,
    "tcprtt": 0.0,
    "synack": 0.0,
    "ackdat": 0.0,
    "smean": 248,
    "dmean": 0,
    "trans_depth": 0,
    "response_body_len": 0,
    "ct_srv_src": 2,
    "ct_state_ttl": 2,
    "ct_dst_ltm": 1,
    "ct_src_dport_ltm": 1,
    "ct_dst_sport_ltm": 1,
    "ct_dst_src_ltm": 2,
    "is_ftp_login": 0,
    "ct_ftp_cmd": 0,
    "ct_flw_http_mthd": 0,
    "ct_src_ltm": 1,
    "ct_srv_dst": 2,
    "is_sm_ips_ports": 0
  }'
```

### Sample Response (`200 OK`)

```json
{
  "prediction_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "prediction": 1,
  "label": "Attack",
  "probability": 0.9863,
  "model_used": "xgboost",
  "timestamp": "2026-11-11T19:30:00.000000+00:00",
  "preprocessing_duration_ms": 1.12,
  "inference_duration_ms": 0.394,
  "total_duration_ms": 1.514
}
```

---

## 📡 Host Packet Capture & Live Collector

In addition to offline 42-feature UNSW-NB15 evaluation, NetShield supports non-root live packet capture and PCAP replay via [`collector/live_capture.py`](collector/live_capture.py) and the **Host packet capture** panel in **Traffic Monitor (`/traffic`)**.

- **Dedicated 7-Feature Classifier (`capture_tree.joblib`):** Raw wire capture cannot observe deep application-layer or sliding-window UNSW-NB15 features (such as `service`, `ct_srv_src`, or `is_ftp_login`). Instead of fabricating zeros for missing features, [`ml/train_capture.py`](ml/train_capture.py) trains a dedicated `DecisionTreeClassifier` (`max_depth=12`, `min_samples_leaf=25`) on the 7 genuinely capture-observable features (`dur`, `spkts`, `dpkts`, `sbytes`, `dbytes`, `sttl`, `dttl`). See [`docs/capture-features.md`](docs/capture-features.md).
- **UI-Controlled Live Capture:** Run the backend locally as an unprivileged user on `127.0.0.1` with `NETSHIELD_HOST_CONTROL=1` and `NETSHIELD_CAPTURE_TOKEN=<token>`. On macOS, ensure non-root BPF read permissions (e.g., Wireshark `ChmodBPF` or `/dev/bpf*` access); on Linux, grant `cap_net_raw,cap_net_admin` to `tcpdump`. See [`docs/host-capture.md`](docs/host-capture.md).
- **Standalone CLI Collector (Live or PCAP Replay):**
  ```bash
  # Live interface capture with SQLite spool delivery to /api/v1/capture/flows
  export NETSHIELD_CAPTURE_TOKEN="<same-token-as-backend>"
  python3 -m collector.live_capture --interface en0 --api-url http://127.0.0.1:8000

  # Offline PCAP replay dry-run (no API calls required)
  python3 -m collector.live_capture --pcap sample.pcap --dry-run
  ```
- **Dataset-to-Host Domain Shift Note:** `capture_tree.joblib` achieved **90.38% accuracy** and **87.81% attack recall** on UNSW-NB15 test splits, but live consumer Wi-Fi traffic (e.g., HTTPS on `:443` with TTL `64` and short idle-timeout flow slices) differs materially from UNSW-NB15 synthetic cyber-range traces and may produce elevated attack flags on benign encrypted web sessions.

---

## 🧠 ML Pipeline & Benchmark Audit

NetShield trains and rigorously audits 5 distinct machine learning algorithms on the official **UNSW-NB15** partitioned test set (**82,332 unseen test flows**). Evaluation was executed under zero-leakage constraints.

### Audited Model Comparison Matrix

| Model | Accuracy (%) | Precision (%) | Recall (%) | F1-Score (%) | FPR (%) | FNR (%) | ROC-AUC (%) | Latency (ms / 1k flows) | Role / Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **XGBoost** | **90.00%** | **98.87%** | **86.29%** | **92.15%** | **2.10%** | **13.71%** | **98.63%** | **0.394 ms** | **Production Champion (Default)** |
| **Random Forest** | 90.21% | 98.80% | 86.67% | 92.34% | 2.25% | 13.33% | 98.69% | 3.560 ms | Bagging Ensemble Alternative |
| **Decision Tree** | 89.17% | 98.73% | 85.19% | 91.46% | 2.34% | 14.81% | 96.95% | 0.080 ms | Ultra-Low Latency Baseline |
| **Logistic Regression** | 87.77% | 97.83% | 83.89% | 90.32% | 3.97% | 16.11% | 97.79% | 0.507 ms | Linear Baseline |
| **Linear SVC** | 87.51% | 97.79% | 83.54% | 90.10% | 4.03% | 16.46% | 97.76% | 0.510 ms | Geometric Margin Baseline |

### Why XGBoost was chosen as Production Champion:
1. **Sub-Millisecond Latency:** XGBoost evaluates 1,000 flows in **0.394 ms** (~9x faster than Random Forest's 3.56 ms), crucial for preventing buffer bloat under heavy network traffic.
2. **Lowest False Positive Rate (FPR):** At **2.10% FPR**, it produces the lowest rate of false alarms, protecting SOC analysts from alert fatigue.
3. **Calibrated Probabilities:** Yields reliable, smooth probability curves for multi-tier severity categorization (`CRITICAL`, `HIGH`, `ELEVATED`, `LOW`).

### Anti-Leakage Protocol

To guarantee reliable generalization in real-world deployment, NetShield enforces architectural anti-leakage boundaries:

1. **Exclusion of Metadata & Ground Truth:**
   - `id`: Database surrogate key (prevents index memorization).
   - `attack_cat`: Ground-truth multiclass target category.
   - `label`: Ground-truth binary target label (`0 = Normal`, `1 = Attack`).
   - *Any incoming prediction payload attempting to supply these keys is immediately rejected by the Pydantic schema validator with an HTTP 422 error.*
2. **Strict Transformer Fitting:**
   - Preprocessing transformers (`OneHotEncoder` and `StandardScaler`) are fit **strictly** on the training partition (`UNSW_NB15_training-set.csv`).
   - Unknown categorical values at runtime use `handle_unknown='ignore'` to digest zero-day protocols and unexpected TCP states without exceptions.

### The 42 Evaluated Features

| Category | Count | Feature Names |
| :--- | :---: | :--- |
| **Basic Flow Characteristics** | 13 | `dur`, `proto`, `service`, `state`, `spkts`, `dpkts`, `sbytes`, `dbytes`, `rate`, `sttl`, `dttl`, `sload`, `dload` |
| **TCP Dynamics & Timing** | 7 | `sloss`, `dloss`, `sinpkt`, `dinpkt`, `sjit`, `djit`, `swin`, `stcpb`, `dtcpb`, `dwin` |
| **Content & Payload Metrics** | 8 | `tcprtt`, `synack`, `ackdat`, `smean`, `dmean`, `trans_depth`, `response_body_len`, `ct_srv_src` |
| **Connection Counts & Windowing** | 14 | `ct_state_ttl`, `ct_dst_ltm`, `ct_src_dport_ltm`, `ct_dst_sport_ltm`, `ct_dst_src_ltm`, `ct_src_ltm`, `ct_srv_dst`, `is_sm_ips_ports`, `ct_ftp_cmd`, `ct_flw_http_mthd`, `ct_src_ltm`, `is_ftp_login` |

---

## 🔬 Single-Flow & Batch Prediction (CLI)

You can run predictions directly from the command line using the Python test client:

```bash
# Predict using a JSON payload file
python3 -c "
import requests, json
payload = json.load(open('sample_flow.json'))
resp = requests.post('http://localhost:8000/api/v1/predict?model_name=xgboost', json=payload)
print(resp.json())
"
```

### Host Capture and PCAP Replay

Traffic Monitor includes an authenticated **Host packet capture** panel (`CaptureMonitor.tsx`). Live interface capture and offline PCAP replay maintain separate prediction histories backed by SQLite, while Playground and Preset inputs use the 42-feature UNSW-NB15 API and recent-prediction ring buffer. See [Host Setup & Verification](docs/host-capture.md) and the [Capture Feature Mapping Contract](docs/capture-features.md).

---

## 🧪 Testing & Verification

### Run All Python Tests (Pytest — 71 Collected: 45 Backend + 26 Root Integration)
```bash
# Default offline test run (69 pass; 2 opt-in smoke/Chrome E2E tests skip unless env vars are set)
python3 -m pytest -v

# Run backend API tests only (45 tests)
python3 -m pytest backend/tests/ -v
```
*Tests verify:*
- **Defensive Edge Cases (`test_edge_cases.py`):**
  - Unseen zero-day protocols and corrupted TCP states without service disruption.
  - Volumetric DDoS floods with extreme byte/packet metrics (`1e12` bytes, `1e9` rate) without numerical overflow or NaN.
  - Zero-value flows preventing division-by-zero errors.
  - Nanosecond floating-point precision metrics.
  - Path traversal injection (`../../../../etc/shadow`) with automated error sanitization.
  - SQL injection and XSS categorical payload isolation.
  - Vectorized batch invariants across all 5 candidate models.
- **Health & Discovery (`test_health.py`, `test_models.py`):** Model catalog discovery and healthcheck probes.
- **Prediction Invariants & Sync (`test_predict.py`, `test_batch_predict.py`, `test_statistics.py`):** Single/batch prediction consistency, cumulative counters, and `/api/v1/predictions/recent` synchronization.
- **Anti-Leakage Enforcement (`test_validation.py`):** Strict 422 rejection of `id`, `attack_cat`, `label`, and negative metrics.
- **Pipeline Serialization (`test_preprocessing.py`, `test_pipeline.py`):** Joblib round-tripping and dimensionality checks.
- **Host Packet Capture & Spool Integration (`test_capture_control.py`, `test_live_capture.py`):** Binary `tcpdump` / libpcap Ethernet/IPv4/IPv6/TCP/UDP/ICMP flow extraction, SQLite outbound spool retry recovery, Bearer token & non-root guards, `capture_tree` classification, and live/replay dashboard flows.

### Run Frontend Linting, Contract Tests & Capture UI Check
```bash
# TypeScript typecheck + ESLint
npm --prefix frontend run lint

# Contract & production bundle tests (Node.js — 20 tests)
npm --prefix frontend test

# Headless Chrome CaptureMonitor UI verification
npm --prefix frontend run test:capture
```
*Tests verify:*
- Production build bundle compilation and asset generation.
- Full 42-feature schema completeness in form and sample payloads.
- Client-side anti-leakage exclusion of `id`, `attack_cat`, and `label`.
- API client contract alignment with FastAPI routes.
- Model benchmark consistency against `research/reports/model_comparison.csv`.
- **Client-Side CSV Parsing Edge Cases:** Automatic stripping of ground-truth leakage columns (`attack_cat`, `label`).
- **Real-Time Form Validation Boundaries:** Boundary enforcement (`num < 0`, `is_ftp_login in {0, 1}`).
- **Threat Rate Indicator Scoring:** Safe zero-flow division guard (`0.0%`) and severity threshold transitions (`CRITICAL`, `ELEVATED`, `GUARDED`, `LOW`).
- **Detection Probability Gauge Tiers:** Severity categorization for threat triage.
- **Session History Storage Invariants:** Safe deserialization with corrupted JSON recovery and 100-item retention bounds.
- **Zero-Flicker Navigation Contract:** Stable 1px borders, `transition-colors`, and box-shadow expansion prevention.

### Build Frontend for Production
```bash
npm --prefix frontend run build
```

---

## 🔄 CI/CD Pipeline & DevOps Automation

NetShield features an automated CI/CD workflow defined in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) that triggers on every `push` and `pull_request`:

```mermaid
flowchart LR
    Push["Git Push / PR (main, tags)"] --> Lint["Static Linting & Typecheck"]
    Lint --> BackTest["Pytest Matrix (Python 3.10, 3.11)\nBackend + Capture & ML Integration Tests"]
    Lint --> FrontTest["Node Matrix (Node 20.x, 22.x)\nLint, Build, 20 Contract Tests & Chrome UI Check"]
    BackTest --> DockBuild["Docker Buildx Multi-Stage Build"]
    FrontTest --> DockBuild
    DockBuild --> Compose["Docker Compose Integration Smoke Test\nLive Endpoint Verification"]
    Compose --> GHCR["Publish Multi-Arch Images (amd64, arm64)\nghcr.io/gopaljilab/netshield"]
```

### Pipeline Workflow Stages

1. **Backend Matrix Job (`backend-test`):** Tests across **Python 3.10** and **Python 3.11** (with `libgomp1` and `tcpdump` installed), executes `flake8` linting, runs Pytest across `backend/tests/` (45 tests) and `tests/` (26 integration tests, skipping opt-in smoke/Chrome E2E tests by default), and generates coverage reports.
2. **Frontend Matrix Job (`frontend-test`):** Tests across **Node.js 20.x** and **Node.js 22.x**, executes `npm run lint`, builds production assets (`npm run build`), runs all 20 frontend contract & bundle tests (`npm test`), and executes headless Chrome `CaptureMonitor` verification (`npm run test:capture`) on Node 22.x.
3. **Docker Integration Smoke Test (`docker-smoke-test`):** Builds backend and frontend containers with Buildx cache, starts `docker compose`, probes `http://localhost:3001/api/v1/health`, `/healthz`, and `/`, and executes live flow predictions against `http://localhost:8000/api/v1/predict`.
4. **Publish to GitHub Container Registry (`publish-ghcr`):** Builds and pushes multi-architecture (`linux/amd64`, `linux/arm64`) backend and frontend container images to GHCR.

---

## 🔑 Environment Variables

| Variable | Component | Default | Description |
|---|---|---|---|
| `VITE_API_URL` | `frontend/` | `""` (empty) | Optional frontend API origin override; when unset, uses same-origin `/api/v1` proxy |
| `NETSHIELD_PROXY_TARGET` | `frontend/vite.config.ts` | `http://127.0.0.1:8000` | Backend target for Vite dev server `/api` proxy (`http://backend-dev:8000` in dev Compose) |
| `NETSHIELD_HOST_CONTROL` | `backend/` (`capture.py`) | unset (disabled) | Set to `1` on local non-root backend to enable `/api/v1/capture/interfaces`, `/start`, and `/stop` |
| `NETSHIELD_CAPTURE_TOKEN` | `backend/` & `collector/` | *(none — required)* | Shared Bearer secret authenticating `/api/v1/capture/*` control & `/api/v1/capture/flows` |
| `NETSHIELD_STATE_DIR` | `backend/` & `collector/` | `~/.netshield` | Directory for `predictions.sqlite` and collector state (`/home/netshield/.netshield` in Docker) |
| `NETSHIELD_CAPTURE_API` | `backend/` (`capture.py`) | `http://127.0.0.1:8000` | Target backend base URL passed to managed host collector subprocesses |
| `NETSHIELD_DEFAULT_MODEL` | `backend/app/config.py` | `xgboost` | Default 42-feature classifier when `model_name` is omitted |
| `NETSHIELD_MAX_BATCH_SIZE` | `backend/app/config.py` | `5000` | Maximum flow records accepted per `/api/v1/predict/batch` call |
| `NETSHIELD_MODELS_DIR` | `backend/app/config.py` | `ml/saved_models` | Optional override path containing serialized `.joblib` models |
| `NETSHIELD_METRICS_FILE` | `backend/app/config.py` | `research/reports/model_comparison.csv` | Optional override path for audited benchmark comparison CSV |
| `BACKEND_PORT` / `FRONTEND_PORT` | `docker-compose.yml` | `8000` / `3001` | Container exposed service ports |

---

## ❓ Troubleshooting

<details>
<summary><strong>"Port 8000 or Port 3001 already in use"</strong></summary>

- Check which process is occupying the port:
  - **Linux / macOS:** `lsof -i :8000` or `lsof -i :3001`
  - **Windows:** `netstat -ano | findstr :8000`
- Terminate the conflicting process or change ports in `docker-compose.yml`.

</details>

<details>
<summary><strong>"Model artifacts not found on startup"</strong></summary>

- Verify that `ml/saved_models/` contains all 5 42-feature `.joblib` model files, `preprocessor.joblib`, and `capture_tree.joblib`.
- If missing, re-run model training from the workspace root:
  ```bash
  python3 ml/train.py
  python3 ml/train_capture.py
  ```

</details>

<details>
<summary><strong>"Host packet capture returns 401/403 or BPF permission denied"</strong></summary>

- **401 / Invalid token:** Ensure the **Operator token** entered in Traffic Monitor matches `NETSHIELD_CAPTURE_TOKEN` exported in the backend shell.
- **403 / Host control disabled or root:** Confirm the backend was started with `NETSHIELD_HOST_CONTROL=1` under a **non-root** user account (running as `root` / UID 0 is explicitly rejected).
- **macOS `/dev/bpf*` permission denied:** Install Wireshark's `ChmodBPF` helper (or grant read permission on BPF devices to your non-root user) and restart capture.
- See [`docs/host-capture.md`](docs/host-capture.md) for detailed Linux capability (`cap_net_raw,cap_net_admin`) and macOS steps.

</details>

<details>
<summary><strong>"Validation Error (HTTP 422) on prediction"</strong></summary>

- Confirm that your JSON flow payload does **not** contain `id`, `attack_cat`, or `label`.
- Ensure all 42 required numeric and categorical fields are provided with non-negative numbers.

</details>

<details>
<summary><strong>"Docker Buildx permission denied"</strong></summary>

- Ensure your user is part of the docker group: `sudo usermod -aG docker $USER`.
- Re-login to apply group changes.

</details>

---

## 🗺 Roadmap

- [x] 🚀 Sub-millisecond XGBoost champion model (0.394 ms / 1k flows)
- [x] 🛡️ Strict anti-leakage boundary enforcement
- [x] 📊 Interactive Security Operations Center (SOC) dashboard (7 views + `⌘K` palette)
- [x] 🧪 Batch CSV ingestion and export engine
- [x] 📡 Non-root host TCP/UDP/ICMP packet capture & PCAP replay (`tcpdump` + SQLite spool + `capture_tree`)
- [x] 🐳 Multi-stage Docker containerization and Docker Compose orchestration
- [x] 🔄 Automated GitHub Actions CI/CD matrix pipeline
- [ ] ⚡ Kernel eBPF / XDP high-speed flow extraction
- [ ] 🤖 SHAP / LIME explainability waterfall charts for individual flow triage
- [ ] 🌐 Distributed Kafka telemetry stream ingestion

---

## 🤝 Contributing

We welcome contributions from the cybersecurity and machine learning community!

1. Fork the repository: `https://github.com/gopaljilab/NetShield-`
2. Create your feature branch (`git checkout -b feat/advanced-detection`)
3. Commit your changes (`git commit -m 'feat: add advanced detection capability'`)
4. Ensure all tests and lint checks pass: `python3 -m pytest && npm --prefix frontend run lint && npm --prefix frontend test`
5. Push to the branch (`git push origin feat/advanced-detection`)
6. Open a Pull Request

---

## 👥 Project Team & Academic Credits

- **Course:** B.Tech Minor Project (Course Code: `BCS586`, Semester VI)
- **Department:** Department of Computer Science & Engineering
- **Project Supervisor & Guide:** Dr. Jerline Sheeba Anni, Head of Department, Dept. of CSE
- **Student Development Team:**
  - **Tejashwini PB** (`1BH24CS077`)
  - **Ruthu K** (`1BH24CS057`)
  - **Lalit** (`1BH25CS408`)
  - **Gopal Gupta** (`1BH25CS406`)

---

## 👤 Author

[![GitHub](https://img.shields.io/badge/GitHub-gopaljilab-181717?style=flat-square&logo=github)](https://github.com/gopaljilab)

**Gopal Gupta**
*Computer Science Engineer · Full-Stack Developer · Machine Learning & Cybersecurity Enthusiast*

---

## 📚 References & Bibliography

1. **[Foundational Dataset]** N. Moustafa and J. Slay, *"UNSW-NB15: a comprehensive data set for network intrusion detection systems (UNSW-NB15 network data set),"* in **Proceedings of the 2015 Military Communications and Information Systems Conference (MilCIS)**, Canberra, ACT, Australia, 2015, pp. 1–6. DOI: [10.1109/MilCIS.2015.7348942](https://doi.org/10.1109/MilCIS.2015.7348942).
2. **[Hybrid Architectures]** R. Fu, *"Design and Implementation of Network Intrusion Detection System based on Machine Learning,"* in **Proceedings of the 2025 International Conference on Intelligent Systems and Computational Networks (ICISCN)**, IEEE, 2025, pp. 1–6. DOI: [10.1109/ICISCN64258.2025.10934502](https://doi.org/10.1109/ICISCN64258.2025.10934502).
3. **[Comparative Study]** G. Abdiyeva-Aliyeva, N. Allakhverdiyeva, I. Balazade, and N. Alili, *"Evaluating Machine Learning Algorithms for Enhancing Network Intrusion Detection Systems: A Comparative Study,"* in **IEEE Conference on Computer Science and Information Technology**, IEEE, 2025, pp. 1–4. ISBN: 979-8-3315-0993-4.
4. **[Explainable AI in NIDS]** K. Dietz, J. Schleicher, S. Geißler, M. Seufert, and T. Hoßfeld, *"Irreconcilable Differences? Investigating Consensus of Post-hoc XAI for ML-NIDS via Decomposition,"* in **Proceedings of the 2025 21st International Conference on Network and Service Management (CNSM)**, IEEE, 2025, pp. 1–9.
5. **[Benchmark Foundations]** I. Sharafaldin, A. H. Lashkari, and A. A. Ghorbani, *"Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization,"* in **Proceedings of the 4th International Conference on Information Systems Security and Privacy (ICISSP)**, 2018, pp. 108–116. DOI: [10.5220/0006639801080116](https://doi.org/10.5220/0006639801080116).

---

## ⚖️ License & Ethical Disclaimer

- **License:** Distributed under the MIT License.
- **Defensive & Research Intent:** NetShield is developed solely for defensive cybersecurity monitoring, educational exploration, and academic evaluation under Course Code `BCS586`. It does not contain exploit tools, offensive payloads, or automated attack automation.
- **Operational Scope:** Telemetry processed by NetShield represents extracted flow-level network statistics (as defined by NetFlow / IPFIX and UNSW-NB15). Machine learning classifications are probabilistic algorithmic assessments designed to assist Security Operations Center (SOC) personnel, not to substitute for human security analysis.

---

<div align="center">

*Built with ❤️ for resilient cybersecurity defense*

⭐ **Star this repository** if you find it helpful!

</div>
