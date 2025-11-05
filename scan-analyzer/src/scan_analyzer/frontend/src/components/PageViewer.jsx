import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function PageViewer({ page, onUpdateText, onDownloadText, onTextSelect }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  if (!page) return <div className="card">Select a page from the list.</div>;

  const isImage = page.file.type.startsWith("image");
  const isPdf = page.file.type === "application/pdf" || page.file.name.toLowerCase().endsWith(".pdf");

  const handleRecognize = async () => {
    setLoading(true);
    setError(null);

    try {
      // Run OCR on the backend
      await apiClient.processOCR(page.document_id, 'eng');

      // Fetch the recognized text
      const result = await apiClient.getOCRText(page.document_id, page.page_idx);

      const recognizedText = result.text || "No text recognized";
      onUpdateText(page.page_idx, recognizedText);
    } catch (err) {
      setError(err.message);
      console.error("OCR error:", err);
    } finally {
      setLoading(false);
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
            <button className="small-btn" onClick={handleRecognize} disabled={loading}>
              {loading ? "Recognizing..." : "Recognize"}
            </button>
            <button className="small-btn" onClick={() => onDownloadText(page.page_idx)}>
              Download TXT
            </button>
          </div>
        </div>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            OCR Error: {error}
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

        <div style={{ marginTop: 12 }}>
          <textarea
            className="text-area"
            value={page.text || ""}
            onChange={(e) => onUpdateText(page.page_idx, e.target.value)}
            onSelect={onTextSelect}
            placeholder="Recognized text will appear here... Select text to use translation feature."
          />
        </div>
      </div>
    </div>
  );
}