"""
04_cluster_synthesis.py
=======================
Phase 2c: Cluster Synthesis

Groups extracted entities into "Contextual Node Clusters" using:
  - OpenAI text-embedding-3-small embeddings  (if API key available)
  - TF-IDF + KMeans fallback                 (if no API key)

Output: outputs/clusters.json — a list of cluster dicts, each with:
    cluster_id      : int
    cluster_name    : str  (e.g. "DL380_Memory_Failure_Pattern")
    members         : list of unique entity names
    top_entity_pair : the two most frequent entities (for naming)
    centroid_label  : canonical cluster label
"""

import os
import json
import re
from collections import Counter
from typing import List, Dict, Tuple

import numpy as np

OUTPUTS_DIR = os.path.join(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")), "outputs")
os.makedirs(OUTPUTS_DIR, exist_ok=True)

NUM_CLUSTERS = 8
RANDOM_SEED = 42

# Cluster name templates — maps dominant entity pairs to meaningful names
CLUSTER_NAME_MAP = {
    frozenset({"DL380_Gen10", "DIMM_Module"}): "DL380_Memory_Failure_Pattern",
    frozenset({"DL380_Gen10", "Memory_Error"}): "DL380_Memory_Error_Cluster",
    frozenset({"Error_503", "Service_Unavailable"}): "HTTP_503_Unavailability_Pattern",
    frozenset({"Error_503", "Memory_Error"}): "503_Memory_Fault_Pattern",
    frozenset({"DIMM_Module_Replacement", "Memory_Error"}): "Memory_Resolution_Cluster",
    frozenset({"RAID_Controller", "RAID_Failure"}): "RAID_Failure_Pattern",
    frozenset({"Error_500", "RAID_Failure"}): "HTTP_500_RAID_Pattern",
    frozenset({"RAID_Card_Replacement", "RAID_Failure"}): "RAID_Resolution_Cluster",
    frozenset({"NIC", "Network_Timeout"}): "NIC_Timeout_Pattern",
    frozenset({"Error_504", "Network_Timeout"}): "HTTP_504_Timeout_Pattern",
    frozenset({"NIC_Driver_Update", "Network_Timeout"}): "NIC_Resolution_Cluster",
    frozenset({"PSU", "Power_Issue"}): "Power_Failure_Pattern",
    frozenset({"Thermal_Shutdown", "Cooling_Fan"}): "Thermal_Shutdown_Pattern",
}


def _load_concepts() -> List[Dict]:
    path = os.path.join(OUTPUTS_DIR, "foundational_concepts.json")
    if not os.path.exists(path):
        raise FileNotFoundError("[!] foundational_concepts.json not found. Run 03_semantic_reasoning.py first.")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _collect_entities(concepts: List[Dict]) -> List[Dict]:
    """Collect all (entity, entity_type) pairs with occurrence counts."""
    entity_counter: Counter = Counter()
    entity_type_map: Dict[str, str] = {}

    for c in concepts:
        for key in ("entity", "related_entity"):
            ent = c.get(key, "").strip()
            if not ent:
                continue
            ent_norm = ent.replace(" ", "_")
            entity_counter[ent_norm] += 1
            if key == "entity" and c.get("entity_type"):
                entity_type_map[ent_norm] = c["entity_type"]

    return [
        {"entity": e, "count": cnt, "entity_type": entity_type_map.get(e, "Unknown")}
        for e, cnt in entity_counter.items()
    ]


def _embed_openai(texts: List[str]) -> np.ndarray:
    """Embed texts using OpenAI text-embedding-3-small."""
    try:
        from openai import OpenAI
        from dotenv import load_dotenv
        load_dotenv(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env"))
    except ImportError:
        raise RuntimeError("openai or dotenv not installed")

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("sk-your"):
        raise RuntimeError("OPENAI_API_KEY not set")

    client = OpenAI(api_key=api_key)
    BATCH = 100
    all_embeddings = []

    for i in range(0, len(texts), BATCH):
        batch = texts[i:i + BATCH]
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=batch
        )
        vecs = [item.embedding for item in sorted(response.data, key=lambda x: x.index)]
        all_embeddings.extend(vecs)

    return np.array(all_embeddings, dtype=np.float32)


def _embed_tfidf(texts: List[str]) -> np.ndarray:
    """TF-IDF sparse → dense fallback embedding."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    # Preprocess entity names by replacing underscores with spaces
    processed = [t.replace("_", " ").lower() for t in texts]
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), max_features=512)
    X = vec.fit_transform(processed)
    return X.toarray().astype(np.float32)


def cluster_entities(entity_records: List[Dict], n_clusters: int = NUM_CLUSTERS) -> Tuple[List[Dict], np.ndarray]:
    """
    Run KMeans on entity embeddings and return (cluster_defs, labels).

    Returns:
        cluster_defs: list of cluster dicts
        labels:       int array, one label per entity_record
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import normalize

    texts = [r["entity"] for r in entity_records]

    # Try OpenAI embeddings first, fall back to TF-IDF
    try:
        print("[*] Attempting OpenAI embeddings for cluster synthesis ...")
        embeddings = _embed_openai(texts)
        print(f"    Used OpenAI text-embedding-3-small (dim={embeddings.shape[1]})")
    except Exception as e:
        print(f"    [!] OpenAI embeddings unavailable ({e}). Using TF-IDF fallback.")
        embeddings = _embed_tfidf(texts)
        print(f"    Used TF-IDF character n-gram embeddings (dim={embeddings.shape[1]})")

    # L2-normalise
    embeddings = normalize(embeddings, norm="l2")

    # KMeans
    k = min(n_clusters, len(entity_records))
    km = KMeans(n_clusters=k, random_state=RANDOM_SEED, n_init=15, max_iter=500)
    labels = km.fit_predict(embeddings)

    # Build cluster definitions
    cluster_defs: List[Dict] = []
    for cid in range(k):
        member_indices = np.where(labels == cid)[0]
        members = [entity_records[i]["entity"] for i in member_indices]
        member_types = [entity_records[i]["entity_type"] for i in member_indices]
        counts = [entity_records[i]["count"] for i in member_indices]

        # Determine top two entities by count for naming
        sorted_members = sorted(zip(members, counts), key=lambda x: -x[1])
        top_entities = [m for m, _ in sorted_members[:2]]

        # Look up a descriptive name
        pair_key = frozenset(top_entities)
        cluster_name = CLUSTER_NAME_MAP.get(pair_key)
        if not cluster_name:
            # Auto-generate from top 2 entity names
            name_parts = [e.replace("_", " ") for e in top_entities[:2]]
            cluster_name = "_".join(
                re.sub(r"[^A-Za-z0-9]", "", p.replace(" ", "_")) for p in name_parts
            ) + "_Cluster"

        cluster_defs.append({
            "cluster_id": cid,
            "cluster_name": cluster_name,
            "members": members,
            "member_types": member_types,
            "top_entity_pair": top_entities,
            "centroid_label": cluster_name,
            "size": len(members)
        })

    # Sort by size descending
    cluster_defs.sort(key=lambda x: -x["size"])
    # Re-assign sequential IDs after sort
    for i, cd in enumerate(cluster_defs):
        cd["cluster_id"] = i

    return cluster_defs, labels


def main(concepts: List[Dict] = None) -> List[Dict]:
    if concepts is None:
        concepts = _load_concepts()

    print(f"[*] Cluster synthesis on {len(concepts)} extracted concepts ...")

    entity_records = _collect_entities(concepts)
    print(f"    Unique entities found: {len(entity_records)}")

    if len(entity_records) < NUM_CLUSTERS:
        print(f"    [!] Fewer entities ({len(entity_records)}) than requested clusters ({NUM_CLUSTERS}). Adjusting k.")

    cluster_defs, labels = cluster_entities(entity_records, n_clusters=NUM_CLUSTERS)

    out_path = os.path.join(OUTPUTS_DIR, "clusters.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cluster_defs, f, indent=2, ensure_ascii=False)

    print(f"[✓] Cluster synthesis complete → {out_path}")
    print(f"\n    Clusters generated: {len(cluster_defs)}")
    for cd in cluster_defs:
        print(f"      [{cd['cluster_id']}] {cd['cluster_name']:45s} ({cd['size']} members)")

    return cluster_defs


if __name__ == "__main__":
    main()
