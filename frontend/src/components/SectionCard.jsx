export function SectionCard({ title, subtitle, children, actions }) {
  return (
    <section className="panel">
      <div className="section-header">
        <div>
          <p className="eyebrow">{subtitle}</p>
          <h2>{title}</h2>
        </div>
        {actions}
      </div>
      {children}
    </section>
  );
}
