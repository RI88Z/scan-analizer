import React from "react";

export default function Header({ title, subtitle }){
  return (
    <div style={{marginBottom:12}}>
      <div className="title">{title}</div>
      {subtitle && <div style={{color:"var(--muted)", fontSize:13, marginTop:6}}>{subtitle}</div>}
    </div>
  );
}
