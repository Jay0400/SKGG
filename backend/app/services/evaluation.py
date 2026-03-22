"""
07_evaluation.py
================
Phase 3b: Performance Metrics — SKG vs Keyword Search

Compares relationship discovery between:
  1. Baseline Keyword Search: simple substring co-occurrence in raw CSV
  2. SKG Approach: edges in the enriched NetworkX graph

Metrics reported:
  - Total unique relationships found
  - Novel relationships (in SKG but NOT in baseline)
  - Coverage ratio (SKG / baseline)
  - Entity pair precision sample
"""

import os
import csv
import json
from collections import defaultdict
from typing import List, Dict, Set, Tuple

OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")
DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "data")

# ──────────────────────────────────────────────────────────────────────────────
# Keyword Search Baseline
# ──────────────────────────────────────────────────────────────────────────────
KEYWORDS = [
    # Hardware
    "DL380", "DIMM", "RAID_Controller", "RAID Controller", "NIC", "PSU", "CPU",
    "iLO", "SSD",
    # Issues
    "Memory_Error", "Memory Error", "RAID_Failure", "RAID Failure",
    "Network_Timeout", "Network Timeout", "Thermal_Shutdown", "Boot_Failure",
    "Power_Issue", "Service_Unavailable", "Firmware_Corruption",
    # Error codes
    "Error 503", "Error_503", "Error 500", "Error_500", "Error 504", "Error_504",
    "Error 408", "Error_408", "POST_511", "IML_1780", "SEL_DIMM_CE", "iLO_Alert_2048",
    # Resolutions
    "DIMM_Module_Replacement", "RAID_Card_Replacement", "NIC_Driver_Update",
    "Firmware_Update", "PSU_Replacement", "OS_Reinstall", "Server_Restart",
    "Thermal_Cleaning", "iLO_Reset", "RAID_Rebuild"
]


def _normalise(kw: str) -> str:
    return kw.replace(" ", "_").upper()


def keyword_search_relationships(csv_path: str) -> Set[Tuple[str, str]]:
    """
    Baseline: for each ticket, find all keyword co-occurrences.
    A 'relationship' here is simply any pair of keywords found in the same ticket text.
    Returns a set of (keyword_a, keyword_b) tuples representing discovered pairs.
    """
    found_pairs: Set[Tuple[str, str]] = set()

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            full_text = " ".join([
                row.get("Subject", ""),
                row.get("Description", ""),
                row.get("Resolution_Summary", ""),
                row.get("Error_Codes", "")
            ])
            present = [kw for kw in KEYWORDS if kw in full_text]
            # Symmetric pairs
            for i, kw1 in enumerate(present):
                for kw2 in present[i + 1:]:
                    pair = tuple(sorted([_normalise(kw1), _normalise(kw2)]))
                    found_pairs.add(pair)

    return found_pairs


# ──────────────────────────────────────────────────────────────────────────────
# SKG Edge Extraction
# ──────────────────────────────────────────────────────────────────────────────
def skg_relationships(G) -> Dict[Tuple[str, str], Dict]:
    """
    Extract all (src, tgt) entity pairs from the SKG graph.
    Excludes cluster-member edges for a fair comparison (those are structural, not semantic).
    Returns dict: {(src, tgt): edge_data}
    """
    pairs = {}
    for src, tgt, data in G.edges(data=True):
        if data.get("source") == "cluster_member":
            continue
        pair = (_normalise(src), _normalise(tgt))
        pairs[pair] = data
    return pairs


def skg_all_pairs_undirected(G) -> Set[Tuple[str, str]]:
    """Get undirected SKG pairs for comparison with baseline (which is symmetric)."""
    pairs = set()
    for src, tgt, data in G.edges(data=True):
        if data.get("source") == "cluster_member":
            continue
        pair = tuple(sorted([_normalise(src), _normalise(tgt)]))
        pairs.add(pair)
    return pairs


# ──────────────────────────────────────────────────────────────────────────────
# Metrics
# ──────────────────────────────────────────────────────────────────────────────
def compute_metrics(
    keyword_pairs: Set[Tuple[str, str]],
    skg_pairs: Set[Tuple[str, str]],
    skg_directed: Dict[Tuple[str, str], Dict],
    G
) -> Dict:
    novel_in_skg = skg_pairs - keyword_pairs
    in_both = skg_pairs & keyword_pairs
    only_keyword = keyword_pairs - skg_pairs

    # Cluster-bridging edges: edges where src or tgt is a Cluster node
    bridging_edges = [
        (s, t, d) for s, t, d in G.edges(data=True)
        if (G.nodes[s].get("type") == "Cluster" or G.nodes[t].get("type") == "Cluster")
        and d.get("source") != "cluster_member"
    ]

    # High-confidence novel relationships
    high_conf_novel = [
        (s, t, d) for (s, t), d in skg_directed.items()
        if tuple(sorted([_normalise(s), _normalise(t)])) in novel_in_skg
        and float(d.get("confidence", 0)) >= 0.80
    ]

    # Key relationship check
    key_rel_found = G.has_edge("DL380_Gen10", "DIMM_Module")
    key_rel_in_baseline = tuple(sorted(["DL380_GEN10", "DIMM_MODULE"])) in keyword_pairs

    return {
        "keyword_search": {
            "total_relationships": len(keyword_pairs),
            "description": "Symmetric co-occurrence pairs in raw ticket text"
        },
        "skg_approach": {
            "total_relationships": len(skg_pairs),
            "description": "Directed semantic edges in enriched Knowledge Graph (excl. cluster-member links)"
        },
        "comparison": {
            "novel_relationships_in_skg": len(novel_in_skg),
            "relationships_in_both": len(in_both),
            "only_in_keyword_baseline": len(only_keyword),
            "skg_discovery_ratio": round(len(skg_pairs) / max(len(keyword_pairs), 1), 3),
            "novel_ratio": round(len(novel_in_skg) / max(len(skg_pairs), 1), 3),
        },
        "cluster_analysis": {
            "cluster_bridging_edges": len(bridging_edges),
            "description": "Edges that cross cluster boundaries (connecting previously disconnected entities)"
        },
        "high_confidence_novel_relationships": len(high_conf_novel),
        "key_relationship": {
            "DL380_Gen10_to_DIMM_Module": {
                "found_in_skg": key_rel_found,
                "found_in_keyword_baseline": key_rel_in_baseline,
                "novel": key_rel_found and not key_rel_in_baseline,
                "relationship_type": "has_elevated_failure_rate",
                "confidence": G["DL380_Gen10"]["DIMM_Module"]["confidence"] if key_rel_found else None
            }
        },
        "sample_novel_relationships": [
            {"pair": list(p), "relationship": skg_directed.get(p, skg_directed.get((p[1], p[0]), {})).get("relationship", "N/A"),
             "confidence": skg_directed.get(p, skg_directed.get((p[1], p[0]), {})).get("confidence", 0)}
            for p in list(novel_in_skg)[:10]
        ]
    }


def generate_report(metrics: Dict, out_path: str):
    """Write a human-readable metrics report."""
    kw = metrics["keyword_search"]
    skg = metrics["skg_approach"]
    comp = metrics["comparison"]
    cl = metrics["cluster_analysis"]
    kr = metrics["key_relationship"]["DL380_Gen10_to_DIMM_Module"]

    lines = [
        "=" * 70,
        "  SKGG EVALUATION REPORT: SKG vs Keyword Baseline",
        "=" * 70,
        "",
        "1. RELATIONSHIP DISCOVERY COMPARISON",
        "-" * 40,
        f"  Keyword Search (baseline): {kw['total_relationships']:>6} relationships",
        f"    Method: {kw['description']}",
        "",
        f"  SKG Approach:              {skg['total_relationships']:>6} relationships",
        f"    Method: {skg['description']}",
        "",
        f"  SKG Discovery Ratio:       {comp['skg_discovery_ratio']:.3f}x  "
        f"(SKG found {comp['skg_discovery_ratio']:.1f}× as many relationships)",
        "",
        "2. NOVEL RELATIONSHIP DISCOVERY",
        "-" * 40,
        f"  Novel in SKG (not in baseline): {comp['novel_relationships_in_skg']:>5}",
        f"  Found in both approaches:        {comp['relationships_in_both']:>5}",
        f"  Only in keyword baseline:        {comp['only_in_keyword_baseline']:>5}",
        f"  Novel ratio (novel/SKG total):   {comp['novel_ratio']:.1%}",
        "",
        "3. CLUSTER ANALYSIS",
        "-" * 40,
        f"  Cluster-bridging edges:          {cl['cluster_bridging_edges']:>5}",
        f"  Explanation: {cl['description']}",
        f"  High-confidence novel rels (≥0.80 conf): {metrics['high_confidence_novel_relationships']:>3}",
        "",
        "4. KEY INFERRED RELATIONSHIP (Pattern A)",
        "-" * 40,
        f"  DL380_Gen10 → has_elevated_failure_rate → DIMM_Module",
        f"  Found in SKG:               {'YES ✓' if kr['found_in_skg'] else 'NO ✗'}",
        f"  Found in keyword baseline:  {'YES' if kr['found_in_keyword_baseline'] else 'NO (NOVEL)'}",
        f"  Novel (SKG-exclusive):      {'YES ✓' if kr['novel'] else 'NO'}",
        f"  Confidence:                 {kr['confidence']:.3f}" if kr['confidence'] else "  Confidence:   N/A",
        "",
        "5. SAMPLE NOVEL RELATIONSHIPS (up to 10)",
        "-" * 40,
    ]

    for i, r in enumerate(metrics["sample_novel_relationships"], 1):
        pair = r["pair"]
        rel = r.get("relationship", "N/A")
        conf = r.get("confidence", 0)
        lines.append(f"  {i:>2}. {pair[0]} ↔ {pair[1]}")
        lines.append(f"       relationship={rel}, confidence={conf}")

    lines += [
        "",
        "=" * 70,
        "  CONCLUSION",
        "=" * 70,
        f"  The SKG approach discovered {comp['novel_relationships_in_skg']} novel relationships",
        f"  that were not detectable by simple keyword co-occurrence search.",
        f"  This represents {comp['novel_ratio']:.0%} of all SKG edges being genuinely novel.",
        f"  The key inferred edge (DL380_Gen10 → DIMM_Module) was",
        f"  {'SUCCESSFULLY' if kr['novel'] else 'NOT'} discovered as a novel pattern.",
        "=" * 70,
    ]

    report_str = "\n".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report_str)

    print(report_str)
    return report_str


def main(G=None) -> Dict:
    if G is None:
        try:
            import networkx as nx
        except ImportError:
            raise ImportError("networkx required. Run: pip install networkx")
        graphml_path = os.path.join(OUTPUTS_DIR, "skg_graph.graphml")
        if not os.path.exists(graphml_path):
            raise FileNotFoundError("[!] skg_graph.graphml not found. Run 05_graph_enrichment.py first.")
        G = nx.read_graphml(graphml_path)

    csv_path = os.path.join(DATA_DIR, "service_tickets.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError("[!] service_tickets.csv not found. Run 01_generate_data.py first.")

    print("[*] Running evaluation: SKG vs Keyword Search ...")
    keyword_pairs = keyword_search_relationships(csv_path)
    skg_directed = skg_relationships(G)
    skg_pairs = skg_all_pairs_undirected(G)

    metrics = compute_metrics(keyword_pairs, skg_pairs, skg_directed, G)

    # Save JSON metrics
    metrics_json_path = os.path.join(OUTPUTS_DIR, "metrics.json")
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    # Generate text report
    report_path = os.path.join(OUTPUTS_DIR, "metrics_report.txt")
    print("\n" + "=" * 70)
    generate_report(metrics, report_path)
    print(f"\n[✓] Metrics JSON  → {metrics_json_path}")
    print(f"[✓] Metrics report → {report_path}")

    return metrics


if __name__ == "__main__":
    main()
