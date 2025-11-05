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
      // Upload each file to the backend
      const uploadedDocs = [];

      for (const file of files) {
        const response = await apiClient.uploadDocument(file);
        uploadedDocs.push({
          ...response,
          file,
          url: URL.createObjectURL(file)
        });
      }

      // Create document structure for the UI
      const doc = {
        file_path: uploadedDocs[0].file_name,
        page_num: uploadedDocs.length,
        pages: uploadedDocs.map((uploaded, idx) => ({
          page_idx: idx,
          file: uploaded.file,
          url: uploaded.url,
          text: "",
          document_id: uploaded.document_id
        })),
        document_ids: uploadedDocs.map(d => d.document_id)
      };

      onDocumentReady(doc);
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