export function StatCard({ label, value, detail, accent = 'blue' }) {
  return (
    <div className={`panel stat-card accent-${accent}`}>
      <p className="eyebrow">{label}</p>
      <h3>{value}</h3>
      <span>{detail}</span>
    </div>
  );
}
