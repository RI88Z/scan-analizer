import React from "react";

export default function PageList({ pages, selectedIndex, onSelect }){
  if(!pages || pages.length === 0){
    return <div className="card">Brak załadowanych stron.</div>;
  }

  return (
    <div className="pages-panel">
      <div className="card">
        <div style={{marginBottom:10, color:"var(--muted)"}}>Strony dokumentu</div>
        <div style={{display:"flex", flexDirection:"column", gap:8}}>
          {pages.map((p, i) => (
            <div key={i} className={`page-row ${selectedIndex === i ? "selected" : ""}`} onClick={() => onSelect(i)}>
              {p.url && (p.file.type.startsWith("image") ? (
                <img src={p.url} alt={`thumb-${i}`} className="page-thumb" />
              ) : (
                <div className="page-thumb" style={{display:"flex", alignItems:"center", justifyContent:"center", color:"var(--muted)"}}>
                  PDF
                </div>
              ))}
              <div style={{display:"flex", flexDirection:"column"}}>
                <div style={{fontSize:14}}>{p.file.name}</div>
                <div style={{fontSize:12, color:"var(--muted)"}}>{p.file.type || "unknown"}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
