import { NavLink, Outlet } from 'react-router-dom';
import { Database, Network, LayoutDashboard, Zap, ClipboardList } from 'lucide-react';

const Layout = () => {
  return (
    <div className="app-container">
      <nav className="sidebar">
        <div className="sidebar-header">
          <Network className="brand-icon" size={28} />
          <h1>SKG Explorer</h1>
        </div>
        <div className="nav-links">
          <NavLink 
            to="/" 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
            end
          >
            <LayoutDashboard size={20} />
            Dashboard
          </NavLink>
          <NavLink 
            to="/diagnostic" 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <Zap size={20} />
            Diagnostic Assistant
          </NavLink>
          <NavLink 
            to="/inquiries" 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <ClipboardList size={20} />
            Inquiry Hub
          </NavLink>
          <NavLink 
            to="/graph" 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <Network size={20} />
            Knowledge Graph
          </NavLink>
          <NavLink 
            to="/data" 
            className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
          >
            <Database size={20} />
            Extracted Data
          </NavLink>
        </div>
      </nav>
      
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
