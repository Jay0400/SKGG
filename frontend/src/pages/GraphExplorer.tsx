import React, { useEffect, useState, useRef, useCallback } from 'react';
import ForceGraph2D from 'react-force-graph-2d';

// Map Python colors to CSS vars
const NODE_COLORS: Record<string, string> = {
  "Hardware_Component": "#4a90d9",
  "Service_Issue": "#e67e22",
  "Error_Code": "#e74c3c",
  "Resolution_Action": "#27ae60",
  "Cluster": "#f1c40f",
  "Unknown": "#95a5a6",
};

export default function GraphExplorer() {
  const [graphData, setGraphData] = useState<any>({ nodes: [], links: [] });
  const [loading, setLoading] = useState(true);
  const [confidenceThreshold, setConfidenceThreshold] = useState<number>(0.85);
  const fgRef = useRef<any>();

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/graph')
      .then(res => res.json())
      .then(data => {
        setGraphData(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to fetch graph data", err);
        setLoading(false);
      });
  }, []);

  const handleNodeClick = useCallback((node: any) => {
    // Zoom in on node
    if (fgRef.current) {
      fgRef.current.centerAt(node.x, node.y, 1000);
      fgRef.current.zoom(4, 1000);
    }
  }, []);

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" />
        <p>Loading SKG Visualisation Canvas...</p>
      </div>
    );
  }

  return (
    <div className="graph-container">
      <div className="graph-overlay">
        <div className="glass-panel" style={{ padding: '1rem', width: '320px' }}>
          <h3 style={{ marginBottom: '1rem' }}>Node Legend</h3>
          
          <div className="graph-legend">
            {Object.entries(NODE_COLORS).map(([type, color]) => (
              <div key={type} className="legend-item">
                <div className="legend-color" style={{ backgroundColor: color }} />
                <span>{type.replace("_", " ")}</span>
              </div>
            ))}
            
            <hr style={{ margin: '10px 0', borderColor: 'var(--border-light)' }} />
            <div className="legend-item" style={{ color: '#f39c12' }}>
              &mdash;&mdash;&mdash;&nbsp; Inferred Relationship
            </div>
            <div className="legend-item" style={{ color: '#5d6d7e' }}>
              &mdash;&mdash;&mdash;&nbsp; Ontology Baseline
            </div>
            <div className="legend-item" style={{ color: '#444466' }}>
              - - - - &nbsp; Cluster Membership
            </div>
            
            <hr style={{ margin: '15px 0', borderColor: 'var(--border-light)' }} />
            <div className="slider-container">
              <label>
                <span>Confidence Filter</span>
                <span style={{ color: "var(--text-primary)" }}>{confidenceThreshold.toFixed(2)}</span>
              </label>
              <input 
                type="range" 
                min="0" 
                max="1" 
                step="0.05" 
                value={confidenceThreshold} 
                onChange={(e) => setConfidenceThreshold(parseFloat(e.target.value))} 
              />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Hides inferred edges below threshold</span>
            </div>
          </div>
        </div>
      </div>

      <ForceGraph2D
        ref={fgRef}
        graphData={{
          nodes: graphData.nodes,
          links: graphData.links.filter((l: any) => l.confidence === undefined || l.confidence >= confidenceThreshold)
        }}
        nodeLabel="label"
        nodeColor={(node: any) => NODE_COLORS[node.type] || NODE_COLORS.Unknown}
        nodeRelSize={4}
        linkWidth={(link: any) => link.width || 1}
        linkColor={(link: any) => {
          if (link.source === "inferred") return "#f39c12";
          if (link.source === "cluster_member") return "rgba(85, 85, 119, 0.4)";
          return "#5d6d7e";
        }}
        linkLineDash={(link: any) => link.source === "cluster_member" ? [2, 2] : null}
        linkDirectionalArrowLength={(link: any) => link.source === "cluster_member" ? 0 : 3.5}
        linkDirectionalArrowRelPos={1}
        nodeCanvasObject={(node: any, ctx, globalScale) => {
          // Draw standard circle
          const label = node.label || node.id;
          const fontSize = 12 / globalScale;
          const radius = node.val || 4;
          
          ctx.beginPath();
          ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI, false);
          ctx.fillStyle = NODE_COLORS[node.type] || NODE_COLORS.Unknown;
          ctx.fill();
          
          // Draw stroke for clusters
          if (node.type === "Cluster") {
            ctx.lineWidth = 1;
            ctx.strokeStyle = '#ffffff';
            ctx.stroke();
          }

          // Add label if zoomed in enough or if node is large
          if (globalScale > 1.2 || node.type === "Cluster") {
            ctx.font = `${node.type === "Cluster" ? 'bold' : ''} ${fontSize}px Inter`;
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillStyle = '#f8fafc';
            ctx.fillText(label, node.x, node.y + radius + fontSize);
          }
        }}
        onNodeClick={handleNodeClick}
        d3VelocityDecay={0.3}
        backgroundColor="#07090c"
      />
    </div>
  );
}
