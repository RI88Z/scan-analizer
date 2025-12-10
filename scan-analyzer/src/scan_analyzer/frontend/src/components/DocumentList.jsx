import React from "react";

export default function DocumentList({ documents, selectedIndex, onSelect, availableLanguages = [], onLanguageChange }) {
  if (!documents || documents.length === 0) {
    return <div className="card">No documents loaded.</div>;
  }

  const handleLanguageSelect = (e, docIdx) => {
    e.stopPropagation(); // Prevent document selection when changing language
    onLanguageChange(documents[docIdx].document_id, docIdx, e.target.value);
  };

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
                <div style={{ display: "flex", flexDirection: "column", flex: 1 }}>
                  <div style={{ fontSize: 14 }}>{doc.file_name}</div>
                  <div style={{ fontSize: 12, color: "var(--text-secondary)", display: "flex", alignItems: "center", gap: 8 }}>
                    <span>{doc.pages.length} page{doc.pages.length !== 1 ? 's' : ''}</span>
                    <select
                      value={doc.language || "en"}
                      onChange={(e) => handleLanguageSelect(e, i)}
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        padding: "2px 6px",
                        fontSize: 11,
                        backgroundColor: "var(--bg-secondary)",
                        color: "var(--text-primary)",
                        border: "1px solid var(--border)",
                        borderRadius: "4px",
                        cursor: "pointer"
                      }}
                    >
                      {availableLanguages.map((lang) => (
                        <option key={lang.code} value={lang.code}>
                          {lang.name} ({lang.code})
                        </option>
                      ))}
                    </select>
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
