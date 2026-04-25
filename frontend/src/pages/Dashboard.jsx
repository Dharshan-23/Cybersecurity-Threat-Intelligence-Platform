import { useEffect, useState } from 'react';
import {
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertCard } from '../components/AlertCard';
import { SectionCard } from '../components/SectionCard';
import { StatCard } from '../components/StatCard';
import { api } from '../lib/api';

const COLORS = ['#00f0ff', '#00ffa3', '#ff4ecd', '#ffd166', '#4f7cff', '#ff6b6b'];

const trendData = [
  { day: 'Mon', threats: 14 },
  { day: 'Tue', threats: 18 },
  { day: 'Wed', threats: 22 },
  { day: 'Thu', threats: 19 },
  { day: 'Fri', threats: 28 },
  { day: 'Sat', threats: 24 },
  { day: 'Sun', threats: 31 },
];

const attackMap = [
  { region: 'North America', value: 31 },
  { region: 'Europe', value: 22 },
  { region: 'APAC', value: 27 },
  { region: 'Middle East', value: 11 },
  { region: 'LATAM', value: 9 },
];

export function Dashboard() {
  const [feed, setFeed] = useState([]);
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    api.getFeed().then((data) => setFeed(data.items)).catch(() => setFeed([]));
    api.getAlerts().then((data) => setAlerts(data.items)).catch(() => setAlerts([]));
  }, []);

  const categoryMap = feed.reduce((acc, item) => {
    acc[item.threat_type] = (acc[item.threat_type] || 0) + 1;
    return acc;
  }, {});

  const categoryData = Object.entries(categoryMap).map(([name, value]) => ({ name, value }));
  const criticalCount = alerts.filter((item) => item.severity === 'Critical').length;
  const highCount = alerts.filter((item) => item.severity === 'High').length;

  return (
    <div className="page-grid">
      <div className="hero-panel">
        <div>
          <p className="eyebrow">SOC Command View</p>
          <h2>Threat intelligence fused with explainable NLP decisions.</h2>
          <p className="hero-copy">
            Monitor cyber threats, analyze reports and logs, and prioritize response with severity scoring,
            summaries, recommendations, and highlighted indicators.
          </p>
        </div>
        <div className="hero-orbital">
          <div className="orb orb-a" />
          <div className="orb orb-b" />
          <div className="hero-kpis">
            <span>Live analysts: 12</span>
            <span>Signal confidence: 96%</span>
            <span>Pipeline latency: 1.2s</span>
          </div>
        </div>
      </div>

      <div className="stats-grid">
        <StatCard label="Total Threats Detected" value={feed.length + alerts.length} detail="Across feed and internal alerts" />
        <StatCard label="Critical Alerts" value={criticalCount} detail="Requires immediate containment" accent="pink" />
        <StatCard label="High Severity" value={highCount} detail="Escalated for triage" accent="green" />
        <StatCard label="Protected Assets" value="148" detail="Endpoints and servers under watch" accent="amber" />
      </div>

      <SectionCard title="Threat Categories" subtitle="Classification Snapshot">
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={92} innerRadius={58}>
                {categoryData.map((entry, index) => (
                  <Cell key={entry.name} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </SectionCard>

      <SectionCard title="Threat Trends" subtitle="7-Day Pulse">
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={trendData}>
              <XAxis dataKey="day" stroke="#6f86a6" />
              <YAxis stroke="#6f86a6" />
              <Tooltip />
              <Line type="monotone" dataKey="threats" stroke="#00f0ff" strokeWidth={3} dot={{ r: 4 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </SectionCard>

      <SectionCard title="Attack Distribution" subtitle="Global Hotspots">
        <div className="map-grid">
          {attackMap.map((item) => (
            <div key={item.region} className="map-card">
              <span>{item.region}</span>
              <strong>{item.value}%</strong>
              <div className="map-bar">
                <div style={{ width: `${item.value}%` }} />
              </div>
            </div>
          ))}
        </div>
      </SectionCard>

      <SectionCard title="Recent Alerts" subtitle="Top Priority Queue">
        <div className="alerts-grid">
          {alerts.slice(0, 3).map((alert) => (
            <AlertCard key={alert.id} alert={alert} />
          ))}
        </div>
      </SectionCard>
    </div>
  );
}
