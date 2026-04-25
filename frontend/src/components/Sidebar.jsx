import { NavLink } from 'react-router-dom';
import {
  AlertTriangle,
  Bot,
  LayoutDashboard,
  Newspaper,
  Radar,
  ScrollText,
  ShieldAlert,
} from 'lucide-react';

const items = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/threat-analyzer', label: 'Threat Analyzer', icon: Radar },
  { to: '/live-feed', label: 'Live Threat Feed', icon: Newspaper },
  { to: '/log-analyzer', label: 'Log Analyzer', icon: ScrollText },
  { to: '/alerts', label: 'Alerts & Recommendations', icon: ShieldAlert },
  { to: '/chatbot', label: 'Chatbot Assistant', icon: Bot },
];

export function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">
          <AlertTriangle size={18} />
        </div>
        <div>
          <p className="brand-kicker">SOC Platform</p>
          <h1>CyberThreat AI</h1>
        </div>
      </div>

      <nav className="nav">
        {items.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <Icon size={18} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="status-dot" />
        Threat sensors online
      </div>
    </aside>
  );
}
