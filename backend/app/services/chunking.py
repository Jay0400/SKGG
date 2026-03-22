"""
02_chunking.py
==============
Phase 2a: Chunking Logic

Aggregates raw service ticket fields into two distinct chunk types:
  - Issue Context Chunk:    Subject + Description + Error_Codes
  - Resolution Action Chunk: Resolution_Summary

These chunks are the primary inputs to the LLM semantic reasoning step.
"""

import os
import csv
import json
import sys
from typing import List, Dict

# Add root folder to sys.path to resolve backend.app imports
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from backend.app.db.database import SessionLocal
from backend.app.db.models import Ticket, Chunk

DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "data")
OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")
os.makedirs(OUTPUTS_DIR, exist_ok=True)


def load_tickets() -> List[Dict]:
    """Load service tickets from SQLite DB into a list of dicts."""
    db = SessionLocal()
    tickets = []
    try:
        db_tickets = db.query(Ticket).all()
        for t in db_tickets:
            tickets.append({
                "ticket_id": t.ticket_id,
                "server_id": t.server_id,
                "pattern_label": t.pattern_category,
                "Subject": t.subject,
                "Description": t.description,
                "Error_Codes": t.error_codes,
                "Resolution_Summary": t.resolution_summary
            })
    finally:
        db.close()
    return tickets


def create_issue_context_chunk(row: Dict) -> str:
    """
    Aggregate ticket fields into an 'Issue Context Chunk'.

    Structure:
        Subject: <Subject>
        Description: <Description>
        Error Codes: <Error_Codes>

    This chunk captures all symptoms observed during the incident.
    """
    subject = row.get("Subject", "").strip()
    description = row.get("Description", "").strip()
    error_codes = row.get("Error_Codes", "").strip()

    chunk = (
        f"Subject: {subject}\n"
        f"Description: {description}\n"
        f"Error Codes: {error_codes}"
    )
    return chunk


def create_resolution_chunk(row: Dict) -> str:
    """
    Aggregate ticket fields into a 'Resolution Action Chunk'.

    Structure:
        Resolution: <Resolution_Summary>

    This chunk captures the corrective actions taken.
    """
    resolution = row.get("Resolution_Summary", "").strip()
    return f"Resolution: {resolution}"


def chunk_tickets(tickets: List[Dict]) -> List[Dict]:
    """
    Process all tickets and return a list of chunk dicts.

    Each chunk dict contains:
        ticket_id         : original ticket identifier
        server_id         : server identifier
        issue_chunk       : Issue Context Chunk string
        resolution_chunk  : Resolution Action Chunk string
        pattern_label     : ground-truth pattern (for evaluation only)
    """
    chunks = []
    for row in tickets:
        issue_chunk = create_issue_context_chunk(row)
        resolution_chunk = create_resolution_chunk(row)
        chunks.append({
            "ticket_id": row.get("ticket_id", ""),
            "server_id": row.get("server_id", ""),
            "issue_chunk": issue_chunk,
            "resolution_chunk": resolution_chunk,
            "pattern_label": row.get("pattern_label", "")
        })
    return chunks


def main(return_chunks: bool = False):
    tickets = load_tickets()
    if not tickets:
        print("[!] No tickets found in SQLite database. Run 01_generate_data.py first.")
        return []

    chunks = chunk_tickets(tickets)
    
    # Store to Database
    db = SessionLocal()
    try:
        db.query(Chunk).delete()
        for c in chunks:
            db_chunk = Chunk(
                ticket_id=c["ticket_id"],
                server_id=c["server_id"],
                pattern_label=c["pattern_label"],
                issue_chunk=c["issue_chunk"],
                resolution_chunk=c["resolution_chunk"]
            )
            db.add(db_chunk)
        db.commit()
        print(f"[✓] Chunks persisted to SQLite → {db.query(Chunk).count()} rows")
    finally:
        db.close()

    # Persist chunks for downstream use
    out_path = os.path.join(OUTPUTS_DIR, "chunks.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"[✓] Chunking complete → {out_path}")
    print(f"    Total tickets chunked: {len(chunks)}")

    # Show a sample
    if chunks:
        sample = chunks[0]
        print(f"\n--- Sample Issue Context Chunk (ticket: {sample['ticket_id']}) ---")
        print(sample["issue_chunk"][:300], "...")
        print(f"\n--- Sample Resolution Chunk ---")
        print(sample["resolution_chunk"][:200], "...")

    if return_chunks:
        return chunks


if __name__ == "__main__":
    main()
