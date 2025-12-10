import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function PageViewer({ document, page, onUpdateText, onDownloadText, onTextSelect, matches = [], onPageChange, totalPages, currentIndex }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState("");

  if (!page) return <div className="card">Select a page from the list.</div>;

  const isImage = page.file.type.startsWith("image");
  const isPdf = page.file.type === "application/pdf" || page.file.name.toLowerCase().endsWith(".pdf");

  const handleRecognize = async () => {
    setLoading(true);
    setError(null);

    try {
      console.log("Starting OCR for document_id:", page.document_id, "with language:", document.language);

      // Run OCR on the backend
      const ocrResponse = await apiClient.processOCR(page.document_id, document.language);
      console.log("OCR response:", ocrResponse);

      // Fetch the recognized text for all pages
      console.log("Fetching text for document_id:", page.document_id);
      const result = await apiClient.getDocumentText(page.document_id);
      console.log("Text fetch result:", result);

      // Update all pages with their respective text
      if (result.pages && Array.isArray(result.pages)) {
        result.pages.forEach(pageData => {
          const text = pageData.text || "";
          onUpdateText(page.document_id, pageData.page_idx, text);
        });
      }
    } catch (err) {
      setError(err.message);
      console.error("OCR error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = () => {
    setEditedText(page.text || "");
    setIsEditing(true);
  };

  const handleSave = async () => {
    setLoading(true);
    setError(null);

    try {
      // Save to backend
      await apiClient.updatePageText(page.document_id, page.page_idx, editedText);

      // Update frontend
      onUpdateText(page.document_id, page.page_idx, editedText);

      setIsEditing(false);
    } catch (err) {
      setError(err.message);
      console.error("Save error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = () => {
    setIsEditing(false);
    setEditedText("");
  };

  const renderTextWithHighlights = () => {
    const text = page.text || "";

    if (!text) {
      return <div style={{ color: 'var(--text-secondary)', fontStyle: 'italic' }}>No text available</div>;
    }

    if (matches.length === 0) {
      return <div style={{ whiteSpace: 'pre-wrap', wordWrap: 'break-word' }}>{text}</div>;
    }

    // Sort matches by start position
    const sortedMatches = [...matches].sort((a, b) => a.start - b.start);

    const elements = [];
    let lastIndex = 0;

    sortedMatches.forEach((match, idx) => {
      // Add text before the match
      if (match.start > lastIndex) {
        elements.push(
          <span key={`text-${idx}`}>{text.substring(lastIndex, match.start)}</span>
        );
      }

      // Add highlighted match
      elements.push(
        <mark key={`mark-${idx}`} style={{ backgroundColor: 'rgba(255, 255, 0, 0.4)', borderRadius: '3px' }}>
          {text.substring(match.start, match.end)}
        </mark>
      );

      lastIndex = match.end;
    });

    // Add remaining text
    if (lastIndex < text.length) {
      elements.push(
        <span key="text-end">{text.substring(lastIndex)}</span>
      );
    }

    return <div style={{ whiteSpace: 'pre-wrap', wordWrap: 'break-word' }}>{elements}</div>;
  };

  const handlePreviousPage = () => {
    if (currentIndex > 0 && onPageChange) {
      onPageChange(currentIndex - 1);
    }
  };

  const handleNextPage = () => {
    if (currentIndex < totalPages - 1 && onPageChange) {
      onPageChange(currentIndex + 1);
    }
  };

  return (
    <div className="viewer">
      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <div style={{ fontSize: 16, color: "var(--text-secondary)" }}>{page.file.name}</div>
            <div style={{ fontSize: 12, color: "var(--text-secondary)" }}>Type: {page.file.type || "unknown"}</div>
          </div>
          <div className="controls">
            <button className="small-btn" onClick={handleRecognize} disabled={loading || isEditing}>
              {loading ? "Recognizing..." : "Recognize"}
            </button>
            {!isEditing ? (
              <>
                <button className="small-btn" onClick={handleEdit} disabled={loading}>
                  Edit
                </button>
                <button className="small-btn" onClick={() => onDownloadText(page.page_idx)}>
                  Download TXT
                </button>
              </>
            ) : (
              <>
                <button className="small-btn" onClick={handleSave} disabled={loading}>
                  {loading ? "Saving..." : "Save"}
                </button>
                <button className="small-btn" onClick={handleCancel}>
                  Cancel
                </button>
              </>
            )}
          </div>
        </div>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
          </div>
        )}

        <div style={{ marginTop: 12 }}>
          {isImage ? (
            <img src={page.url} alt="preview" className="img-preview" />
          ) : isPdf ? (
            <object data={page.url} type="application/pdf" width="100%" height="400">
              PDF preview not supported
            </object>
          ) : (
            <div style={{ padding: 20, color: "var(--text-secondary)" }}>
              Preview not supported for this file type
            </div>
          )}
        </div>

        {/* Page Navigation */}
        <div style={{ marginTop: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <button
            className="small-btn"
            onClick={handlePreviousPage}
            disabled={currentIndex === 0 || isEditing}
          >
            ← Previous
          </button>
          <div style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
            Page {currentIndex + 1} of {totalPages}
          </div>
          <button
            className="small-btn"
            onClick={handleNextPage}
            disabled={currentIndex === totalPages - 1 || isEditing}
          >
            Next →
          </button>
        </div>

        {/* Document Text Card */}
        <div className="card" style={{ marginTop: 12 }}>
          <div style={{ fontSize: 14, fontWeight: 'bold', marginBottom: 8, color: 'var(--neon-blue)' }}>
            Document Text
          </div>
          {isEditing ? (
            <textarea
              className="text-area"
              value={editedText}
              onChange={(e) => setEditedText(e.target.value)}
              onSelect={onTextSelect}
              placeholder="Edit the text here..."
              style={{ minHeight: '300px' }}
            />
          ) : (
            <div
              style={{
                padding: '10px',
                minHeight: '300px',
                maxHeight: '500px',
                overflow: 'auto',
                border: '1px solid var(--border)',
                borderRadius: '6px',
                backgroundColor: 'rgba(0, 0, 0, 0.2)',
                color: 'var(--text-primary)',
                fontFamily: 'monospace',
                fontSize: '14px',
                lineHeight: '1.5'
              }}
            >
              {renderTextWithHighlights()}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
