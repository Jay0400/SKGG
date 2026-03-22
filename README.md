# Semantic Knowledge Graph Generator (SKGG)

An intelligent diagnostic engine that transforms unstructured IT service ticket data into a navigable **Semantic Knowledge Graph**, providing automated pattern recognition and self-service troubleshooting guides.

---

## 🚀 Key Features

### **Core Intelligence**
- **Semantic Reasoning Engine**: Leverages GPT-4o-mini to extract structured entities and relationships from raw service logs.
- **Knowledge Graph Enrichment**: Automatically builds weighted relationship graphs using NetworkX and Spacy.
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
- **Elastic Search**: Premium search/filtering across all ticket repositories with real-time feedback.

---

## 🛠️ Technology Stack

### **Backend Architecture**
- **FastAPI**: High-performance Python web framework for asynchronous API delivery.
- **SQLAlchemy & SQLite**: Structured persistence for ticket metadata and reasoning outputs.
- **NetworkX**: In-memory graph processing for relationship mapping and synthesis.
- **OpenAI GPT-4o-mini**: Core engine for semantic extraction and pattern synthesis.

### **Frontend Architecture**
- **React 18 + TypeScript**: Type-safe component architecture for a robust user interface.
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

### 1. Environment Setup
Clone the repository and create your configuration:

```bash
# Create and edit .env in the project root
OPENAI_API_KEY=your_key_here
```

### 2. Backend Initialization
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
python app.py  # Starts API at http://localhost:8000
```

### 3. Frontend Initialization
```bash
cd frontend
npm install
npm run dev  # Starts UI at http://localhost:5173
```

### 4. Direct Launch (PowerShell)
For convenience, use the included startup script:
```powershell
./start_app.ps1
```

---

## 📂 Project Structure

```
SKGG/
├── backend/               # FastAPI Application
│   ├── app/               # Core application logic
│   │   ├── api/           # Endpoint definitions
│   │   ├── db/            # SQLAlchemy models & migrations
│   │   └── services/      # Semantic reasoning & graph services
│   └── data/              # SQLite database & graph exports
├── frontend/              # React Application
│   ├── src/               
│   │   ├── pages/         # Dashboard, Graph, Hubs, AI Assistant
│   │   ├── components/    # Layout, Search, Navigation
│   │   └── index.css      # Premium Global Styles
│   └── public/            # Branded Assets (Favicon, Logos)
└── start_app.ps1          # Unified development startup script
```

---

## 🧭 Using the System
- **Step 1: Ingest Data**: Use the backend ingestion scripts to transform raw ticket CSVs into graph nodes.
- **Step 2: Explore Graph**: Navigate to the "Graph Explorer" to visualize failure modes and connections.
- **Step 3: Analyze Live**: Use the "Diagnostic Assistant" to enter new symptoms and get instant resolution data.
- **Step 4: Self-Service**: Click on any node or ticket ID to open a detailed resolution guide.

---

## 📜 License
Proprietary - Developed for SKGG Research & Development.
