import React from 'react';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, ReferenceLine
} from 'recharts';

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{
      background: 'var(--bg-card)',
      border: '1px solid var(--border-glow)',
      padding: '8px 12px',
      fontFamily: 'Share Tech Mono,monospace',
      fontSize: '0.65rem',
    }}>
      {payload.map(p => (
        <div key={p.name} style={{ color: p.color }}>
          {p.name.toUpperCase()}: {typeof p.value === 'number' ? p.value.toFixed(3) : p.value}
        </div>
      ))}
    </div>
  );
};

export default function RiskChart({ history }) {
  if (!history || history.length === 0) return null;

  const data = history.map((h, i) => ({
    n:          i + 1,
    confidence: h.prediction.confidence,
    anomaly:    Math.abs(h.prediction.anomaly_score),
    risk:       h.prediction.risk_level === 'High' ? 1 : 0,
  }));

  return (
    <div className="panel chart-panel">
      <div className="panel-title">
        <span className="panel-title-dot" style={{ background: 'var(--accent-cyan)',
          boxShadow: '0 0 6px var(--accent-cyan)' }} />
        PREDICTION HISTORY — {data.length} RUN{data.length !== 1 ? 'S' : ''}
      </div>

      <ResponsiveContainer width="100%" height={180}>
        <LineChart data={data} margin={{ top: 4, right: 16, bottom: 0, left: -10 }}>
          <CartesianGrid stroke="var(--border-dim)" strokeDasharray="3 3" />
          <XAxis dataKey="n" stroke="var(--text-dim)" tick={{ fontSize: 10 }} />
          <YAxis domain={[0, 1]} stroke="var(--text-dim)" tick={{ fontSize: 10 }} />
          <Tooltip content={<CustomTooltip />} />
          <ReferenceLine y={0.5} stroke="var(--border-glow)" strokeDasharray="4 4" />
          <Line type="monotone" dataKey="confidence"
            stroke="var(--accent-blue)" strokeWidth={2} dot={{ r: 3, fill: 'var(--accent-blue)' }}
            name="confidence" />
          <Line type="monotone" dataKey="anomaly"
            stroke="var(--accent-amber)" strokeWidth={2} dot={{ r: 3, fill: 'var(--accent-amber)' }}
            name="anomaly" />
          <Line type="monotone" dataKey="risk"
            stroke="var(--accent-red)" strokeWidth={1.5} strokeDasharray="4 2"
            dot={{ r: 3, fill: 'var(--accent-red)' }} name="risk" />
        </LineChart>
      </ResponsiveContainer>

      <div style={{ display: 'flex', gap: 16, marginTop: 10, justifyContent: 'center' }}>
        {[
          { color: 'var(--accent-blue)',  label: 'CONFIDENCE' },
          { color: 'var(--accent-amber)', label: 'ANOMALY SCORE' },
          { color: 'var(--accent-red)',   label: 'RISK FLAG' },
        ].map(l => (
          <div key={l.label} style={{ display: 'flex', alignItems: 'center', gap: 6,
            fontFamily: 'Share Tech Mono,monospace', fontSize: '0.58rem', color: l.color }}>
            <div style={{ width: 16, height: 2, background: l.color }} />
            {l.label}
          </div>
        ))}
      </div>
    </div>
  );
}