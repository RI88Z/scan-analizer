import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function FileUpload({ onDocumentReady }) {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);

  const handleFiles = async (e) => {
    const files = Array.from(e.target.files || []);
    if (files.length === 0) return;

    setUploading(true);
    setError(null);

    try {
      const documents = [];

      for (const file of files) {
        const uploadResponse = await apiClient.uploadDocument(file);

        // Get detailed document info from backend
        const docInfo = await apiClient.getDocumentInfo(uploadResponse.document_id);

        // Check if document has any text (e.g., from PDF)
        const hasAnyText = docInfo.pages.some(p => p.has_text);
        let textsData = null;

        if (hasAnyText) {
          textsData = await apiClient.getDocumentText(uploadResponse.document_id);
        }

        const pages = docInfo.pages.map(pageInfo => {
          let pageText = "";
          if (textsData && textsData.pages) {
            const textPage = textsData.pages.find(p => p.page_idx === pageInfo.page_idx);
            pageText = textPage?.text || "";
          }

          return {
            page_idx: pageInfo.page_idx,
            file: file,
            url: URL.createObjectURL(file),
            text: pageText,
            document_id: uploadResponse.document_id,
            has_text: pageInfo.has_text
          };
        });

        documents.push({
          document_id: uploadResponse.document_id,
          file_name: uploadResponse.file_name,
          file: file,
          pages: pages
        });
      }

      onDocumentReady(documents);
    } catch (err) {
      setError(err.message);
      console.error("Upload error:", err);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <input
        className="file-input"
        type="file"
        multiple
        accept=".png,.jpg,.jpeg,.pdf"
        onChange={handleFiles}
        disabled={uploading}
      />
      <div style={{ marginTop: 10, color: "var(--text-secondary)", fontSize: 13 }}>
        {uploading ? "Uploading files..." : "Select images (.png/.jpg) or PDF files. Use 'Recognize' button for OCR processing."}
      </div>
      {error && (
        <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
          Error: {error}
        </div>
      )}
    </div>
  );
}