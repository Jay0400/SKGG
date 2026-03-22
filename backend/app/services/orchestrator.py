"""
main.py
=======
SKGG Pipeline Orchestrator

Runs all 7 phases in sequence:
  Phase 1: Data Generation    (01_generate_data.py)
  Phase 2a: Chunking          (02_chunking.py)
  Phase 2b: Semantic Reasoning (03_semantic_reasoning.py)
  Phase 2c: Cluster Synthesis  (04_cluster_synthesis.py)
  Phase 2d: Graph Enrichment   (05_graph_enrichment.py)
  Phase 3a: Visualization      (06_visualization.py)
  Phase 3b: Evaluation         (07_evaluation.py)

Usage:
    python main.py              # Full pipeline (requires OPENAI_API_KEY)
    python main.py --skip-llm   # Full pipeline using rule-based fallback (no API key needed)
    python main.py --skip-data  # Skip data generation (use existing data files)
"""

import sys
import os
import time
import io

# Force UTF-8 output on Windows to avoid cp1252 encoding errors
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ── Helpers ───────────────────────────────────────────────────────────────────
DIVIDER = "-" * 70


def section(title: str):
    print(f"\n{DIVIDER}")
    print(f"  {title}")
    print(DIVIDER)


def elapsed(t0: float) -> str:
    s = time.time() - t0
    return f"{s:.1f}s"


def check_dependencies():
    """Check and report missing packages before starting."""
    required = {
        "networkx": "networkx",
        "pandas": "pandas",
        "numpy": "numpy",
        "sklearn": "scikit-learn",
        "matplotlib": "matplotlib",
    }
    optional = {
        "pyvis": "pyvis",
        "openai": "openai",
        "dotenv": "python-dotenv",
    }
    missing_required = []
    missing_optional = []

    for module, pkg in required.items():
        try:
            __import__(module)
        except ImportError:
            missing_required.append(pkg)

    for module, pkg in optional.items():
        try:
            __import__(module)
        except ImportError:
            missing_optional.append(pkg)

    if missing_required:
        print(f"\n[ERROR] Missing REQUIRED packages: {', '.join(missing_required)}")
        print(f"  Install with: pip install {' '.join(missing_required)}")
        sys.exit(1)

    if missing_optional:
        print(f"\n[WARN]  Missing optional packages: {', '.join(missing_optional)}")
        print(f"  Install with: pip install {' '.join(missing_optional)}")
        print("  Continuing with fallbacks ...\n")


# ── Main Pipeline ─────────────────────────────────────────────────────────────
def main():
    skip_llm = "--skip-llm" in sys.argv
    skip_data = "--skip-data" in sys.argv

    print("\n" + "=" * 70)
    print("  SUPER KNOWLEDGE GRAPH GENERATION (SKGG) — Pipeline")
    print(f"  Mode: {'Rule-Based (--skip-llm)' if skip_llm else 'LLM-Enabled (GPT-4o-mini)'}")
    print("=" * 70)

    check_dependencies()
    pipeline_start = time.time()

    # ── Shared import helper ───────────────────────────────────────────────────
    def load_module(filename: str, module_name: str):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            module_name,
            os.path.join(os.path.dirname(__file__), filename)
        )
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    # ── Phase 1: Data Generation ──────────────────────────────────────────────
    if not skip_data:
        section("PHASE 1 | Data Generation")
        t0 = time.time()
        m01 = load_module("01_generate_data.py", "generate_data")
        m01.main()
        print(f"  {elapsed(t0)}")
    else:
        print("\n[SKIP] Phase 1 - using existing data files")

    # ── Phase 2a: Chunking ────────────────────────────────────────────────────
    section("PHASE 2a | Chunking")
    t0 = time.time()
    m02 = load_module("02_chunking.py", "chunking")
    chunks = m02.main(return_chunks=True)
    print(f"  {elapsed(t0)}")

    # ── Phase 2b: Semantic Reasoning ──────────────────────────────────────────
    section("PHASE 2b | Semantic Reasoning")
    t0 = time.time()
    m03 = load_module("03_semantic_reasoning.py", "semantic_reasoning")
    concepts = m03.main(use_llm=not skip_llm, chunks=chunks)
    print(f"  {elapsed(t0)}")

    # ── Phase 2c: Cluster Synthesis ───────────────────────────────────────────
    section("PHASE 2c | Cluster Synthesis")
    t0 = time.time()
    m04 = load_module("04_cluster_synthesis.py", "cluster_synthesis")
    clusters = m04.main(concepts=concepts)
    print(f"  {elapsed(t0)}")

    # ── Phase 2d: Graph Enrichment ────────────────────────────────────────────
    section("PHASE 2d | Graph Enrichment")
    t0 = time.time()
    m05 = load_module("05_graph_enrichment.py", "graph_enrichment")
    G = m05.main(concepts=concepts, clusters=clusters)
    print(f"  {elapsed(t0)}")

    # ── Phase 3a: Visualization ───────────────────────────────────────────────
    section("PHASE 3a | Visualization")
    t0 = time.time()
    m06 = load_module("06_visualization.py", "visualization")
    html_path, png_path = m06.main(G=G)
    print(f"  {elapsed(t0)}")

    # ── Phase 3b: Evaluation ──────────────────────────────────────────────────
    section("PHASE 3b | Evaluation & Metrics")
    t0 = time.time()
    m07 = load_module("07_evaluation.py", "evaluation")
    metrics = m07.main(G=G)
    print(f"  {elapsed(t0)}")

    # ── Summary ───────────────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("  ✅  PIPELINE COMPLETE")
    print(f"  Total time: {elapsed(pipeline_start)}")
    print("=" * 70)
    print("\n  Output files:")
    outputs = [
        ("data/ontology.json",            "Baseline ontology"),
        ("data/service_tickets.csv",       "120-row synthetic dataset"),
        ("outputs/chunks.json",            "Issue + Resolution chunks"),
        ("outputs/foundational_concepts.json", "Extracted entity concepts"),
        ("outputs/clusters.json",          "Cluster definitions"),
        ("outputs/skg_graph.graphml",      "Final SKG graph (GraphML)"),
        ("outputs/skg_visualization.html", "Interactive graph (open in browser)"),
        ("outputs/skg_visualization.png",  "Static graph image"),
        ("outputs/metrics_report.txt",     "SKG vs Keyword evaluation report"),
        ("outputs/metrics.json",           "Evaluation metrics (JSON)"),
        ("scope_assumptions.md",           "Scope & Assumptions document"),
    ]
    for fname, desc in outputs:
        fpath = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), fname)
        exists = "✓" if os.path.exists(fpath) else "✗"
        print(f"  [{exists}] {fname:<45} {desc}")

    print(f"\n  Open the interactive graph:")
    if html_path:
        print(f"    {html_path}")
    print()


if __name__ == "__main__":
    main()
