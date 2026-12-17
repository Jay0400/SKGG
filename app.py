import streamlit as st
import subprocess
import os
import sys
import json
import pandas as pd
import streamlit.components.v1 as components

# --- Constants & Page Config ---
st.set_page_config(
    page_title="SKGG Pipeline Manager",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data paths
DATA_PATH = os.path.join(BASE_DIR, "data", "service_tickets.csv")
CONCEPTS_PATH = os.path.join(BASE_DIR, "outputs", "foundational_concepts.json")
CLUSTERS_PATH = os.path.join(BASE_DIR, "outputs", "clusters.json")
HTML_GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "skg_visualization.html")
PNG_GRAPH_PATH = os.path.join(BASE_DIR, "outputs", "skg_visualization.png")
METRICS_JSON_PATH = os.path.join(BASE_DIR, "outputs", "metrics.json")
METRICS_REPORT_PATH = os.path.join(BASE_DIR, "outputs", "metrics_report.txt")

# --- UI Styling ---
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .report-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        font-family: monospace;
        white-space: pre-wrap;
    }
</style>
""", unsafe_allow_html=True)


# --- Helper Functions ---
@st.cache_data
def load_csv(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return None

def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

def load_text(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return None


# --- App Header ---
st.title("🕸️ Intelligent Knowledge Graph Generation (SKGG)")
st.markdown("Build, visualize, and evaluate Super Knowledge Graphs from service management data.")

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("⚙️ Pipeline Configuration")
    
    st.markdown("Configure how the SKGG pipeline is executed. By default, the LLM is used via OpenAI API.")
    
    skip_llm = st.checkbox("Rule-Based Fallback (Skip LLM)", value=False, help="Enable this to skip OpenAI API calls and use heuristic extraction.")
    skip_data = st.checkbox("Skip Data Generation", value=False, help="Use the existing dataset in the data folder instead of regenerating.")
    
    st.divider()
    st.subheader("Run Pipeline")
    
    if st.button("🚀 Execute SKGG Pipeline"):
        # Construct the command
        cmd = [sys.executable, "-m", "backend.app.services.orchestrator"]
        if skip_llm:
            cmd.append("--skip-llm")
        if skip_data:
            cmd.append("--skip-data")
            
        with st.status("Running Pipeline...", expanded=True) as status:
            st.write(f"Executing: `{' '.join(cmd)}`")
            
            # Run the command and capture output
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                cwd=BASE_DIR,
                encoding="utf-8",
                errors="replace"
            )
            
            # We'll collect the output lines to show them nicely
            log_container = st.empty()
            logs = []
            
            for line in process.stdout:
                logs.append(line)
                # Keep only the last 20 lines to avoid UI freezing
                display_logs = "".join(logs[-20:])
                log_container.code(display_logs, language="text")
                
            process.wait()
            
            if process.returncode == 0:
                status.update(label="Pipeline Completed Successfully!", state="complete", expanded=False)
                st.toast("Pipeline finished successfully!", icon="✅")
                st.session_state["pipeline_ran"] = True
            else:
                status.update(label="Pipeline Failed!", state="error", expanded=True)
                st.error("There was an error during the pipeline execution. Please check the logs above.")

    st.divider()
    st.markdown("### Files & Artifacts")
    st.caption(f"Working Directory:\n`{BASE_DIR}`")


# --- Main Application Area ---
tab1, tab2, tab3 = st.tabs(["🌐 Graph Explorer", "📊 Metrics & Evaluation", "🗃️ Data & Artifacts View"])

# --- Tab 1: Graph Explorer ---
with tab1:
    st.header("Interactive Knowledge Graph")
    if os.path.exists(HTML_GRAPH_PATH):
        st.success("Graph loaded successfully.")
        with open(HTML_GRAPH_PATH, "r", encoding="utf-8") as f:
            html_data = f.read()
        
        # Display the HTML in a container
        components.html(html_data, height=800, scrolling=True)
    elif os.path.exists(PNG_GRAPH_PATH):
        st.image(PNG_GRAPH_PATH, caption="Static Graph View", use_container_width=True)
    else:
        st.info("No graph generated yet. Please run the pipeline from the sidebar.")

# --- Tab 2: Metrics & Evaluation ---
with tab2:
    st.header("Evaluation Results")
    
    report_text = load_text(METRICS_REPORT_PATH)
    metrics_data = load_json(METRICS_JSON_PATH)
    
    if metrics_data and report_text:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Key Metrics")
            st.metric("Graph Nodes", metrics_data.get("graph_nodes", 0))
            st.metric("Graph Edges", metrics_data.get("graph_edges", 0))
            try:
                avg_deg = metrics_data.get("graph_metrics", {}).get("avg_degree", 0)
                st.metric("Average Degree", f"{avg_deg:.2f}")
            except:
                pass
                
        with col2:
            st.subheader("Detailed Report")
            st.markdown(f'<div class="report-box">{report_text}</div>', unsafe_allow_html=True)
            
    else:
        st.info("Run the pipeline fully to generate evaluation metrics.")

# --- Tab 3: Data View ---
with tab3:
    st.header("Pipeline Data & Artifacts")
    
    dataset_expander = st.expander("📚 Source Dataset (Phase 1)", expanded=True)
    with dataset_expander:
        df = load_csv(DATA_PATH)
        if df is not None:
            st.dataframe(df, use_container_width=True)
            st.caption(f"Total Rows: {len(df)}")
        else:
            st.write("Dataset not found. Run the data generation phase.")
            
    concepts_expander = st.expander("🧠 Extracted Concepts (Phase 2b)", expanded=False)
    with concepts_expander:
        concepts = load_json(CONCEPTS_PATH)
        if concepts:
            st.json(concepts, expanded=False)
        else:
            st.write("Concepts not found.")
            
    clusters_expander = st.expander("🧩 Synthesized Clusters (Phase 2c)", expanded=False)
    with clusters_expander:
        clusters = load_json(CLUSTERS_PATH)
        if clusters:
            st.json(clusters, expanded=False)
        else:
            st.write("Clusters not found.")
