import { Suspense, lazy } from 'react';
import { Route, Routes } from 'react-router-dom';
import { Sidebar } from './components/Sidebar';

const Dashboard = lazy(() => import('./pages/Dashboard').then((module) => ({ default: module.Dashboard })));
const ThreatAnalyzer = lazy(() => import('./pages/ThreatAnalyzer').then((module) => ({ default: module.ThreatAnalyzer })));
const LiveThreatFeed = lazy(() => import('./pages/LiveThreatFeed').then((module) => ({ default: module.LiveThreatFeed })));
const LogAnalyzer = lazy(() => import('./pages/LogAnalyzer').then((module) => ({ default: module.LogAnalyzer })));
const AlertsRecommendations = lazy(() =>
  import('./pages/AlertsRecommendations').then((module) => ({ default: module.AlertsRecommendations })),
);
const ChatbotAssistant = lazy(() =>
  import('./pages/ChatbotAssistant').then((module) => ({ default: module.ChatbotAssistant })),
);

function App() {
  return (
    <div className="app-shell">
      <Sidebar />
      <main className="content-shell">
        <header className="topbar">
          <div>
            <p className="eyebrow">Cybersecurity Threat Intelligence Platform</p>
            <h1>CyberThreat AI</h1>
          </div>
          <div className="topbar-status">
            <span className="live-pill">AI online</span>
            <span className="live-pill muted">Zero Trust Mode</span>
          </div>
        </header>

        <Suspense fallback={<div className="panel">Loading secure workspace...</div>}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/threat-analyzer" element={<ThreatAnalyzer />} />
            <Route path="/live-feed" element={<LiveThreatFeed />} />
            <Route path="/log-analyzer" element={<LogAnalyzer />} />
            <Route path="/alerts" element={<AlertsRecommendations />} />
            <Route path="/chatbot" element={<ChatbotAssistant />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  );
}

export default App;
