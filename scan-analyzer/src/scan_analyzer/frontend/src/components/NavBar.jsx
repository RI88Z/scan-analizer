import React from "react";
import { NavLink } from "react-router-dom";

export default function NavBar({ onOpenSessions, currentSessionId }){
  return (
    <nav className="nav">
      <div className="brand">
        <div className="logo">S</div>
        <div>
          <div style={{fontSize:16, color:"var(--neon-blue)", fontWeight:700}}>Scan Analyzer</div>
          <div style={{fontSize:11, color:"var(--text-secondary)"}}>OCR & Document Processing</div>
        </div>
      </div>

      <div className="navlinks">
        {/* Session Switcher Button */}
        <button
          onClick={onOpenSessions}
          className="session-btn"
          style={{
            background: 'rgba(0, 243, 255, 0.1)',
            border: '1px solid rgba(0, 243, 255, 0.3)',
            color: 'var(--neon-blue)',
            padding: '6px 12px',
            borderRadius: '4px',
            marginRight: '20px',
            cursor: 'pointer',
            fontSize: '0.85rem',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            transition: 'all 0.2s'
          }}
          title="Switch Session"
        >
          <span>📁</span>
          <span style={{ fontWeight: 500 }}>Sessions</span>
          {currentSessionId && (
            <span style={{
              opacity: 0.7,
              fontSize: '0.75rem',
              borderLeft: '1px solid rgba(0,243,255,0.3)',
              paddingLeft: '8px',
              fontFamily: 'monospace'
            }}>
              {currentSessionId.slice(0, 8)}...
            </span>
          )}
        </button>

        <NavLink to="/" end className={({isActive}) => isActive ? "active" : ""}>Home</NavLink>
        <NavLink to="/about" className={({isActive}) => isActive ? "active" : ""}>About</NavLink>
      </div>
    </nav>
  );
}