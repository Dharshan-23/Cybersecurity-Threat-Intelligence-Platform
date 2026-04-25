import { useEffect, useState } from 'react';
import { SectionCard } from '../components/SectionCard';
import { api } from '../lib/api';

export function LiveThreatFeed() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    api.getFeed().then((data) => setItems(data.items)).catch(() => setItems([]));
  }, []);

  return (
    <SectionCard title="Live Threat Feed" subtitle="Curated Cyber Intelligence">
      <div className="feed-grid">
        {items.map((item) => (
          <article className="feed-card" key={item.id}>
            <div className="feed-topline">
              <span className={`severity-badge severity-${item.severity.toLowerCase()}`}>{item.severity}</span>
              <span>{item.source}</span>
            </div>
            <h3>{item.title}</h3>
            <p>{item.summary}</p>
            <div className="meta-row">
              <span>{item.threat_type}</span>
              <span>Risk {item.risk_score}</span>
              <span>{new Date(item.published_at).toLocaleDateString()}</span>
            </div>
          </article>
        ))}
      </div>
    </SectionCard>
  );
}
