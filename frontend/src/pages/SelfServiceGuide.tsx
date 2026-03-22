import { useState, useEffect } from 'react';
import { useParams, Link, useLocation } from 'react-router-dom';
import { ChevronLeft, Info, Wrench, AlertTriangle, ShieldCheck, ArrowRight, LifeBuoy, CheckCircle } from 'lucide-react';

interface GuideData {
  title: string;
  type: string;
  symptoms: string[];
  potential_causes: string[];
  resolutions: string[];
}

export default function SelfServiceGuide() {
  const { issueId } = useParams<{ issueId: string }>();
  const location = useLocation();
  const queryParams = new URLSearchParams(location.search);
  const ticketId = queryParams.get('ticketId');

  const [guide, setGuide] = useState<GuideData | null>(null);
  const [loading, setLoading] = useState(true);
  const [escalated, setEscalated] = useState(false);
  const [escalating, setEscalating] = useState(false);

  useEffect(() => {
    fetch(`http://127.0.0.1:8000/api/issues/${issueId}`)
      .then(res => res.json())
      .then(data => {
        setGuide(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to load guide", err);
        setLoading(false);
      });
  }, [issueId]);

  const handleEscalate = async () => {
    if (!ticketId) return;
    setEscalating(true);
    try {
      await fetch(`http://127.0.0.1:8000/api/tickets/${ticketId}/escalate`, { method: 'POST' });
      setEscalated(true);
    } catch (err) {
      console.error("Escalation failed", err);
    } finally {
      setEscalating(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" />
        <p>Retrieving Expert Knowledge...</p>
      </div>
    );
  }

  if (!guide) {
    return (
      <div className="page-container">
        <div style={{ textAlign: 'center', marginTop: '5rem' }}>
          <AlertTriangle size={64} color="var(--accent-purple)" style={{ marginBottom: '1.5rem' }} />
          <h2>Guide Not Found</h2>
          <p style={{ color: 'var(--text-secondary)' }}>We couldn't find a resolution guide for "{issueId}".</p>
          <Link to="/" className="btn btn-primary" style={{ marginTop: '2rem' }}>Return to Dashboard</Link>
        </div>
      </div>
    );
  }

  return (
    <div className="page-container">
      <Link to="/" style={{ display: 'inline-flex', alignItems: 'center', color: 'var(--text-secondary)', marginBottom: '2rem', textDecoration: 'none', gap: '0.5rem' }}>
        <ChevronLeft size={16} />
        Back to Dashboard
      </Link>

      <div className="page-header" style={{ marginBottom: '3rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem', marginBottom: '0.5rem' }}>
          <span className="badge" style={{ background: 'rgba(230, 126, 34, 0.15)', color: '#e67e22', border: '1px solid rgba(230, 126, 34, 0.3)' }}>{guide.type}</span>
          <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Resolution Guide ID: {issueId}</span>
        </div>
        <h1 style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>{guide.title}</h1>
        <p style={{ fontSize: '1.1rem', color: 'var(--text-secondary)' }}>Automated Knowledge Retrieval for System Impact Analysis</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '3rem' }}>
        <div className="glass-panel" style={{ padding: '2rem' }}>
          <h3 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <Info size={20} color="var(--accent-blue)" />
            Observed Symptoms
          </h3>
          <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
            {guide.symptoms.map((s, i) => (
              <li key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem', marginBottom: '1.2rem', padding: '1rem', background: 'rgba(255,255,255,0.03)', borderRadius: '8px' }}>
                <div style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-blue)', marginTop: '8px' }} />
                <span style={{ fontSize: '1rem' }}>{s}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="glass-panel" style={{ padding: '2rem' }}>
          <h3 style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <Wrench size={20} color="var(--accent-purple)" />
            Root Causes
          </h3>
          <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
            {(guide.potential_causes || []).map((c, i) => (
              <li key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: '1rem', marginBottom: '1.2rem', padding: '1rem', background: 'rgba(255,255,255,0.03)', borderRadius: '8px' }}>
                <div style={{ width: '6px', height: '6px', borderRadius: '50%', background: 'var(--accent-purple)', marginTop: '8px' }} />
                <span style={{ fontSize: '1rem' }}>{c}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="glass-panel" style={{ padding: '2.5rem', border: '1px solid rgba(39, 174, 96, 0.3)', background: 'linear-gradient(rgba(39, 174, 96, 0.05), transparent)' }}>
        <h3 style={{ marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
          <ShieldCheck size={28} color="#27ae60" />
          Recommended Resolution Path
        </h3>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {(guide.resolutions || []).map((r, i) => (
            <div key={i} style={{ 
              display: 'flex', alignItems: 'center', gap: '1.5rem', padding: '1.5rem', 
              background: 'rgba(0,0,0,0.2)', borderRadius: '12px', borderLeft: '4px solid #27ae60' 
            }}>
              <div style={{ 
                width: '32px', height: '32px', borderRadius: '50%', background: '#27ae60', 
                color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold' 
              }}>
                {i + 1}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: '1.1rem', fontWeight: 600 }}>{r}</div>
                <div style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '4px' }}>Expert verified resolution based on verified Knowledge Graph trends.</div>
              </div>
              <ArrowRight size={20} color="var(--text-muted)" />
            </div>
          ))}
        </div>

        <div style={{ marginTop: '2rem', padding: '1rem', background: 'rgba(255,255,255,0.05)', borderRadius: '8px', fontSize: '0.9rem', color: 'var(--text-secondary)', textAlign: 'center' }}>
          <Info size={14} style={{ display: 'inline', marginRight: '6px', verticalAlign: 'text-bottom' }} />
          This plan is generated using semantic reasoning. Please ensure physical safety protocols are followed before hardware intervention.
        </div>
      </div>

      {ticketId && (
        <div className="glass-panel" style={{ padding: '2.5rem', textAlign: 'center', border: escalated ? '1px solid #27ae60' : '1px solid rgba(255,255,255,0.1)', marginTop: '2rem' }}>
          {escalated ? (
            <div style={{ animation: 'fadeIn 0.5s ease-out' }}>
              <CheckCircle size={48} color="#27ae60" style={{ marginBottom: '1rem', marginLeft: 'auto', marginRight: 'auto' }} />
              <h3>Issue Escalated to Priority Support</h3>
              <p style={{ color: 'var(--text-secondary)' }}>An admin has been notified and will prioritize ticket <strong>{ticketId}</strong>.</p>
            </div>
          ) : (
            <>
              <h3 style={{ marginBottom: '1rem' }}>Did this resolve your issue?</h3>
              <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>If the recommended steps did not fix the problem, you can escalate this ticket for manual review by our expert team.</p>
              <button 
                onClick={handleEscalate}
                disabled={escalating}
                className="btn btn-primary"
                style={{ background: 'var(--accent-purple)', borderColor: 'var(--accent-purple)', display: 'inline-flex', alignItems: 'center', gap: '0.6rem', padding: '1rem 2rem' }}
              >
                {escalating ? <div className="spinner" style={{ width: '18px', height: '18px' }} /> : <LifeBuoy size={18} />}
                {escalating ? "Escalating..." : "No, Escalate to Priority Support"}
              </button>
            </>
          )}
        </div>
      )}
    </div>
  );
}
