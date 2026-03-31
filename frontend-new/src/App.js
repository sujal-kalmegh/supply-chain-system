import React, { useState, useCallback } from 'react';
import './App.css';
import PredictForm      from './components/PredictForm';
import ResultPanel      from './components/ResultPanel';
import BlockchainLedger from './components/BlockchainLedger';
import RiskChart        from './components/RiskChart';
import LogTerminal      from './components/LogTerminal';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const DEFAULT_VALUES = {
  competitor_price_index: 1.0,
  economic_index:         1.0,
  sales_revenue:          50000,
  sales_units:            400,
};

function ts() {
  return new Date().toLocaleTimeString('en-US', { hour12: false });
}

export default function App() {
  const [values,   setValues]   = useState(DEFAULT_VALUES);
  const [result,   setResult]   = useState(null);
  const [history,  setHistory]  = useState([]);    // prediction history for chart
  const [chain,    setChain]    = useState([]);    // blockchain ledger
  const [loading,  setLoading]  = useState(false);
  const [logs,     setLogs]     = useState([
    { time: ts(), type: 'info', msg: 'SYSTEM INITIALISED — READY' },
    { time: ts(), type: '',     msg: 'Configure parameters and run prediction.' },
  ]);

  const addLog = useCallback((msg, type = '') => {
    setLogs(prev => [...prev.slice(-49), { time: ts(), type, msg }]);
  }, []);

  const handleChange = (key, val) => setValues(prev => ({ ...prev, [key]: val }));

  const handleSubmit = async () => {
    setLoading(true);
    addLog('Submitting prediction request…', 'info');

    try {
      const res = await fetch(`${API}/predict`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(values),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || `HTTP ${res.status}`);
      }

      const data = await res.json();
      setResult(data);
      setHistory(prev => [...prev, data]);

      addLog(`Risk Level: ${data.prediction.risk_level.toUpperCase()}  (conf: ${(data.prediction.confidence * 100).toFixed(1)}%)`,
        data.prediction.risk_level === 'High' ? 'warn' : '');
      addLog(`Anomaly: ${data.prediction.anomaly_status}  |  Score: ${data.prediction.anomaly_score}`,
        data.prediction.anomaly_status === 'Detected' ? 'warn' : '');
      addLog(`SHA-256: ${data.prediction.hash.slice(0, 20)}…`, 'info');
      addLog(`Block #${data.blockchain.block_index} → ${data.blockchain.status}`, 'info');
      addLog(`PBFT consensus: ${data.blockchain.consensus.matching_votes}/${data.blockchain.consensus.total_nodes} nodes agreed`, '');

      // Refresh chain from API
      const chainRes = await fetch(`${API}/chain`);
      const chainData = await chainRes.json();
      setChain(chainData.chain);

    } catch (e) {
      addLog(`ERROR: ${e.message}`, 'err');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-brand">
          <div className="header-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
            </svg>
          </div>
          <div>
            <div className="header-title">SUPPLY CHAIN SENTINEL</div>
            <div className="header-subtitle">ML RISK PREDICTION ⬡ BLOCKCHAIN AUDIT</div>
          </div>
        </div>
        <div className="header-status">
          <div className="status-dot" />
          <span className="status-label">SYSTEM ONLINE</span>
        </div>
      </header>

      {/* ── Main ── */}
      <div className="main-grid">

        {/* ── Left: Input ── */}
        <div>
          <div className="panel">
            <div className="panel-title">
              <span className="panel-title-dot" />
              INPUT PARAMETERS
            </div>
            <PredictForm
              values={values}
              onChange={handleChange}
              onSubmit={handleSubmit}
              loading={loading}
            />
          </div>

          {/* Stats summary */}
          {result && (
            <div className="panel" style={{ marginTop: 20 }}>
              <div className="panel-title">
                <span className="panel-title-dot" style={{ background:'var(--accent-purple)',
                  boxShadow:'0 0 6px var(--accent-purple)' }} />
                SESSION STATS
              </div>
              <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap: 8 }}>
                {[
                  ['TOTAL RUNS',    history.length],
                  ['HIGH RISK',     history.filter(h => h.prediction.risk_level === 'High').length],
                  ['ANOMALIES',     history.filter(h => h.prediction.anomaly_status === 'Detected').length],
                  ['BLOCKS MINED',  chain.length - 1],
                ].map(([k, v]) => (
                  <div key={k} style={{ background:'var(--bg-card)', padding:'10px 12px',
                    border:'1px solid var(--border-dim)', textAlign:'center' }}>
                    <div style={{ fontFamily:'Share Tech Mono,monospace', fontSize:'0.58rem',
                      color:'var(--text-secondary)', marginBottom:4 }}>{k}</div>
                    <div style={{ fontFamily:'Orbitron,sans-serif', fontSize:'1.2rem',
                      fontWeight:700, color:'var(--accent-cyan)' }}>{v}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Log terminal */}
          <div className="panel" style={{ marginTop: 20 }}>
            <div className="panel-title">
              <span className="panel-title-dot" style={{ background:'var(--accent-green)',
                boxShadow:'0 0 6px var(--accent-green)' }} />
              SYSTEM LOG
            </div>
            <LogTerminal logs={logs} />
          </div>
        </div>

        {/* ── Right: Results ── */}
        <div>
          <div className="panel">
            <div className="panel-title">
              <span className="panel-title-dot" />
              PREDICTION OUTPUT
            </div>
            <ResultPanel result={result} />
          </div>

          <RiskChart history={history} />
          <BlockchainLedger chain={chain} />
        </div>
      </div>

      <div className="version-tag">
        SUPPLY CHAIN SENTINEL v1.0.0 — ML+BLOCKCHAIN RISK SYSTEM — {new Date().getFullYear()}
      </div>
    </div>
  );
}