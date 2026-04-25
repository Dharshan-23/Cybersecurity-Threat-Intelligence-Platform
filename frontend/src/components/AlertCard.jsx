export function AlertCard({ alert }) {
  return (
    <article className="alert-card">
      <div className="alert-topline">
        <span className={`severity-badge severity-${alert.severity.toLowerCase()}`}>{alert.severity}</span>
        <span className="risk-pill">Risk {alert.risk_score}</span>
      </div>
      <h3>{alert.title}</h3>
      <p>{alert.summary || alert.description}</p>
      <div className="meta-row">
        <span>{alert.threat_type}</span>
        <span>Confidence {(alert.confidence * 100).toFixed(0)}%</span>
      </div>
      <ul className="recommendation-list">
        {alert.recommendations?.slice(0, 3).map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </article>
  );
}
