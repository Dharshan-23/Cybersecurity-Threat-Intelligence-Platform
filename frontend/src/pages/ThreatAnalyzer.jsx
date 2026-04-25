import { useState } from 'react';
import { SectionCard } from '../components/SectionCard';
import { api } from '../lib/api';

const sampleText =
  'Urgent action required: employees received a spoofed finance email asking them to verify your account through a login page. Analysts suspect credential theft and possible privilege escalation if the account is already compromised.';

export function ThreatAnalyzer() {
  const [text, setText] = useState(sampleText);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleAnalyze = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.analyzeText(text);
      setResult(data);
    } catch (err) {
      setError('Unable to analyze threat text. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="two-column-page">
      <SectionCard title="Threat Analyzer" subtitle="Free-Text Intelligence">
        <textarea
          className="cyber-textarea"
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Paste an email, report, advisory, or suspicious message..."
        />
        <div className="action-row">
          <button className="primary-btn" onClick={handleAnalyze} disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze Threat'}
          </button>
          <button className="ghost-btn" onClick={() => setText(sampleText)}>
            Load Sample
          </button>
        </div>
        {error && <p className="error-text">{error}</p>}
      </SectionCard>

      <SectionCard title="Analysis Result" subtitle="Explainable AI Output">
        {result ? (
          <div className="analysis-stack">
            <div className="result-grid">
              <div className="info-block">
                <span>Threat Type</span>
                <strong>{result.threat_type}</strong>
              </div>
              <div className="info-block">
                <span>Severity</span>
                <strong>{result.severity}</strong>
              </div>
              <div className="info-block">
                <span>Confidence</span>
                <strong>{(result.confidence * 100).toFixed(0)}%</strong>
              </div>
              <div className="info-block">
                <span>Risk Score</span>
                <strong>{result.risk_score}/100</strong>
              </div>
            </div>

            <div className="panel inset-panel">
              <p className="eyebrow">Summary</p>
              <p>{result.summary}</p>
            </div>

            <div className="panel inset-panel">
              <p className="eyebrow">Highlighted Evidence</p>
              <p className="highlighted-text">
                {result.highlights.map((part, index) => (
                  <span key={`${part.text}-${index}`} className={part.highlight ? 'text-highlight' : ''}>
                    {part.text}
                  </span>
                ))}
              </p>
            </div>

            <div className="token-row">
              {result.keywords.map((keyword) => (
                <span key={keyword} className="token-chip">
                  {keyword}
                </span>
              ))}
            </div>

            <div className="panel inset-panel">
              <p className="eyebrow">Why It Was Classified</p>
              <div className="explain-list">
                {result.explainability.map((item) => (
                  <div key={`${item.keyword}-${item.category}`} className="explain-item">
                    <strong>{item.keyword}</strong>
                    <span>{item.rationale}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <p className="empty-state">Run an analysis to see classification, summary, keywords, confidence, and explainability.</p>
        )}
      </SectionCard>
    </div>
  );
}
