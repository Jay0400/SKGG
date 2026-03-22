import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Search, Database, ExternalLink, Calendar } from 'lucide-react';

export default function InquiryHub() {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/tickets/manual')
      .then(res => res.json())
      .then(data => {
        setData(data.sort((a: any, b: any) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime()));
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to fetch manual tickets", err);
        setLoading(false);
      });
  }, []);

  const filtered = data.filter(t => 
    t.ticket_id.toLowerCase().includes(search.toLowerCase()) ||
    t.subject.toLowerCase().includes(search.toLowerCase()) ||
    t.pattern_category?.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" />
        <p>Loading Manual Inquiry Hub...</p>
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '0.5rem' }}>
          <Database size={24} color="var(--accent-teal)" />
          <h2 style={{ margin: 0 }}>Manual Inquiries Hub</h2>
        </div>
        <p>Central repository for all tickets submitted via the Diagnostic Assistant.</p>
      </div>

      <div className="search-container" style={{ marginBottom: '2rem', maxWidth: '600px' }}>
        <Search className="search-icon" size={18} />
        <input 
          type="text" 
          placeholder="Search by Ticket ID, Subject, or Pattern..." 
          className="search-input"
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
      </div>

      <div className="glass-panel" style={{ overflow: 'hidden' }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Ticket ID</th>
              <th>Created At</th>
              <th>Pattern</th>
              <th>Subject</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((t, i) => (
              <tr key={i}>
                <td style={{ fontWeight: 600, color: 'var(--accent-teal)' }}>{t.ticket_id}</td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem' }}>
                    <Calendar size={12} />
                    {new Date(t.created_at).toLocaleDateString()}
                  </div>
                </td>
                <td>
                  <span className="badge badge-outline">
                    {t.pattern_category || "General Inquiry"}
                  </span>
                </td>
                <td style={{ maxWidth: '300px' }}>
                  <div style={{ fontWeight: 500 }}>{t.subject}</div>
                </td>
                <td>
                  {t.resolution_summary?.includes("[ESCALATED]") ? (
                    <span className="badge" style={{ background: 'rgba(239, 68, 68, 0.1)', color: '#ef4444', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
                      High Priority
                    </span>
                  ) : (
                    <span className="badge" style={{ background: 'rgba(16, 185, 129, 0.1)', color: '#10b981', border: '1px solid rgba(16, 185, 129, 0.2)' }}>
                      Standard
                    </span>
                  )}
                </td>
                <td>
                  <Link 
                    to={`/issue/${encodeURIComponent(t.pattern_category || t.subject)}?ticketId=${t.ticket_id}`}
                    className="btn btn-primary"
                    style={{ padding: '0.4rem 0.8rem', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}
                  >
                    View Guide <ExternalLink size={12} />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {filtered.length === 0 && (
          <div style={{ padding: '4rem', textAlign: 'center', color: 'var(--text-muted)' }}>
            No manual inquiries found matching your search.
          </div>
        )}
      </div>
    </div>
  );
}
