import React, { useEffect, useRef } from 'react';

export default function BlockchainLedger({ chain }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chain]);

  if (!chain || chain.length === 0) return null;

  return (
    <div className="panel blockchain-panel">
      <div className="panel-title">
        <span className="panel-title-dot" style={{ background: 'var(--accent-purple)',
          boxShadow: '0 0 6px var(--accent-purple)' }} />
        CHAIN LEDGER — {chain.length} BLOCK{chain.length !== 1 ? 'S' : ''}
      </div>

      <div className="block-chain-visual">
        {chain.map((block, idx) => {
          const isGenesis = idx === 0;
          const risk = block.data?.risk_level;
          return (
            <React.Fragment key={block.hash}>
              <div className={`chain-block ${isGenesis ? 'genesis' : 'committed'}`}>
                <div className="block-index">#{block.index}</div>
                <div style={{ flex: 1 }}>
                  <div className="block-hash-mini">{block.hash}</div>
                  {!isGenesis && (
                    <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.55rem',
                      color: risk === 'High' ? 'var(--accent-red)' : 'var(--accent-green)',
                      marginTop: 3 }}>
                      {risk ? `RISK: ${risk.toUpperCase()}` : 'GENESIS'}
                    </div>
                  )}
                  {isGenesis && (
                    <div style={{ fontFamily: 'Share Tech Mono,monospace', fontSize: '0.55rem',
                      color: 'var(--accent-purple)', marginTop: 3 }}>GENESIS BLOCK</div>
                  )}
                </div>
                <span className={`block-status ${isGenesis ? 'genesis' : 'committed'}`}>
                  {isGenesis ? 'ORIGIN' : 'OK'}
                </span>
              </div>
              {idx < chain.length - 1 && <div className="chain-connector" />}
            </React.Fragment>
          );
        })}
        <div ref={bottomRef} />
      </div>
    </div>
  );
}