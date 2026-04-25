import { useEffect, useState } from 'react';
import { AlertCard } from '../components/AlertCard';
import { SectionCard } from '../components/SectionCard';
import { api } from '../lib/api';

export function AlertsRecommendations() {
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    api.getAlerts().then((data) => setAlerts(data.items)).catch(() => setAlerts([]));
  }, []);

  return (
    <SectionCard title="Alerts & Recommendations" subtitle="Response Queue">
      <div className="alerts-grid">
        {alerts.map((alert) => (
          <AlertCard key={alert.id} alert={alert} />
        ))}
      </div>
    </SectionCard>
  );
}
