import React, { useEffect, useRef } from 'react';

export default function LogTerminal({ logs }) {
  const endRef = useRef(null);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [logs]);

  return (
    <div className="log-terminal">
      {logs.map((log, i) => (
        <div key={i} className="log-line">
          <span className="dim">[{log.time}] </span>
          <span className={log.type}>{log.msg}</span>
        </div>
      ))}
      <div ref={endRef} />
    </div>
  );
}