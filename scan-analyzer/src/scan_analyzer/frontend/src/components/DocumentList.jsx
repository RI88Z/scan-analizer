import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function DocumentList({ documents, selectedIndex, onSelect, availableLanguages = [], onLanguageChange, onDeleteDocument, onUpdateText }) {
  const [deleting, setDeleting] = useState(null);
  const [recognizingAll, setRecognizingAll] = useState(false);
  const [ocrProgress, setOcrProgress] = useState({ current: 0, total: 0 });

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
    const ocrWasRun = doc.ocr_read || doc.pages?.some(page => page.ocrCompleted === true || page.ocr_completed === true);
    const hasAnyText = doc.pages?.some(page => page.text && page.text.trim().length > 0);

    if (!ocrWasRun && !hasAnyText) {
      return 'no-ocr';
    } else if (hasAnyText) {
      return 'has-text';
    } else {
      return 'no-text';
    }
  };

  // Get documents that haven't been OCR'd yet
  const getDocumentsNeedingOcr = () => {
    return documents.filter(doc => getOcrStatus(doc) === 'no-ocr');
  };

  // Handle "Recognize All" button click - same logic as PageViewer's handleRecognize
  const handleRecognizeAll = async () => {
    const docsNeedingOcr = getDocumentsNeedingOcr();

    if (docsNeedingOcr.length === 0) {
      alert('All documents have already been processed with OCR.');
      return;
    }

    if (!window.confirm(`Run OCR on ${docsNeedingOcr.length} document(s)?`)) {
      return;
    }

    setRecognizingAll(true);
    setOcrProgress({ current: 0, total: docsNeedingOcr.length });

    let successCount = 0;
    let failCount = 0;
    const errors = [];

    for (let i = 0; i < docsNeedingOcr.length; i++) {
      const doc = docsNeedingOcr[i];
      setOcrProgress({ current: i + 1, total: docsNeedingOcr.length });

      try {
        console.log(`Running OCR on document: ${doc.document_id} (${doc.file_name})`);

        // Same approach as PageViewer: processOCR then getDocumentText
        await apiClient.processOCR(doc.document_id);
        const result = await apiClient.getDocumentText(doc.document_id);

        console.log(`OCR result for ${doc.file_name}:`, result);

        // Update all pages with their respective text
        if (onUpdateText && result.pages && Array.isArray(result.pages)) {
          result.pages.forEach(pageData => {
            const text = pageData.text || "";
            onUpdateText(doc.document_id, pageData.page_idx, text, true);
          });
        }

        successCount++;
      } catch (error) {
        console.error(`Failed to OCR document ${doc.file_name}:`, error);
        const errorMsg = error.response?.data?.detail || error.message || 'Unknown error';
        errors.push(`${doc.file_name}: ${errorMsg}`);
        failCount++;
      }
    }

    setRecognizingAll(false);
    setOcrProgress({ current: 0, total: 0 });

    if (failCount > 0) {
      alert(`OCR completed: ${successCount} succeeded, ${failCount} failed.\n\nErrors:\n${errors.join('\n')}`);
    } else if (successCount > 0) {
      alert(`OCR completed successfully on ${successCount} document(s).`);
    }
  };

  const docsNeedingOcr = getDocumentsNeedingOcr();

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
        <div style={{
          marginBottom: 12,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: 8
        }}>
          <span style={{ color: "var(--text-secondary)", fontSize: 15, fontWeight: 500 }}>
            📁 Documents ({documents.length})
          </span>

          {/* Recognize All Button */}
          <button
            onClick={handleRecognizeAll}
            disabled={recognizingAll || docsNeedingOcr.length === 0}
            className="small-btn"
            style={{
              opacity: (recognizingAll || docsNeedingOcr.length === 0) ? 0.5 : 1,
              cursor: (recognizingAll || docsNeedingOcr.length === 0) ? "not-allowed" : "pointer",
              display: "flex",
              alignItems: "center",
              gap: "6px",
              fontSize: "11px",
              padding: "4px 8px"
            }}
            title={
              docsNeedingOcr.length === 0
                ? "All documents already processed"
                : `Run OCR on ${docsNeedingOcr.length} document(s)`
            }
          >
            {recognizingAll ? (
              <>⟳ {ocrProgress.current}/{ocrProgress.total}</>
            ) : (
              <>
                🔍 Recognize All
                {docsNeedingOcr.length > 0 && (
                  <span style={{
                    backgroundColor: "rgba(255,255,255,0.2)",
                    padding: "1px 5px",
                    borderRadius: "10px",
                    fontSize: "10px"
                  }}>
                    {docsNeedingOcr.length}
                  </span>
                )}
              </>
            )}
          </button>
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
                {firstPage?.url && (firstPage.file?.type?.startsWith("image") ? (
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