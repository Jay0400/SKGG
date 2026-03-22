import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, GitMerge, FileSearch, Zap, X, ShieldCheck, Database, Link as LinkIcon, AlertCircle } from 'lucide-react';
import TicketData from './TicketData';

export default function Dashboard() {
  const [metrics, setMetrics] = useState<any>(null);
  const [graphLinks, setGraphLinks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Modal state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [modalTitle, setModalTitle] = useState("");

  useEffect(() => {
    Promise.all([
      fetch('http://127.0.0.1:8000/api/metrics').then(r => r.json()),
      fetch('http://127.0.0.1:8000/api/graph').then(r => r.json()).catch(() => ({ links: [] }))
    ]).then(([metricsData, graphData]) => {
      setMetrics(metricsData);
      setGraphLinks(graphData.links || []);
      setLoading(false);
    }).catch(err => {
      console.error("Failed to fetch dashboard data", err);
      setLoading(false);
    });
  }, []);

  const openDataModal = (title: string) => {
    setModalTitle(title);
    setIsModalOpen(true);
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" />
        <p>Loading SKG Metrics...</p>
      </div>
    );
  }

  if (!metrics || !metrics.comparison) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h2>Dashboard</h2>
          <p>Failed to load metrics from API.</p>
        </div>
      </div>
    );
  }

  const { keyword_search, skg_approach, comparison } = metrics;
  
  const renderModalContent = () => {
    if (modalTitle === "Novel Relationships Discovered") {
      // VISUALIZATION: Connected Node Badges
      return (
        <div style={{ padding: '1rem' }}>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem', textAlign: 'center' }}>
            These semantic connections were entirely missed by standard keyword searches, but discovered by the AI.
          </p>
          <div style={{ display: 'grid', gap: '1rem', maxHeight: '55vh', overflowY: 'auto', paddingRight: '1rem' }}>
            {metrics.sample_novel_relationships?.map((rel: any, i: number) => (
              <div key={i} style={{ 
                display: 'flex', alignItems: 'center', justifyContent: 'space-between', 
                background: 'rgba(255,255,255,0.03)', padding: '1rem', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.05)'
              }}>
                <div style={{ flex: 1, textAlign: 'right', fontWeight: 600, color: 'var(--accent-blue)' }}>
                  <Link to={`/issue/${encodeURIComponent(rel.pair[0])}`} style={{ color: 'inherit', textDecoration: 'none' }}>{rel.pair[0]}</Link>
                </div>
                <div style={{ padding: '0 1rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '4px', textTransform: 'uppercase', letterSpacing: '1px' }}>{rel.relationship}</span>
                  <div style={{ height: '2px', width: '60px', background: 'var(--accent-blue)', position: 'relative' }}>
                    <div style={{ position: 'absolute', right: '-4px', top: '-3px', width: '8px', height: '8px', borderRadius: '50%', background: '#fff' }}></div>
                  </div>
                </div>
                <div style={{ flex: 1, textAlign: 'left', fontWeight: 600, color: 'var(--accent-purple)' }}>
                  <Link to={`/issue/${encodeURIComponent(rel.pair[1])}`} style={{ color: 'inherit', textDecoration: 'none' }}>{rel.pair[1]}</Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }
    
    if (modalTitle === "High Confidence Semantic Edges") {
      // VISUALIZATION: Confidence Leaderboard
      const highConfLinks = graphLinks.filter(l => l.confidence && l.confidence >= 0.8)
        .sort((a, b) => b.confidence - a.confidence);
        
      return (
        <div style={{ padding: '1rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem', marginBottom: '2rem' }}>
            <ShieldCheck size={24} color="var(--accent-teal)" />
            <h3 style={{ margin: 0, color: 'var(--accent-teal)' }}>Top Tier Confidence Verifications</h3>
          </div>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '55vh', overflowY: 'auto' }}>
            {highConfLinks.slice(0, 20).map((l: any, i: number) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', background: 'rgba(0,0,0,0.2)', borderRadius: '8px', overflow: 'hidden' }}>
                <div style={{ 
                  background: l.confidence > 0.95 ? 'var(--accent-teal)' : (l.confidence > 0.85 ? 'var(--accent-blue)' : 'var(--accent-purple)'), 
                  color: '#fff', fontWeight: 'bold', padding: '1rem', width: '80px', textAlign: 'center' 
                }}>
                  {(l.confidence * 100).toFixed(0)}%
                </div>
                <div style={{ padding: '1rem', flex: 1 }}>
                  <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}><LinkIcon size={12} style={{marginRight:'4px'}}/>{l.relationship || l.label || 'connected_to'}</div>
                  <div style={{ fontSize: '1.05rem', marginTop: '4px' }}>
                    <Link to={`/issue/${encodeURIComponent(l.source)}`} style={{ color: 'inherit', textDecoration: 'none', fontWeight: 'bold' }}>{l.source}</Link> &rarr; <Link to={`/issue/${encodeURIComponent(l.target)}`} style={{ color: 'inherit', textDecoration: 'none', fontWeight: 'bold' }}>{l.target}</Link>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }
    
    if (modalTitle === "Total SKG Relationships") {
      // VISUALIZATION: Network Composition Breakdown
      const types = graphLinks.reduce((acc, link) => {
        const type = link.relationship || link.label || 'Unknown';
        acc[type] = (acc[type] || 0) + 1;
        return acc;
      }, {} as Record<string, number>);
      
      return (
        <div style={{ padding: '1rem' }}>
          <p style={{ textAlign: 'center', color: 'var(--text-secondary)', marginBottom: '2rem' }}>
            Breakdown of the {graphLinks.length} topological edges forming the knowledge graph.
          </p>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
            {Object.entries(types).sort((a: any, b: any) => b[1] - a[1]).map(([type, count]) => (
              <div key={type as string} style={{ background: 'rgba(255,255,255,0.05)', padding: '1.5rem', borderRadius: '12px', textAlign: 'center' }}>
                <div style={{ fontSize: '2.5rem', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '0.5rem' }}>{count as number}</div>
                <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '1px' }}>{(type as string).replace(/_/g, " ")}</div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    // Baseline Matches
    return (
      <div style={{ padding: '1rem' }}>
        <div style={{ background: 'rgba(39, 174, 96, 0.1)', padding: '1.5rem', borderRadius: '12px', marginBottom: '2rem', border: '1px solid rgba(39, 174, 96, 0.2)', display: 'flex', gap: '1rem', alignItems: 'flex-start'}}>
          <AlertCircle size={24} color="#27ae60" style={{ flexShrink: 0, marginTop: '4px' }} />
          <div>
            <h4 style={{ color: '#ecf0f1', margin: '0 0 0.5rem 0', fontSize: '1.1rem' }}>Raw Source Limitations</h4>
            <p style={{ color: '#bdc3c7', fontSize: '0.95rem', margin: 0, lineHeight: 1.5 }}>
              The baseline keyword search relies exclusively on exact string overlap within these raw IT service tickets. It cannot understand synonyms, context, or inferred architectural dependencies.
            </p>
          </div>
        </div>
        <div style={{ borderTop: '1px solid rgba(255,255,255,0.1)', paddingTop: '1rem' }}>
           <h4 style={{ marginBottom: '1rem', color: 'var(--text-secondary)' }}><Database size={16} style={{display: 'inline', marginRight: '8px', verticalAlign: 'text-bottom'}}/> Source IT Tickets</h4>
           <div style={{ transform: 'scale(0.95)', transformOrigin: 'top center' }}>
             <TicketData inModal={true} />
           </div>
        </div>
      </div>
    );
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h2>Intelligence Dashboard</h2>
        <p>Overview of Knowledge Graph Generation performance vs Baseline Search</p>
      </div>

      <div className="metrics-grid">
        <div className="glass-panel metric-card highlight clickable-card" onClick={() => openDataModal("Novel Relationships Discovered")}>
          <div className="metric-label">
            <Zap size={16} color="var(--accent-blue)" />
            Novel Relationships Discovered
          </div>
          <div className="metric-value">{comparison.novel_relationships_in_skg}</div>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", marginTop: "0.5rem" }}>
            That's <strong>{(comparison.novel_ratio * 100).toFixed(1)}%</strong> of all SKG edges unseen in raw tickets. <span style={{color: 'var(--accent-blue)'}}>Click to view data &rarr;</span>
          </p>
        </div>

        <div className="glass-panel metric-card clickable-card" onClick={() => openDataModal("Total SKG Relationships")}>
          <div className="metric-label">
            <GitMerge size={16} color="var(--accent-teal)" />
            Total SKG Relationships
          </div>
          <div className="metric-value">{skg_approach.total_relationships}</div>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", marginTop: "0.5rem" }}>
            Derived via semantic reasoning. <span style={{color: 'var(--accent-blue)'}}>Click to view data &rarr;</span>
          </p>
        </div>

        <div className="glass-panel metric-card clickable-card" onClick={() => openDataModal("Baseline Matches")}>
          <div className="metric-label">
            <FileSearch size={16} color="var(--text-muted)" />
            Baseline Keyword Hits
          </div>
          <div className="metric-value">{keyword_search.total_relationships}</div>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", marginTop: "0.5rem" }}>
            Raw substring co-occurrences. <span style={{color: 'var(--accent-blue)'}}>Click to view data &rarr;</span>
          </p>
        </div>

        <div className="glass-panel metric-card clickable-card" onClick={() => openDataModal("High Confidence Semantic Edges")}>
          <div className="metric-label">
            <Activity size={16} color="var(--accent-purple)" />
            High Confidence Novel Edges
          </div>
          <div className="metric-value">{metrics.high_confidence_novel_relationships}</div>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", marginTop: "0.5rem" }}>
            Edges with &ge; 0.80 certainty score. <span style={{color: 'var(--accent-blue)'}}>Click to view data &rarr;</span>
          </p>
        </div>
      </div>

      <h3 style={{ marginBottom: '1rem', marginTop: '2.5rem' }}>Top Discovered Novel Patterns</h3>
      <div className="data-table-wrapper">
        <table className="data-table">
          <thead>
            <tr>
              <th>Source Entity</th>
              <th>Target Entity</th>
              <th>Relationship Type</th>
              <th>Confidence</th>
            </tr>
          </thead>
          <tbody>
            {metrics.sample_novel_relationships?.slice(0, 8).map((rel: any, i: number) => (
              <tr key={i}>
                <td style={{ fontWeight: 500 }}>
                  <Link to={`/issue/${encodeURIComponent(rel.pair[0])}`} style={{ color: 'inherit', textDecoration: 'none' }}>{rel.pair[0]}</Link>
                </td>
                <td style={{ fontWeight: 500 }}>
                  <Link to={`/issue/${encodeURIComponent(rel.pair[1])}`} style={{ color: 'inherit', textDecoration: 'none' }}>{rel.pair[1]}</Link>
                </td>
                <td><span className="badge">{rel.relationship}</span></td>
                <td>
                  <span className={`badge badge-outline ${rel.confidence > 0.85 ? 'high' : ''}`}>
                    {typeof rel.confidence === 'number' ? rel.confidence.toFixed(2) : rel.confidence}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Modal Overlay */}
      {isModalOpen && (
        <div className="modal-overlay" onClick={() => setIsModalOpen(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3>{modalTitle}</h3>
              <button className="modal-close" onClick={() => setIsModalOpen(false)}>
                <X size={24} />
              </button>
            </div>
            <div className="modal-body" style={{ padding: 0 }}>
              {renderModalContent()}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
