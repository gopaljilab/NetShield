# NETSHIELD – React Cybersecurity Dashboard (Phase 4)

**AI-Powered Network Intrusion Detection System**  
*Department of Computer Science & Engineering | Academic Mini Project (BCS586)*

A modern, high-density Security Operations Center (SOC) dashboard built with **React 18**, **TypeScript**, **Vite**, **Tailwind CSS**, and **Recharts**. Connected directly to the NetShield FastAPI backend to provide real-time telemetry visualization, single-flow classification, high-throughput CSV batch evaluation, and audited model comparisons.

---

## 1. Visual Aesthetics & Design System

Inspired by elite defense platforms (Querytel Sentinel, NetWatch, and Interceptor SOC):
- **Background**: Deep Navy / Obsidian (`#070A12`, `#0B0F19`, `#141E33`).
- **Accent Accents**: Electric Cyan (`#06B6D4`, `#0EA5E9`) for active selections and brand badges.
- **Normal Telemetry**: Emerald Green (`#10B981`) for benign network flows and operational status.
- **Attack Telemetry**: Crimson Red (`#EF4444`, `#F43F5E`) for detected intrusions and critical anomalies.
- **Elevated Suspicion**: Amber (`#F59E0B`) for elevated risk and warnings.
- **Typography**: Inter for crisp UI layout; JetBrains Mono for telemetry metrics, IP/port tuples, and timestamps.

---

## 2. Page Directory & Functionality

### 1. Overview (`/`)
- **Key Metrics**: Total Flows Ingested, Normal Traffic Count, Detected Attacks Count, Active Engine & Uptime.
- **Visualizations**: 
  - Real-time pipeline latency timeline (area chart across recent 20 predictions).
  - Normal vs Attack traffic distribution ratio (donut chart).
  - Breakdown of cumulative inferences by machine learning model.
- **Stream Activity**: Recent session predictions with quick link to the Detection Center.

### 2. Traffic Monitor (`/traffic`)
- **Preset Dispatch Deck**: One-click dispatch of verified UNSW-NB15 flow presets (Normal HTTP, Backdoor Probe, DoS Flood, Exploit, Reconnaissance).
- **Flow Stream Table**: Real-time event log with filter tabs (All, Normal, Attacks), server-synced classification IDs, and duration/latency instrumentation.
- **Host Packet Capture Panel (`CaptureMonitor`)**: Operator-token-authenticated interface to start, stop, or restart live non-root packet capture via the backend host controller, inspect available OS interfaces, track packet/parsed/spool counters and directional incoming/outgoing byte rates, and review recent `Live interface` vs `PCAP replay` predictions classified by `capture_tree` (see [Host Packet Capture Guide](../docs/host-capture.md)).

### 3. Detection Center
- **Threat Triage**: Dedicated anomaly investigation view displaying all flows flagged as Label 1 (Attack).
- **Severity Scoring**: Categorizes alerts based on model confidence probability (Critical >= 90%, High >= 75%, Medium >= 50%, Low < 50%).
- **Interactive Inspection Modal**: Deep-dive inspection into the full flow telemetry tuple, duration, and probability gauge.
- **Defensive Caveat**: Clarifies that machine learning anomaly classification is an algorithmic decision requiring SOC correlation.

### 4. Model Performance & Benchmarks
- **Academic Benchmark Cards**: Compares all 5 trained classifiers (XGBoost, Random Forest, Decision Tree, Logistic Regression, Linear SVC).
- **Interactive Metric Chart**: Dynamically plots Accuracy, Precision, Recall, F1-Score, False Positive Rate (FPR), ROC-AUC, and Latency per 1k flows.
- **Complete Metric Matrix**: Full confusion matrix statistics (TP, TN, FP, FN) from the official Phase 2 audit.
- **Architectural Rationale**: Detailed academic justification explaining why XGBoost was chosen as production default over Random Forest.

### 5. Prediction Playground
- **Single Flow Form**: Full 42-feature input form categorized into 4 tabs (Basic, TCP Dynamics, Content, Connection Counts) with preset loaders and client-side validation.
- **Real-Time Outcome Card**: Displays predicted class (Normal / Attack), confidence probability gauge, and fine-grained latency breakdown (preprocessing ms, inference ms, total ms).
- **Batch CSV Upload**: In-browser CSV file parsing with PapaParse, automatic leakage exclusion (`label`, `attack_cat`, `id`), preview table, batch classification via API, and annotated CSV download.

### 6. Settings
- **Backend Connection Configuration**: Change or reset the API Base URL with in-browser persistence (defaults to same-origin `/api/v1` via Vite proxy in dev and Nginx in Docker).
- **Interactive Ping**: Live latency probe testing backend connectivity.
- **Model Engine Selection**: Global selector switching the active 42-feature UNSW-NB15 classifier across queries.
- **Polling Preferences**: Auto-refresh rate (5s, 10s, 30s, or manual).
- **Cache Management**: One-click clear of ephemeral session history.

### 7. Academic Showcase (`/academic`)
- **Project Abstract & Citation Overview**: Highlights the Course Code `BCS586` research context, IEEE references, faculty supervision, and development team.

### Global UX & Productivity Features
- **Command Palette (`⌘K` / `Ctrl+K`)**: Instant page navigation, model switching, and action dispatch.
- **Keyboard Shortcuts Modal (`?`)**: Quick reference for page hotkeys (`1`–`7`), manual refresh (`R`), and modal dismissal (`ESC`).
- **First-Run Onboarding Tour**: Guided modal introducing dashboard workflows to new SOC operators.

---

## 3. Technology Stack

- **Runtime**: Node.js v20+ (tested on Node.js v22)
- **Framework**: React 18 with TypeScript 5
- **Build Tool**: Vite 6 (sub-2-second production compilation)
- **Styling**: Tailwind CSS 3.4 with custom cybersecurity theme
- **Charts**: Recharts 2.15 (Donut, Area, and Bar charts)
- **Icons**: Lucide React
- **CSV Parser**: PapaParse 5.5

---

## 4. Setup & Running the Dashboard

### Prerequisites
1. Ensure the NetShield FastAPI backend is running:
   ```bash
   uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Install Dependencies
```bash
cd frontend
npm install
```

### Start Development Server
```bash
npm run dev
```
Open [http://localhost:3001](http://localhost:3001) in your web browser (`vite.config.ts` runs with `strictPort: true` and proxies `/api` requests to `NETSHIELD_PROXY_TARGET`, defaulting to `http://127.0.0.1:8000`).

### Build Production Bundle
```bash
npm run build
```
Compiled production assets will be output to `frontend/dist/`.

### Lint & Run Automated Tests
```bash
# TypeScript typecheck + ESLint
npm run lint

# Run the 20 frontend contract & production-bundle verification tests
npm test

# Optional: run headless Chrome verification of the Capture Monitor UI
npm run test:capture
```

---

## 5. Environment Variables & API Proxy

Create a `.env` file in `frontend/` (optional):
```bash
VITE_API_URL=http://localhost:8000
```
If `VITE_API_URL` is not specified, `DEFAULT_API_URL` defaults to an empty string (`""`), routing API requests through the same-origin `/api/v1` reverse proxy:
- **Vite Development Server (`npm run dev`):** Proxies `/api/*` to `NETSHIELD_PROXY_TARGET` (default `http://127.0.0.1:8000`).
- **Docker / Production Nginx (`nginx.conf`):** Proxies `/api/` to `http://backend:8000`.

Users can also override the API Base URL at runtime on the **Settings** page (persisted to `localStorage`).

---

## 6. Defensive Security & Anti-Leakage Rules

- **Zero Data Leakage Boundary**: The frontend schema strictly prohibits `id`, `attack_cat`, and `label` in single-flow and batch prediction payloads. In CSV uploads, any detected leakage columns are automatically stripped prior to API dispatch.
- **Real Telemetry**: No simulated numbers or random number generators are used for statistics. All metrics reflect actual backend API responses (`GET /api/v1/statistics`, `GET /api/v1/predictions/recent`, and `/api/v1/capture/*`).
- **Telemetry & Capture Persistence**: UI flow session history is stored in browser `sessionStorage`, while host packet capture and PCAP replay flows submitted via `/api/v1/capture/flows` are persisted on the backend in `$NETSHIELD_STATE_DIR/predictions.sqlite`.
