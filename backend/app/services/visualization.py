"""
06_visualization.py
===================
Phase 3a: Graph Visualization

Generates two visual outputs:
  1. outputs/skg_visualization.html  — interactive pyvis graph
  2. outputs/skg_visualization.png   — static matplotlib graph

Color coding:
  Blue   → Hardware_Component
  Orange → Service_Issue
  Red    → Error_Code
  Green  → Resolution_Action
  Gold   → Cluster node
  Grey   → Unknown
"""

import os
import json
from typing import Optional

OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")
DATA_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "data")

NODE_COLORS = {
    "Hardware_Component": "#4a90d9",
    "Service_Issue":      "#e67e22",
    "Error_Code":         "#e74c3c",
    "Resolution_Action":  "#27ae60",
    "Cluster":            "#f1c40f",
    "Unknown":            "#95a5a6",
}

LEGEND_LABELS = {
    "#4a90d9": "Hardware Component",
    "#e67e22": "Service Issue",
    "#e74c3c": "Error Code",
    "#27ae60": "Resolution Action",
    "#f1c40f": "Cluster Node",
    "#95a5a6": "Unknown",
}


def _load_graph():
    import networkx as nx
    path = os.path.join(OUTPUTS_DIR, "skg_graph.graphml")
    if not os.path.exists(path):
        raise FileNotFoundError("[!] skg_graph.graphml not found. Run 05_graph_enrichment.py first.")
    return nx.read_graphml(path)


# ──────────────────────────────────────────────────────────────────────────────
# pyvis Interactive HTML
# ──────────────────────────────────────────────────────────────────────────────
def generate_pyvis(G):
    try:
        from pyvis.network import Network
    except ImportError:
        print("[!] pyvis not installed. Skipping HTML visualization. Run: pip install pyvis")
        return None

    net = Network(
        height="860px",
        width="100%",
        bgcolor="#1a1a2e",
        font_color="#ecf0f1",
        directed=True,
        notebook=False
    )
    net.set_options("""
    {
      "physics": {
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 120,
          "springConstant": 0.04,
          "damping": 0.12
        },
        "stabilization": {"iterations": 200}
      },
      "edges": {
        "arrows": {"to": {"enabled": true, "scaleFactor": 0.6}},
        "smooth": {"type": "curvedCW", "roundness": 0.2},
        "font": {"size": 9, "color": "#bdc3c7", "strokeWidth": 0}
      },
      "nodes": {
        "font": {"size": 12, "bold": true}
      },
      "interaction": {
        "hover": true,
        "tooltipDelay": 100,
        "navigationButtons": true
      }
    }
    """)

    for node, data in G.nodes(data=True):
        ntype = data.get("type", "Unknown")
        color = NODE_COLORS.get(ntype, NODE_COLORS["Unknown"])
        size = 35 if ntype == "Cluster" else 22
        label = data.get("label", node)
        # Truncate long labels
        display_label = label if len(label) <= 24 else label[:21] + "…"

        tooltip = (
            f"<b>{label}</b><br>"
            f"Type: {ntype}<br>"
            f"Source: {data.get('source', 'N/A')}"
        )
        if data.get("members"):
            members_str = data["members"]
            if isinstance(members_str, str):
                tooltip += f"<br>Members: {members_str[:80]}..."

        net.add_node(
            node,
            label=display_label,
            color={"background": color, "border": "#ffffff",
                   "highlight": {"background": "#ffffff", "border": color}},
            size=size,
            title=tooltip,
            borderWidth=2 if ntype == "Cluster" else 1,
            shadow=True
        )

    for src, tgt, data in G.edges(data=True):
        rel = data.get("relationship", "related_to")
        conf = float(data.get("confidence", 0.5))
        count = int(data.get("count", 1))
        edge_source = data.get("source", "unknown")

        width = 1 + conf * 3  # wider = more confident
        if edge_source == "cluster_member":
            color = "#555577"
            dashes = True
        elif edge_source == "inferred":
            color = "#f39c12"
            dashes = False
        else:
            color = "#5d6d7e"
            dashes = False

        tooltip = (
            f"<b>{rel}</b><br>"
            f"Confidence: {conf:.2f}<br>"
            f"Count: {count}<br>"
            f"Source: {edge_source}"
        )
        net.add_edge(
            src, tgt,
            title=tooltip,
            label=rel if edge_source != "cluster_member" else "",
            color=color,
            width=width,
            dashes=dashes
        )

    out_path = os.path.join(OUTPUTS_DIR, "skg_visualization.html")
    net.save_graph(out_path)
    print(f"[✓] Interactive HTML graph → {out_path}")
    return out_path


# ──────────────────────────────────────────────────────────────────────────────
# matplotlib Static PNG
# ──────────────────────────────────────────────────────────────────────────────
def generate_matplotlib(G):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import networkx as nx

    # Filter out cluster_member edges for cleaner view — show them differently
    # Separate cluster nodes from regular nodes
    cluster_nodes = [n for n, d in G.nodes(data=True) if d.get("type") == "Cluster"]
    regular_nodes = [n for n in G.nodes() if n not in cluster_nodes]

    fig, ax = plt.subplots(figsize=(22, 16), facecolor="#1a1a2e")
    ax.set_facecolor("#1a1a2e")
    ax.set_title(
        "Super Knowledge Graph — Server Failure Pattern Analysis",
        fontsize=18, fontweight="bold", color="#ecf0f1", pad=20
    )

    # Layout: spring layout with seed for reproducibility
    pos = nx.spring_layout(G, seed=42, k=2.2, iterations=80)

    # Keep only non-cluster-member edges for the main drawing
    inferred_edges = [(s, t) for s, t, d in G.edges(data=True)
                      if d.get("source") in ("inferred", "ontology")]
    cluster_member_edges = [(s, t) for s, t, d in G.edges(data=True)
                            if d.get("source") == "cluster_member"]

    # Node colors
    node_color_list_regular = [
        NODE_COLORS.get(G.nodes[n].get("type", "Unknown"), "#95a5a6")
        for n in regular_nodes
    ]
    node_size_regular = [
        500 for _ in regular_nodes
    ]

    node_color_list_cluster = [NODE_COLORS["Cluster"] for _ in cluster_nodes]
    node_size_cluster = [1200 for _ in cluster_nodes]

    # Draw cluster member edges (dashed, faint)
    nx.draw_networkx_edges(
        G, pos, edgelist=cluster_member_edges,
        edge_color="#444466", style="dashed", alpha=0.4,
        arrows=False, ax=ax
    )

    # Draw inferred / ontology edges
    # Colour by confidence: orange for inferred, grey for ontology
    inferred_only = [(s, t) for s, t, d in G.edges(data=True)
                     if d.get("source") == "inferred"]
    ontology_edges = [(s, t) for s, t, d in G.edges(data=True)
                      if d.get("source") == "ontology"]

    nx.draw_networkx_edges(
        G, pos, edgelist=ontology_edges,
        edge_color="#5d6d7e", width=1.5, alpha=0.7,
        arrows=True, arrowsize=12, ax=ax,
        connectionstyle="arc3,rad=0.08"
    )
    nx.draw_networkx_edges(
        G, pos, edgelist=inferred_only,
        edge_color="#f39c12", width=2.5, alpha=0.85,
        arrows=True, arrowsize=15, ax=ax,
        connectionstyle="arc3,rad=0.12"
    )

    # Draw regular nodes
    if regular_nodes:
        nx.draw_networkx_nodes(
            G, pos, nodelist=regular_nodes,
            node_color=node_color_list_regular,
            node_size=node_size_regular,
            alpha=0.9, ax=ax
        )

    # Draw cluster nodes (larger, prominent)
    if cluster_nodes:
        nx.draw_networkx_nodes(
            G, pos, nodelist=cluster_nodes,
            node_color=node_color_list_cluster,
            node_size=node_size_cluster,
            alpha=0.95, ax=ax,
            linewidths=2, edgecolors="#ffffff"
        )

    # Labels: shorten for readability
    labels = {}
    for n, d in G.nodes(data=True):
        raw = d.get("label", n)
        labels[n] = raw[:20] + "…" if len(raw) > 20 else raw

    nx.draw_networkx_labels(
        G, pos, labels=labels,
        font_size=7, font_color="#ecf0f1", ax=ax
    )

    # Edge labels for high-confidence inferred edges only
    edge_labels = {}
    for s, t, d in G.edges(data=True):
        if d.get("source") == "inferred" and float(d.get("confidence", 0)) >= 0.80:
            rel = d.get("relationship", "")
            conf = float(d.get("confidence", 0))
            edge_labels[(s, t)] = f"{rel}\n({conf:.2f})"

    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels,
        font_size=6, font_color="#f39c12", ax=ax,
        bbox=dict(boxstyle="round,pad=0.2", facecolor="#1a1a2e", alpha=0.7)
    )

    # Legend
    legend_patches = [
        mpatches.Patch(color=color, label=label)
        for color, label in LEGEND_LABELS.items()
    ]
    legend_patches.append(
        mpatches.Patch(color="#f39c12", label="Inferred Edge (orange)")
    )
    legend_patches.append(
        mpatches.Patch(color="#5d6d7e", label="Ontology Edge (grey)")
    )
    ax.legend(
        handles=legend_patches,
        loc="lower left",
        facecolor="#2c3e50",
        labelcolor="#ecf0f1",
        fontsize=9,
        framealpha=0.85
    )

    ax.axis("off")
    plt.tight_layout()

    out_path = os.path.join(OUTPUTS_DIR, "skg_visualization.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight", facecolor="#1a1a2e")
    plt.close()
    print(f"[✓] Static PNG graph → {out_path}")
    return out_path


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────
def main(G=None):
    if G is None:
        G = _load_graph()

    print(f"[*] Generating visualizations for graph with {G.number_of_nodes()} nodes, {G.number_of_edges()} edges ...")

    html_path = generate_pyvis(G)
    png_path = generate_matplotlib(G)

    return html_path, png_path


if __name__ == "__main__":
    main()
