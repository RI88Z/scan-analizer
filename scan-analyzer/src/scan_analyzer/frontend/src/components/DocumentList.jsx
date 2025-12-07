import React from "react";

export default function DocumentList({ documents, selectedIndex, onSelect }) {
  if (!documents || documents.length === 0) {
    return <div className="card">No documents loaded.</div>;
  }

  return (
    <div className="pages-panel">
      <div className="card">
        <div style={{ marginBottom: 10, color: "var(--text-secondary)" }}>Documents</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          {documents.map((doc, i) => {
            // Get first page for thumbnail
            const firstPage = doc.pages[0];

            return (
              <div
                key={i}
                className={`page-row ${selectedIndex === i ? "selected" : ""}`}
                onClick={() => onSelect(i)}
              >
                {firstPage.url && (firstPage.file.type.startsWith("image") ? (
                  <img src={firstPage.url} alt={`thumb-${i}`} className="page-thumb" />
                ) : (
                  <div className="page-thumb" style={{ display: "flex", alignItems: "center", justifyContent: "center", color: "var(--text-secondary)" }}>
                    PDF
                  </div>
                ))}
                <div style={{ display: "flex", flexDirection: "column" }}>
                  <div style={{ fontSize: 14 }}>{doc.file_name}</div>
                  <div style={{ fontSize: 12, color: "var(--text-secondary)" }}>
                    {doc.pages.length} page{doc.pages.length !== 1 ? 's' : ''}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
