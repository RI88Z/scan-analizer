import React from "react";
import { NavLink } from "react-router-dom";

export default function NavBar(){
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
        <NavLink to="/" end className={({isActive}) => isActive ? "active" : ""}>Home</NavLink>
        <NavLink to="/about" className={({isActive}) => isActive ? "active" : ""}>About</NavLink>
      </div>
    </nav>
  );
}