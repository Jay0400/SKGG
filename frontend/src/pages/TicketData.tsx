import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search } from 'lucide-react';

interface TicketDataProps {
  inModal?: boolean;
}

export default function TicketData({ inModal = false }: TicketDataProps) {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/tickets')
      .then(res => res.json())
      .then(data => {
        setData(data);
        setLoading(false);
      })
      .catch(err => {
        console.error("Failed to fetch tickets", err);
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner" />
        <p>Loading Extracted Tickets...</p>
      </div>
    );
  }

  const filtered = data.filter(t => 
    t.ticket_id.toLowerCase().includes(search.toLowerCase()) ||
    t.pattern_label.toLowerCase().includes(search.toLowerCase()) ||
    t.issue_chunk?.toLowerCase().includes(search.toLowerCase())
  );

  const content = (
    <>
      {!inModal && (
        <div className="page-header">
          <h2>Extracted Data Hub</h2>
          <p>Raw service ticket chunking output used to derive foundational concepts.</p>
        </div>
      )}

      {!inModal && (
        <div className="search-container" style={{ marginBottom: '2rem', maxWidth: '600px' }}>
          <Search className="search-icon" size={18} />
          <input 
            type="text" 
            placeholder="Search historical tickets..." 
            className="search-input"
            value={search}
            onChange={e => setSearch(e.target.value)}
          />
        </div>
      )}

      <div className="data-table-wrapper" style={{ maxHeight: inModal ? 'auto' : '72vh' }}>
        <table className="data-table">
          <thead style={{ position: 'sticky', top: 0, zIndex: 10 }}>
            <tr>
              <th>Ticket ID</th>
              <th>Server ID</th>
              <th>Pattern</th>
              <th style={{ width: '40%' }}>Issue Context Chunk</th>
              <th style={{ width: '40%' }}>Resolution Action Chunk</th>
            </tr>
          </thead>
          <tbody>
            {filtered.slice(0, 50).map((row: any, i: number) => (
              <tr key={i}>
                <td style={{ fontWeight: 600, color: 'var(--accent-blue)' }}>
                  <Link to={`/issue/${encodeURIComponent(row.pattern_label)}?ticketId=${row.ticket_id}`} style={{ color: 'inherit', textDecoration: 'none' }}>
                    {row.ticket_id}
                  </Link>
                </td>
                <td>{row.server_id}</td>
                <td>
                  <Link to={`/issue/${encodeURIComponent(row.pattern_label)}?ticketId=${row.ticket_id}`} style={{ textDecoration: 'none' }}>
                    <span className="badge badge-outline clickable-badge" style={{ cursor: 'pointer', transition: 'all 0.2s' }}>
                      {row.pattern_label}
                    </span>
                  </Link>
                </td>
                <td style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  {row.issue_chunk?.length > 150 
                    ? row.issue_chunk.substring(0, 150) + "..." 
                    : row.issue_chunk || 'N/A'}
                </td>
                <td style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  {row.resolution_chunk || 'N/A'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!inModal && (
        <p style={{ marginTop: '1rem', color: 'var(--text-muted)', fontSize: '0.85rem', textAlign: 'center' }}>
          Showing top 50 tickets. Full dataset available via API.
        </p>
      )}
    </>
  );

  return inModal ? content : <div className="page-container">{content}</div>;
}
