"""
main.py
=======
FastAPI backend for the SKGG Application.
Serves generated JSON metrics, the enriched GraphML converted natively 
into a JSON node-link structure, and live Ticket/Chunk data from SQLite.
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import json
import os
import networkx as nx
from sqlalchemy.orm import Session

from backend.app.db.database import get_db, Base, engine
from backend.app.db.models import Chunk, Ticket

# Create tables if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SKGG Production API", version="1.1")

# Enable CORS for the local React dev server
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "outputs"))

def load_json_file(directory: str, filename: str):
    path = os.path.join(directory, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"File {filename} not found.")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/metrics")
def get_metrics():
    """Return the SKG evaluation metrics."""
    return load_json_file(OUTPUTS_DIR, "metrics.json")

@app.get("/api/tickets")
def get_tickets(db: Session = Depends(get_db)):
    """Return only processed historical chunks from the pipeline."""
    chunks = db.query(Chunk).all()
    if not chunks:
        try:
            return load_json_file(OUTPUTS_DIR, "chunks.json")
        except:
            return []
    
    return [
        {
            "ticket_id": c.ticket_id,
            "server_id": c.server_id,
            "pattern_label": c.pattern_label,
            "issue_chunk": c.issue_chunk,
            "resolution_chunk": c.resolution_chunk
        } for c in chunks
    ]

@app.get("/api/clusters")
def get_clusters():
    """Return the cluster synthesis definitions."""
    return load_json_file(OUTPUTS_DIR, "clusters.json")

from pydantic import BaseModel
from backend.app.services.semantic_reasoning import analyze_single_ticket

class LiveTicketRequest(BaseModel):
    subject: str
    description: str

@app.get("/api/tickets/manual")
def get_manual_tickets(db: Session = Depends(get_db)):
    """Return only manual timestamped entries."""
    tickets = db.query(Ticket).filter(Ticket.is_manual_entry == True).all()
    return tickets

@app.post("/api/tickets/analyze")
def analyze_ticket(req: LiveTicketRequest, db: Session = Depends(get_db)):
    """Analyze a new ticket in real-time and save it."""
    # Run semantic analysis
    analysis = analyze_single_ticket(req.subject + "\n" + req.description, use_llm=False)  # Defaulting to rule-based for speed/reliability in prototype
    
    # Try to find a pattern category from concepts
    pattern = "General Inquiry"
    if analysis["concepts"]:
        # Logic to pick the most likely issue entity
        issues = [c["related_entity"] for c in analysis["concepts"] if c["entity_type"] == "Service_Issue" or c["relationship"] == "indicates"]
        if issues:
            pattern = issues[0]

    # Save to DB
    new_ticket = Ticket(
        ticket_id=analysis["ticket_id"],
        subject=req.subject,
        description=req.description,
        resolution_summary=analysis["suggested_resolution"],
        pattern_category=pattern,
        is_manual_entry=True
    )
    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)
    
    return {
        "ticket": new_ticket,
        "suggested_resolution": analysis["suggested_resolution"],
        "concepts": analysis["concepts"],
        "pattern_category": pattern
    }

@app.post("/api/tickets/{ticket_id}/escalate")
def escalate_ticket(ticket_id: str, db: Session = Depends(get_db)):
    """Mark a ticket as high priority for manual intervention."""
    ticket = db.query(Ticket).filter(Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # We can mark it by appending to the subject or using a flag if we had one.
    # Let's assume we want to track escalation. 
    # For now, we'll update the resolution_summary to indicate escalation.
    ticket.resolution_summary = f"[ESCALATED] {ticket.resolution_summary}"
    db.commit()
    return {"status": "escalated", "ticket_id": ticket_id}


@app.get("/api/issues/{issue_id}")
def get_issue_guide(issue_id: str):
    """Retrieve self-service guidance for a specific issue from the graph."""
    graphml_path = os.path.join(OUTPUTS_DIR, "skg_graph.graphml")
    if not os.path.exists(graphml_path):
        raise HTTPException(status_code=404, detail="Graph not found.")
    
    G = nx.read_graphml(graphml_path)
    
    # Find the node
    if issue_id not in G:
        # 1. Try case-insensitive and underscore normalized
        normalized_id = issue_id.replace(" ", "_").lower()
        found = False
        for node in G.nodes():
            if node.lower() == normalized_id or G.nodes[node].get("label", "").lower() == issue_id.lower():
                issue_id = node
                found = True
                break
        
        # 2. Fallback: If still not found, try to find ANY node of type 'Service_Issue'
        if not found:
            issue_nodes = [n for n, d in G.nodes(data=True) if d.get("type") == "Service_Issue"]
            if issue_nodes:
                issue_id = issue_nodes[0]
            else:
                # 3. Last resort: Return a generic response instead of 404
                return {
                    "title": issue_id.replace("_", " "),
                    "type": "General Inquiry",
                    "symptoms": ["Multiple symptoms reported in ticket context."],
                    "potential_causes": ["System configuration mismatch", "Hardware status change"],
                    "resolutions": ["Review the Knowledge Graph explorer for related clusters.", "Perform a manual diagnostic check using the 'Diagnostic Assistant'."]
                }

    node_data = G.nodes[issue_id]
    
    # Extract symptoms (incoming 'indicates' edges) and resolutions (outgoing 'resolved_by' or incoming 'resolves')
    symptoms = []
    resolutions = []
    causes = []
    
    for u, v, d in G.edges(data=True):
        if v == issue_id:
            if d.get("relationship") == "indicates":
                symptoms.append(u.replace("_", " "))
            elif d.get("relationship") == "resolves":
                resolutions.append(u.replace("_", " "))
            elif d.get("relationship") == "exhibits":
                causes.append(u.replace("_", " "))
        if u == issue_id:
            if d.get("relationship") == "resolved_by":
                resolutions.append(v.replace("_", " "))
            elif d.get("relationship") == "indicates":
                # If this issue indicates something else (like an error code)
                pass

    return {
        "title": node_data.get("label", issue_id).replace("_", " "),
        "type": node_data.get("type", "Issue"),
        "symptoms": list(set(symptoms)) or ["N/A"],
        "potential_causes": list(set(causes)) or ["N/A"],
        "resolutions": list(set(resolutions)) or ["Contact support for further investigation."]
    }

@app.get("/api/graph")
def get_graph():
    """Parse GraphML and return JSON nodes/links structure."""
    graphml_path = os.path.join(OUTPUTS_DIR, "skg_graph.graphml")
    if not os.path.exists(graphml_path):
        raise HTTPException(status_code=404, detail="skg_graph.graphml not found.")
    
    # Load NetworkX graph
    G = nx.read_graphml(graphml_path)
    data = nx.node_link_data(G)
    
    nodes = []
    for node in data.get("nodes", []):
        n = dict(node)
        if "id" not in n:
            n["id"] = node.get("name", str(node))
            
        if "size" in n:
            n["val"] = float(n["size"]) / 5.0
        else:
            n["val"] = 8.0 if n.get("type") == "Cluster" else 3.0
            
        nodes.append(n)
        
    links = []
    for link in data.get("links", []):
        l = dict(link)
        l["confidence"] = float(l.get("confidence", 0.5))
        l["width"] = 1 + l["confidence"] * 3
        links.append(l)
        
    return {"nodes": nodes, "links": links}

if __name__ == "__main__":
    import uvicorn
    # Make sure we're in the right directory or python resolves imports
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
