# Semantic Knowledge Graph Generator (SKGG)

An intelligent diagnostic engine that transforms unstructured IT service ticket data into a navigable **Semantic Knowledge Graph**, providing automated pattern recognition and self-service troubleshooting guides.

---

## 🚀 Key Features

### **Core Intelligence**
- **Semantic Reasoning Engine**: Leverages GPT-4o-mini to extract structured entities and relationships from raw service logs.
- **Knowledge Graph Enrichment**: Automatically builds weighted relationship graphs using NetworkX.
- **Cluster Synthesis**: Intelligent grouping of similar failure modes into "Foundational Concepts" for high-level technical analysis.
- **Diagnostic Assistant**: Real-time ticket submission interface that suggests immediate resolutions based on historical graph data.

### **Interactive Experience**
- **Graph Explorer**: 2D Force-directed visualization of technical entities and their semantic connections.
- **Intelligence Dashboard**: Real-time metrics on Graph Density, Modularity Scores, and Reasoning Confidence.
- **Unified Data Hubs**: Dedicated interfaces for historical "Extracted Data" and live "Manual Inquiries."
- **Self-Service Guides**: Dynamic resolution pages with symptom analysis, root cause identification, and escalation paths.

### **Operational Tools**
- **Automated Escalation**: Integrated priority review system for unresolved diagnostic sessions.
- **Premium UI**: Modern dark-mode interface with glassmorphism effects and Lucide React iconography.
- **Search & Filtering**: Instant search and filtering across all ticket views.

---

## 🛠️ Technology Stack

### **Backend Architecture**
- **FastAPI**: High-performance Python web framework for asynchronous API delivery.
- **SQLAlchemy & SQLite**: Structured persistence for ticket metadata and reasoning outputs.
- **NetworkX**: In-memory graph processing for relationship mapping and synthesis.
- **OpenAI GPT-4o-mini**: Core engine for semantic extraction and pattern synthesis.

### **Frontend Architecture**
- **React 19 + TypeScript**: Type-safe component architecture for a robust user interface.
- **Vite**: Modern frontend build tool for rapid development and optimized production bundles.
- **React Force Graph**: High-performance 2D graph visualization engine.
- **Vanilla CSS**: Custom premium styling with modern UI/UX tokens.

---

## 📋 Prerequisites

- **Python 3.10+** (Backend runtime)
- **Node.js 18+** (Frontend development & build)
- **OpenAI API Key** (Required for semantic reasoning features)

---

## ⚡ Quick Start

All commands run from the project root.

### 1. Environment Setup
```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

Optional, for LLM extraction: create `.env` in the project root.
```bash
OPENAI_API_KEY=your_key_here
```
Without a key the pipeline falls back to rule-based extraction.

### 2. Build the Knowledge Graph
```bash
python -m backend.app.services.orchestrator --skip-llm   # drop --skip-llm to use GPT-4o-mini
```
This generates the synthetic dataset, builds the graph and writes results to `outputs/`.

### 3. Start the API
```bash
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

### 4. Start the Frontend
```bash
cd frontend
npm install
npm run dev                     # UI at http://localhost:5173
```

### One-Step Launch (PowerShell)
After steps 1 and 2, start the API and frontend together:
```powershell
./start_app.ps1
```

### Pipeline Manager (optional)
A Streamlit UI to run the pipeline and view metrics:
```bash
streamlit run app.py
```

---

## 📂 Project Structure

```
SKGG/
├── backend/
│   └── app/
│       ├── main.py            # FastAPI endpoints
│       ├── db/                # SQLAlchemy models & SQLite setup
│       └── services/          # Pipeline: data, chunking, reasoning, clustering, graph, evaluation
├── data/                      # Synthetic tickets, ontology & SQLite database
├── frontend/                  # React + TypeScript (Vite)
│   └── src/
│       ├── pages/             # Dashboard, Graph, Hubs, AI Assistant
│       └── components/        # Layout & navigation
├── outputs/                   # Generated graph, clusters & metrics (created by the pipeline)
├── app.py                     # Streamlit pipeline manager
└── start_app.ps1              # Starts API + frontend
```

---

## 🧭 Using the System
- **Step 1: Build the Graph**: Run the pipeline (Quick Start step 2) to turn ticket data into graph nodes.
- **Step 2: Explore Graph**: Navigate to the "Graph Explorer" to visualize failure modes and connections.
- **Step 3: Analyze Live**: Use the "Diagnostic Assistant" to enter new symptoms and get instant resolution data.
- **Step 4: Self-Service**: Click on any node or ticket ID to open a detailed resolution guide.

---

## 📜 License
Proprietary - Developed for SKGG Research & Development.
