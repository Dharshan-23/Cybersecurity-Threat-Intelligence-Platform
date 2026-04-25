import { useState } from 'react';
import { SectionCard } from '../components/SectionCard';
import { api } from '../lib/api';

const sampleLogs = `Apr 24 09:11:22 vpn01 failed password for admin from 185.23.1.99
Apr 24 09:11:28 vpn01 failed password for admin from 185.23.1.99
Apr 24 09:12:10 winhost powershell -EncodedCommand SQBFAFgA
Apr 24 09:14:03 fs01 vssadmin delete shadows /all /quiet`;

export function LogAnalyzer() {
  const [logs, setLogs] = useState(sampleLogs);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const onFileChange = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const content = await file.text();
    setLogs(content);
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.analyzeLogs(logs);
      setResult(data);
    } catch (err) {
      setError('Unable to analyze logs. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="two-column-page">
      <SectionCard title="Log Analyzer" subtitle="Anomaly Detection">
        <textarea
          className="cyber-textarea tall"
          value={logs}
          onChange={(event) => setLogs(event.target.value)}
          placeholder="Paste raw logs or upload a file..."
        />
        <div className="action-row">
          <input type="file" className="file-input" onChange={onFileChange} />
          <button className="primary-btn" onClick={handleAnalyze} disabled={loading}>
            {loading ? 'Scanning...' : 'Scan Logs'}
          </button>
        </div>
        {error && <p className="error-text">{error}</p>}
      </SectionCard>

      <SectionCard title="Anomaly Findings" subtitle="Suspicious Patterns">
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
                <span>Risk Score</span>
                <strong>{result.risk_score}/100</strong>
              </div>
            </div>

            <div className="panel inset-panel">
              <p className="eyebrow">Explanation</p>
              <p>{result.explanation}</p>
            </div>

            <div className="log-findings">
              {result.suspicious_lines.map((item) => (
                <div key={`${item.line_number}-${item.content}`} className="log-line-card">
                  <div className="log-meta">
                    <span>Line {item.line_number}</span>
                    <span>{item.threat_type}</span>
                    <span>Score {item.score}</span>
                  </div>
                  <code>{item.content}</code>
                  <ul className="recommendation-list">
                    {item.reasons.map((reason) => (
                      <li key={reason}>{reason}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className="empty-state">Upload or paste logs to surface suspicious lines, threat type, and anomaly explanations.</p>
        )}
      </SectionCard>
    </div>
  );
}
