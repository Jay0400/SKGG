"""
03_semantic_reasoning.py
========================
Phase 2b: Semantic Reasoning via LLM Integration

Uses GPT-4o-mini (or a rule-based fallback) to extract "Foundational Concepts"
from each chunk pair. Output is a list of triples:
    {entity, entity_type, related_entity, relationship, confidence, ticket_id}

LLM mode:   Set OPENAI_API_KEY environment variable (or .env file).
Fallback:   Pass --skip-llm or call with use_llm=False for rule-based extraction.
"""

import os
import json
import re
import time
from typing import List, Dict, Optional

OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")
os.makedirs(OUTPUTS_DIR, exist_ok=True)

# ──────────────────────────────────────────────────────────────────────────────
# Rule-based fallback patterns
# ──────────────────────────────────────────────────────────────────────────────
KEYWORD_ENTITY_MAP = {
    # Hardware
    "DL380": "Hardware_Component",
    "DL380_Gen10": "Hardware_Component",
    "DL380 Gen10": "Hardware_Component",
    "DIMM": "Hardware_Component",
    "DIMM_Module": "Hardware_Component",
    "RAID_Controller": "Hardware_Component",
    "RAID Controller": "Hardware_Component",
    "NIC": "Hardware_Component",
    "PSU": "Hardware_Component",
    "CPU": "Hardware_Component",
    "Motherboard": "Hardware_Component",
    "SSD": "Hardware_Component",
    "iLO": "Hardware_Component",
    # Issues
    "Memory_Error": "Service_Issue",
    "Memory Error": "Service_Issue",
    "ECC": "Service_Issue",
    "RAID_Failure": "Service_Issue",
    "RAID Failure": "Service_Issue",
    "Network_Timeout": "Service_Issue",
    "Network Timeout": "Service_Issue",
    "Thermal_Shutdown": "Service_Issue",
    "Boot_Failure": "Service_Issue",
    "Power_Issue": "Service_Issue",
    "Service_Unavailable": "Service_Issue",
    "Firmware_Corruption": "Service_Issue",
    # Error codes
    "Error 503": "Error_Code",
    "Error_503": "Error_Code",
    "Error 500": "Error_Code",
    "Error_500": "Error_Code",
    "Error 504": "Error_Code",
    "Error_504": "Error_Code",
    "Error 408": "Error_Code",
    "Error_408": "Error_Code",
    "Error 502": "Error_Code",
    "POST_511": "Error_Code",
    "POST 511": "Error_Code",
    "IML_1780": "Error_Code",
    "SEL_DIMM_CE": "Error_Code",
    "BSOD": "Error_Code",
    "iLO_Alert_2048": "Error_Code",
    # Resolutions
    "DIMM_Module_Replacement": "Resolution_Action",
    "DIMM Module Replacement": "Resolution_Action",
    "RAID_Card_Replacement": "Resolution_Action",
    "RAID Card Replacement": "Resolution_Action",
    "NIC_Driver_Update": "Resolution_Action",
    "NIC Driver Update": "Resolution_Action",
    "Firmware_Update": "Resolution_Action",
    "Firmware Update": "Resolution_Action",
    "PSU_Replacement": "Resolution_Action",
    "PSU Replacement": "Resolution_Action",
    "OS_Reinstall": "Resolution_Action",
    "Server_Restart": "Resolution_Action",
    "Thermal_Cleaning": "Resolution_Action",
    "iLO_Reset": "Resolution_Action",
    "RAID_Rebuild": "Resolution_Action",
}

RESOLUTION_TO_ISSUE = {
    "DIMM_Module_Replacement": ("Memory_Error", "resolves", 0.95),
    "RAID_Card_Replacement": ("RAID_Failure", "resolves", 0.92),
    "NIC_Driver_Update": ("Network_Timeout", "resolves", 0.88),
    "Firmware_Update": ("Firmware_Corruption", "resolves", 0.80),
    "PSU_Replacement": ("Power_Issue", "resolves", 0.90),
    "OS_Reinstall": ("Boot_Failure", "resolves", 0.85),
    "Server_Restart": ("Service_Unavailable", "resolves", 0.70),
    "Thermal_Cleaning": ("Thermal_Shutdown", "resolves", 0.88),
    "iLO_Reset": ("iLO_Unreachable", "resolves", 0.90),
    "RAID_Rebuild": ("RAID_Failure", "resolves", 0.85),
}

ERROR_TO_ISSUE = {
    "Error 503": ("Service_Unavailable", "indicates", 0.90),
    "Error_503": ("Service_Unavailable", "indicates", 0.90),
    "Error 500": ("RAID_Failure", "indicates", 0.75),
    "Error_500": ("RAID_Failure", "indicates", 0.75),
    "Error 504": ("Network_Timeout", "indicates", 0.88),
    "Error_504": ("Network_Timeout", "indicates", 0.88),
    "POST_511": ("Memory_Error", "indicates", 0.95),
    "SEL_DIMM_CE": ("Memory_Error", "indicates", 0.95),
    "IML_1780": ("RAID_Failure", "indicates", 0.93),
    "iLO_Alert_2048": ("Thermal_Shutdown", "indicates", 0.80),
}


def _detect_entities(text: str) -> Dict[str, str]:
    """Detect known entities in a text block using keyword matching."""
    found = {}
    for keyword, etype in KEYWORD_ENTITY_MAP.items():
        if keyword in text:
            # Normalise entity ID
            entity_id = keyword.replace(" ", "_")
            found[entity_id] = etype
    return found


def rule_based_extraction(chunks: List[Dict]) -> List[Dict]:
    """
    Rule-based fallback extractor — deterministic, no API calls required.

    For each chunk pair:
      1. Detect entities in issue_chunk
      2. Detect entities in resolution_chunk
      3. Link error_codes → issues (ERROR_TO_ISSUE)
      4. Link resolutions → issues (RESOLUTION_TO_ISSUE)
      5. Link hardware component → issue (co-occurrence heuristic)
    """
    concepts = []

    for chunk in chunks:
        tid = chunk["ticket_id"]
        issue_text = chunk["issue_chunk"]
        res_text = chunk["resolution_chunk"]
        full_text = issue_text + "\n" + res_text

        # Entities in issue
        issue_entities = _detect_entities(issue_text)
        res_entities = _detect_entities(res_text)
        all_entities = {**issue_entities, **res_entities}

        # Error code → issue relationships
        for err_kw, (issue_id, rel, conf) in ERROR_TO_ISSUE.items():
            if err_kw in full_text:
                concepts.append({
                    "ticket_id": tid,
                    "entity": err_kw.replace(" ", "_"),
                    "entity_type": "Error_Code",
                    "related_entity": issue_id,
                    "relationship": rel,
                    "confidence": conf
                })

        # Resolution → issue relationships
        for res_kw, (issue_id, rel, conf) in RESOLUTION_TO_ISSUE.items():
            if res_kw in res_text:
                concepts.append({
                    "ticket_id": tid,
                    "entity": res_kw,
                    "entity_type": "Resolution_Action",
                    "related_entity": issue_id,
                    "relationship": rel,
                    "confidence": conf
                })

        # Hardware ↔ issue co-occurrence (heuristic)
        hw_entities = {e: t for e, t in all_entities.items() if t == "Hardware_Component"}
        issue_entities_only = {e: t for e, t in all_entities.items() if t == "Service_Issue"}
        for hw in hw_entities:
            for iss in issue_entities_only:
                concepts.append({
                    "ticket_id": tid,
                    "entity": hw,
                    "entity_type": "Hardware_Component",
                    "related_entity": iss,
                    "relationship": "exhibits",
                    "confidence": 0.70
                })

        # Resolution → hardware (co-occurrence)
        res_actions = {e: t for e, t in res_entities.items() if t == "Resolution_Action"}
        for ra in res_actions:
            for hw in hw_entities:
                concepts.append({
                    "ticket_id": tid,
                    "entity": hw,
                    "entity_type": "Hardware_Component",
                    "related_entity": ra,
                    "relationship": "resolved_by",
                    "confidence": 0.72
                })

    return concepts


# ──────────────────────────────────────────────────────────────────────────────
# LLM mode
# ──────────────────────────────────────────────────────────────────────────────
LLM_SYSTEM_PROMPT = """You are a Knowledge Engineering expert. Extract structured relationships from IT service ticket chunks.

For each ticket chunk pair provided, extract a list of relationship triples in JSON format.

Output ONLY valid JSON — a list of objects with these exact keys:
[
  {
    "ticket_id": "<id>",
    "entity": "<entity name, use underscores>",
    "entity_type": "<one of: Hardware_Component, Service_Issue, Error_Code, Resolution_Action>",
    "related_entity": "<entity name, use underscores>",
    "relationship": "<verb phrase>",
    "confidence": <float 0.0-1.0>
  }
]

Rules:
- Focus on hardware components, error codes, service issues, and resolution actions.
- Use consistent entity names with underscores (e.g., DL380_Gen10, DIMM_Module).
- confidence = how certain you are of this relationship based on the text.
- Extract 3-8 triples per ticket. Do not hallucinate; only extract what is evident from the text.
"""


def llm_extraction(chunks: List[Dict], batch_size: int = 10) -> List[Dict]:
    """
    Extract foundational concepts using GPT-4o-mini.

    Processes chunks in batches of `batch_size`. Each batch is a single API call
    containing multiple ticket chunk pairs formatted as a JSON array.
    """
    try:
        from openai import OpenAI
    except ImportError:
        print("[!] openai package not installed. Falling back to rule-based extraction.")
        return rule_based_extraction(chunks)

    # Load .env if present
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))
    except ImportError:
        pass

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("sk-your"):
        print("[!] OPENAI_API_KEY not set. Falling back to rule-based extraction.")
        return rule_based_extraction(chunks)

    client = OpenAI(api_key=api_key)
    all_concepts = []

    batches = [chunks[i:i + batch_size] for i in range(0, len(chunks), batch_size)]
    print(f"[LLM] Processing {len(chunks)} chunks in {len(batches)} batches (size={batch_size})")

    for b_idx, batch in enumerate(batches):
        # Format batch as JSON string for the prompt
        batch_input = json.dumps([
            {
                "ticket_id": c["ticket_id"],
                "issue_chunk": c["issue_chunk"],
                "resolution_chunk": c["resolution_chunk"]
            }
            for c in batch
        ], indent=2)

        user_msg = f"Extract relationships from these {len(batch)} service ticket chunks:\n\n{batch_input}"

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": LLM_SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=4096
            )
            raw = response.choices[0].message.content
            parsed = json.loads(raw)

            # Handle both list and dict-wrapped responses
            if isinstance(parsed, list):
                batch_concepts = parsed
            elif isinstance(parsed, dict):
                # Try common wrapper keys
                for key in ["relationships", "triples", "concepts", "results", "data"]:
                    if key in parsed:
                        batch_concepts = parsed[key]
                        break
                else:
                    batch_concepts = list(parsed.values())[0] if parsed else []
            else:
                batch_concepts = []

            all_concepts.extend(batch_concepts)
            print(f"    Batch {b_idx + 1}/{len(batches)}: extracted {len(batch_concepts)} concepts")

        except Exception as e:
            print(f"    [!] Batch {b_idx + 1} failed ({e}). Using rule-based for this batch.")
            all_concepts.extend(rule_based_extraction(batch))

        # Rate limit buffer
        if b_idx < len(batches) - 1:
            time.sleep(0.5)

    return all_concepts


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────
def analyze_single_ticket(text: str, use_llm: bool = True) -> Dict:
    """Analyze a single ticket string and return extracted entities/resolution."""
    # Create a dummy chunk structure for the extractors
    chunk = {
        "ticket_id": "LIVE-" + str(int(time.time())),
        "issue_chunk": text,
        "resolution_chunk": ""  # No resolution yet
    }
    
    if use_llm:
        concepts = llm_extraction([chunk])
    else:
        concepts = rule_based_extraction([chunk])
        
    # Summarize the findings for the UI
    issues = [c["related_entity"] for c in concepts if c["entity_type"] == "Service_Issue" or c["relationship"] == "indicates"]
    resolutions = [c["related_entity"] for c in concepts if c["entity_type"] == "Resolution_Action" or c["relationship"] == "resolved_by"]
    
    # Simple logic to pick the most likely resolution
    res_summary = "Further investigation required."
    if resolutions:
        res_summary = resolutions[0].replace("_", " ")
    elif concepts:
        # Try to find anything related to the issues found
        for c in concepts:
            if c["relationship"] == "resolves":
                res_summary = c["entity"].replace("_", " ")
                break

    return {
        "ticket_id": chunk["ticket_id"],
        "concepts": concepts,
        "suggested_resolution": res_summary
    }


def main(use_llm: bool = True, chunks: Optional[List[Dict]] = None) -> List[Dict]:
    # Load chunks if not passed directly
    if chunks is None:
        chunks_path = os.path.join(OUTPUTS_DIR, "chunks.json")
        if not os.path.exists(chunks_path):
            print("[!] chunks.json not found. Run 02_chunking.py first.")
            return []
        with open(chunks_path, "r", encoding="utf-8") as f:
            chunks = json.load(f)

    print(f"[*] Semantic reasoning on {len(chunks)} chunks (LLM={'enabled' if use_llm else 'disabled – rule-based'})")

    if use_llm:
        concepts = llm_extraction(chunks)
    else:
        concepts = rule_based_extraction(chunks)

    # Persist
    out_path = os.path.join(OUTPUTS_DIR, "foundational_concepts.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(concepts, f, indent=2, ensure_ascii=False)

    print(f"[✓] Foundational concepts saved → {out_path}")
    print(f"    Total concepts extracted: {len(concepts)}")

    return concepts


if __name__ == "__main__":
    import sys
    use_llm = "--skip-llm" not in sys.argv
    main(use_llm=use_llm)
