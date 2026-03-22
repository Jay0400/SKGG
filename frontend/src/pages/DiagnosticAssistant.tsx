import { useState, useEffect } from 'react';
import { Send, Activity, CheckCircle, Clock } from 'lucide-react';
import { Link } from 'react-router-dom';

interface AnalysisResult {
  suggested_resolution: string;
  concepts: any[];
  ticket: any;
}

export default function DiagnosticAssistant() {
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [history, setHistory] = useState<any[]>([]);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const resp = await fetch('http://127.0.0.1:8000/api/tickets/manual');
      const data = await resp.json();
      setHistory(data.sort((a: any, b: any) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()));
    } catch (err) {
      console.error("Failed to fetch history", err);
    }
  };

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!subject || !description) return;

    setLoading(true);
    setResult(null);

    try {
      const resp = await fetch('http://127.0.0.1:8000/api/tickets/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject, description })
      });
      const data = await resp.json();
      setResult(data);
      setSubject("");
      setDescription("");
      fetchHistory();
    } catch (err) {
      console.error("Analysis failed", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <h2>Diagnostic Assistant</h2>
        <p>Submit a new issue for real-time semantic analysis and Knowledge Graph matching.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 350px', gap: '2rem' }}>
        <div>
          <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2rem' }}>
            <form onSubmit={handleAnalyze}>
              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Issue Subject</label>
                <input 
                  type="text" 
                  value={subject}
                  onChange={e => setSubject(e.target.value)}
                  placeholder="e.g., Server DL380 showing Error 503"
                  className="search-input"
                  style={{ width: '100%', padding: '0.8rem', background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', color: '#fff' }}
                />
              </div>
              <div style={{ marginBottom: '1.5rem' }}>
                <label style={{ display: 'block', marginBottom: '0.5rem', color: 'var(--text-secondary)' }}>Detailed Description</label>
                <textarea 
                  value={description}
                  onChange={e => setDescription(e.target.value)}
                  placeholder="Describe the symptoms, error codes, and impacted hardware..."
                  className="search-input"
                  style={{ width: '100%', height: '150px', padding: '0.8rem', background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px', color: '#fff', resize: 'vertical' }}
                />
              </div>
              <button 
                type="submit" 
                disabled={loading || !subject || !description}
                className="btn btn-primary"
                style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem', padding: '1rem' }}
              >
                {loading ? <div className="spinner" style={{ width: '20px', height: '20px' }} /> : <Send size={18} />}
                {loading ? "Analyzing..." : "Analyze Semantic Context"}
              </button>
            </form>
          </div>

          {result && (
            <div className="glass-panel" style={{ padding: '2rem', border: '1px solid var(--accent-blue)', animation: 'fadeIn 0.5s ease-out' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--accent-blue)', marginBottom: '1rem' }}>
                <CheckCircle size={24} />
                <h3 style={{ margin: 0 }}>Analysis Complete</h3>
              </div>
              
              <div style={{ background: 'rgba(59, 130, 246, 0.1)', padding: '1.5rem', borderRadius: '12px', marginBottom: '1.5rem' }}>
                <h4 style={{ color: 'var(--text-secondary)', marginBottom: '0.5rem', fontSize: '0.9rem', textTransform: 'uppercase' }}>Suggested Resolution</h4>
                <p style={{ fontSize: '1.25rem', fontWeight: 600, margin: 0 }}>{result.suggested_resolution}</p>
              </div>

              <h4 style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>Extracted Entities</h4>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                {result.concepts.map((c, i) => (
                  <span key={i} className="badge" style={{ background: 'rgba(255,255,255,0.1)', padding: '0.5rem 0.8rem' }}>
                    {c.entity.replace(/_/g, " ")} <span style={{ opacity: 0.5, marginLeft: '4px' }}>&rarr; {c.relationship} &rarr;</span> {c.related_entity.replace(/_/g, " ")}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        <div>
          <h3 style={{ marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <Clock size={20} color="var(--text-muted)" />
            Recent Inquiries
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxHeight: '70vh', overflowY: 'auto', paddingRight: '0.5rem' }}>
            {history.length === 0 ? (
              <p style={{ color: 'var(--text-muted)', textAlign: 'center', marginTop: '2rem' }}>No manual inquiries yet.</p>
            ) : (
              history.map((t, i) => (
                <Link 
                  key={i} 
                  to={`/issue/${encodeURIComponent(t.pattern_category || t.subject)}?ticketId=${t.ticket_id}`}
                  style={{ textDecoration: 'none', color: 'inherit', display: 'block' }}
                >
                  <div className="glass-panel clickable-card" style={{ padding: '1rem', fontSize: '0.9rem', marginBottom: '1rem' }}>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      {new Date(t.created_at).toLocaleString()}
                    </div>
                    <div style={{ fontWeight: 600, marginBottom: '0.4rem' }}>{t.subject}</div>
                    <div style={{ color: 'var(--accent-teal)', fontSize: '0.85rem' }}>
                      <Activity size={12} style={{ display: 'inline', marginRight: '4px' }}/>
                      {t.resolution_summary}
                    </div>
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
