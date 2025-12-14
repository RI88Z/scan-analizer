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
              padding: "2px 5px",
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
              padding: "2px 5px",
              borderRadius: "4px",
              cursor: "help",
              whiteSpace: "nowrap"
            }}
          >
            ✗ None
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
              padding: "2px 5px",
              borderRadius: "4px",
              cursor: "help",
              whiteSpace: "nowrap"
            }}
          >
            ⚠ No OCR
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
                style={{ padding: "10px", minHeight: "60px" }}
              >
                {/* Thumbnail */}
                {firstPage.url && (firstPage.file?.type?.startsWith("image") ? (
                  <img src={firstPage.url} alt={`thumb-${i}`} className="page-thumb" style={{ width: 40, height: 40, flexShrink: 0 }} />
                ) : (
                  <div className="page-thumb" style={{ width: 40, height: 40, flexShrink: 0, display: "flex", alignItems: "center", justifyContent: "center", color: "var(--text-secondary)", fontSize: 11 }}>
                    PDF
                  </div>
                ))}

                {/* Document Info */}
                <div style={{ display: "flex", flexDirection: "column", flex: 1, minWidth: 0, gap: 3 }}>
                  <div style={{
                    fontSize: 13,
                    fontWeight: 500,
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap"
                  }}>
                    {doc.file_name}
                  </div>
                  <div style={{ fontSize: 11, color: "var(--text-secondary)", display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
                    <span>{doc.pages.length} pg</span>
                    <select
                      value={doc.language || "en"}
                      onChange={(e) => handleLanguageSelect(e, i)}
                      onClick={(e) => e.stopPropagation()}
                      style={{
                        padding: "1px 4px",
                        fontSize: 10,
                        backgroundColor: "var(--bg-secondary)",
                        color: "var(--text-primary)",
                        border: "1px solid var(--border)",
                        borderRadius: "3px",
                        cursor: "pointer",
                        maxWidth: "80px"
                      }}
                    >
                      {availableLanguages.map((lang) => (
                        <option key={lang.code} value={lang.code}>
                          {lang.code.toUpperCase()}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Actions - OCR badge and delete */}
                <div style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "flex-end",
                  gap: 4,
                  flexShrink: 0
                }}>
                  {renderOcrBadge(ocrStatus)}
                  <button
                    onClick={(e) => handleDelete(e, i)}
                    disabled={deleting === doc.document_id}
                    style={{
                      background: deleting === doc.document_id ? "#ccc" : "#ff4444",
                      color: "white",
                      border: "none",
                      borderRadius: "3px",
                      width: "20px",
                      height: "20px",
                      cursor: deleting === doc.document_id ? "not-allowed" : "pointer",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      fontSize: "10px",
                      padding: 0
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