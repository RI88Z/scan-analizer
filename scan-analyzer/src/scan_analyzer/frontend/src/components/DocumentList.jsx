import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function DocumentList({ documents, selectedIndex, onSelect, availableLanguages = [], onLanguageChange, onDeleteDocument }) {
  const [deleting, setDeleting] = useState(null);

  if (!documents || documents.length === 0) {
    return <div className="card">No documents loaded.</div>;
  }

  const handleDelete = async (e, docIdx) => {
    e.stopPropagation();
    const doc = documents[docIdx];

    if (!window.confirm(`Delete "${doc.file_name}"?`)) {
      return;
    }

    setDeleting(doc.document_id);
    try {
      await apiClient.deleteDocument(doc.document_id);
      if (onDeleteDocument) {
        onDeleteDocument(docIdx);
      }
    } catch (error) {
      console.error('Failed to delete document:', error);
      alert('Failed to delete document: ' + error.message);
    } finally {
      setDeleting(null);
    }
  };

  const handleLanguageSelect = (e, docIdx) => {
    e.stopPropagation();
    onLanguageChange(documents[docIdx].document_id, docIdx, e.target.value);
  };

  // Check OCR status: 'no-ocr' | 'has-text' | 'no-text'
  const getOcrStatus = (doc) => {
    const ocrWasRun = doc.pages?.some(page => page.ocrCompleted === true);
    const hasAnyText = doc.pages?.some(page => page.text && page.text.trim().length > 0);

    if (!ocrWasRun) {
      return 'no-ocr';
    } else if (hasAnyText) {
      return 'has-text';
    } else {
      return 'no-text';
    }
  };

  const renderOcrBadge = (status) => {
    switch (status) {
      case 'has-text':
        return (
          <span
            title="OCR completed - text found"
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: "rgba(0, 255, 0, 0.15)",
              color: "#4caf50",
              fontSize: 9,
              padding: "3px 6px",
              borderRadius: "4px",
              cursor: "help",
              whiteSpace: "nowrap"
            }}
          >
            ✓ OCR
          </span>
        );
      case 'no-text':
        return (
          <span
            title="OCR completed but no text was found"
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: "rgba(255, 100, 100, 0.2)",
              color: "#ff6b6b",
              fontSize: 9,
              padding: "3px 6px",
              borderRadius: "4px",
              cursor: "help",
              whiteSpace: "nowrap"
            }}
          >
            ✗ No text
          </span>
        );
      case 'no-ocr':
      default:
        return (
          <span
            title="OCR not run yet - click 'Recognize' to run OCR"
            style={{
              display: "inline-flex",
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: "rgba(255, 193, 7, 0.2)",
              color: "#ffc107",
              fontSize: 9,
              padding: "3px 6px",
              borderRadius: "4px",
              cursor: "help",
              whiteSpace: "nowrap"
            }}
          >
            ⚠️ No OCR
          </span>
        );
    }
  };

  return (
    <div className="pages-panel">
      <div className="card">
        <div style={{ marginBottom: 12, color: "var(--text-secondary)", fontSize: 15, fontWeight: 500 }}>
          📁 Documents ({documents.length})
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          {documents.map((doc, i) => {
            const firstPage = doc.pages[0];
            const ocrStatus = getOcrStatus(doc);

            return (
              <div
                key={i}
                className={`page-row ${selectedIndex === i ? "selected" : ""}`}
                onClick={() => onSelect(i)}
                style={{ padding: "12px", minHeight: "70px" }}
              >
                {firstPage.url && (firstPage.file.type.startsWith("image") ? (
                  <img src={firstPage.url} alt={`thumb-${i}`} className="page-thumb" style={{ width: 50, height: 50 }} />
                ) : (
                  <div className="page-thumb" style={{ width: 50, height: 50, display: "flex", alignItems: "center", justifyContent: "center", color: "var(--text-secondary)", fontSize: 12 }}>
                    PDF
                  </div>
                ))}
                <div style={{ display: "flex", flexDirection: "column", flex: 1, gap: 4 }}>
                  <div style={{ fontSize: 14, fontWeight: 500 }}>
                    {doc.file_name}
                  </div>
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
                {/* OCR status and delete button stacked vertically */}
                <div style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 6,
                  marginLeft: 8
                }}>
                  {renderOcrBadge(ocrStatus)}
                  <button
                    onClick={(e) => handleDelete(e, i)}
                    disabled={deleting === doc.document_id}
                    style={{
                      background: deleting === doc.document_id ? "#ccc" : "#ff4444",
                      color: "white",
                      border: "none",
                      borderRadius: "4px",
                      width: "24px",
                      height: "24px",
                      cursor: deleting === doc.document_id ? "not-allowed" : "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      fontSize: "12px"
                    }}
                    title="Delete document"
                  >
                    {deleting === doc.document_id ? '...' : '✕'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}