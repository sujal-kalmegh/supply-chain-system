import React from 'react';

const fields = [
  { key: 'competitor_price_index', label: 'Competitor Price Index', min: 0.5, max: 1.5, step: 0.01 },
  { key: 'economic_index',         label: 'Economic Index',         min: 0.5, max: 1.5, step: 0.01 },
  { key: 'sales_revenue',          label: 'Sales Revenue (USD)',    min: 10000, max: 100000, step: 500 },
  { key: 'sales_units',            label: 'Sales Units',            min: 50, max: 1000, step: 1 },
];

export default function PredictForm({ values, onChange, onSubmit, loading }) {
  return (
    <form onSubmit={e => { e.preventDefault(); onSubmit(); }}>
      {fields.map(f => (
        <div className="field" key={f.key}>
          <div className="field-label">
            <span>{f.label}</span>
            <span className="field-value-badge">
              {f.key.includes('revenue')
                ? `$${Number(values[f.key]).toLocaleString()}`
                : values[f.key]}
            </span>
          </div>
          <input
            type="range"
            className="slider"
            min={f.min} max={f.max} step={f.step}
            value={values[f.key]}
            onChange={e => onChange(f.key,
              f.key === 'sales_units' ? parseInt(e.target.value) : parseFloat(e.target.value)
            )}
          />
          <div style={{ display:'flex', justifyContent:'space-between',
            fontFamily:'Share Tech Mono,monospace', fontSize:'0.58rem',
            color:'var(--text-dim)', marginTop:'4px' }}>
            <span>{f.min}</span><span>{f.max}</span>
          </div>
        </div>
      ))}

      <button className="btn-predict" type="submit" disabled={loading}>
        {loading ? <><span className="spinner" />ANALYSING…</> : '▶  RUN PREDICTION'}
      </button>
    </form>
  );
}