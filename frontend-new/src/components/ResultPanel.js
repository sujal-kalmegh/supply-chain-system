import React from 'react';

function ConfidenceBar({ confidence, riskLevel }) {
  const pct = Math.round(confidence * 100);
  return (
    <div style={{ marginTop: 10 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between',
        fontFamily: 'Share Tech Mono,monospace', fontSize: '0.6rem',
        color: 'var(--text-secondary)', marginBottom: 4 }}>
        <span>CONFIDENCE</span><span>{pct}%</span>
      </div>
      <div className="confidence-bar">
        <div
          className={`confidence-fill ${riskLevel === 'High' ? 'high-risk' : 'low-risk'}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

function ConsensusNodes({ consensus }) {
  const { total_nodes, faulty_nodes, matching_votes } = consensus;
  return (
    <div>
      <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.6rem',
        color: 'var(--text-secondary)', marginBottom: 8, letterSpacing: '0.1em' }}>
        PBFT NODE VOTES — QUORUM: {consensus.quorum_required}/{total_nodes}
      </div>
      <div className="consensus-grid">
        {Array.from({ length: total_nodes }).map((_, i) => {
          const isFaulty = i < faulty_nodes;
          const voted = !isFaulty;
          return (
            <div key={i} className={`node-badge ${isFaulty ? 'faulty' : 'honest'}`}>
              NODE-{i + 1}<br />
              {isFaulty ? '✗ FAULTY' : voted ? '✓ AGREE' : '? WAIT'}
            </div>
          );
        })}
      </div>
      <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.62rem',
        color: consensus.consensus_reached ? 'var(--accent-green)' : 'var(--accent-red)',
        marginTop: 10, letterSpacing: '0.08em' }}>
        {consensus.consensus_reached ? '✓ CONSENSUS REACHED' : '✗ CONSENSUS FAILED'}&nbsp;
        ({matching_votes}/{total_nodes} votes)
      </div>
    </div>
  );
}

export default function ResultPanel({ result }) {
  if (!result) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">⬡</div>
        <div className="empty-state-text">
          AWAITING INPUT<br />
          CONFIGURE PARAMETERS AND<br />
          EXECUTE PREDICTION ENGINE
        </div>
      </div>
    );
  }

  const { prediction, blockchain } = result;
  const isHigh   = prediction.risk_level === 'High';
  const isAnomal = prediction.anomaly_status === 'Detected';

  return (
    <div>
      {/* ── Risk + Anomaly cards ── */}
      <div className="result-grid">
        <div className={`result-card ${isHigh ? 'risk-high' : 'risk-low'}`}>
          <div className="result-card-label">RISK LEVEL</div>
          <div className={`result-card-value ${isHigh ? 'high' : 'low'}`}>
            {prediction.risk_level.toUpperCase()}
          </div>
          <ConfidenceBar confidence={prediction.confidence} riskLevel={prediction.risk_level} />
        </div>

        <div className={`result-card ${isAnomal ? 'anomaly' : 'normal'}`}>
          <div className="result-card-label">ANOMALY STATUS</div>
          <div className={`result-card-value ${isAnomal ? 'detect' : 'normal-v'}`}>
            {isAnomal ? 'DETECTED' : 'NORMAL'}
          </div>
          <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.6rem',
            color: 'var(--text-secondary)', marginTop: 10 }}>
            SCORE: {prediction.anomaly_score}
          </div>
        </div>

        <div className="result-card hash-card">
          <div className="result-card-label">SHA-256 HASH</div>
          <div className="result-hash">{prediction.hash}</div>
        </div>
      </div>

      {/* ── Blockchain block info ── */}
      <div className="panel" style={{ marginBottom: 20 }}>
        <div className="panel-title">
          <span className="panel-title-dot" />
          BLOCKCHAIN RECORD
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 16 }}>
          {[
            ['BLOCK INDEX', `#${blockchain.block_index}`],
            ['STATUS', blockchain.status],
            ['MODEL VER', prediction.model_version],
            ['TIMESTAMP', new Date(prediction.timestamp).toLocaleTimeString()],
          ].map(([k, v]) => (
            <div key={k} style={{ background: 'var(--bg-card)', padding: '10px 12px',
              border: '1px solid var(--border-dim)' }}>
              <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.58rem',
                color: 'var(--text-secondary)', marginBottom: 4 }}>{k}</div>
              <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.75rem',
                color: blockchain.status === 'COMMITTED' ? 'var(--accent-green)' : 'var(--accent-amber)' }}>
                {v}
              </div>
            </div>
          ))}
        </div>
        <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.6rem',
          color: 'var(--text-secondary)', marginBottom: 6 }}>BLOCK HASH</div>
        <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.62rem',
          color: 'var(--accent-blue)', wordBreak: 'break-all' }}>{blockchain.block_hash}</div>

        <div style={{ marginTop: 16, paddingTop: 16, borderTop: '1px solid var(--border-dim)' }}>
          <ConsensusNodes consensus={blockchain.consensus} />
        </div>
      </div>
    </div>
  );
}