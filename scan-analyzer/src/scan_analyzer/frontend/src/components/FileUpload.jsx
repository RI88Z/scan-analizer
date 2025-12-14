import React, { useState, useRef } from "react";
import apiClient from "../services/apiClient";

export default function FileUpload({ onDocumentReady, isCompact = false }) {
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [currentFile, setCurrentFile] = useState("");
  const [error, setError] = useState(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const processFiles = async (files) => {
    if (files.length === 0) return;

    setUploading(true);
    setError(null);
    setUploadProgress(0);

    try {
      const documents = [];
      const totalFiles = files.length;

      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        setCurrentFile(file.name);
        setUploadProgress(Math.round((i / totalFiles) * 100));

        const uploadResponse = await apiClient.uploadDocument(file);
        const docInfo = await apiClient.getDocumentInfo(uploadResponse.document_id);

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

        setUploadProgress(Math.round(((i + 1) / totalFiles) * 100));
      }

      onDocumentReady(documents);
    } catch (err) {
      setError(err.message);
      console.error("Upload error:", err);
    } finally {
      setUploading(false);
      setCurrentFile("");
      setUploadProgress(0);
    }
  };

  const handleFiles = async (e) => {
    const files = Array.from(e.target.files || []);
    await processFiles(files);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
  };

  const handleDrop = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);

    const files = Array.from(e.dataTransfer.files).filter(file =>
      file.type.startsWith('image/') ||
      file.type === 'application/pdf' ||
      file.name.match(/\.(png|jpg|jpeg|pdf)$/i)
    );

    await processFiles(files);
  };

  const handleClick = () => {
    fileInputRef.current?.click();
  };

  // Compact version for sidebar
  if (isCompact) {
    return (
      <div className="card" style={{ position: 'relative' }}>
        {uploading && (
          <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.8)',
            borderRadius: 'var(--border-radius)',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 10,
            padding: '1rem'
          }}>
            <div className="spinner" />
            <div style={{ color: 'var(--neon-blue)', fontSize: '0.9rem', marginTop: '0.5rem' }}>
              Uploading... {uploadProgress}%
            </div>
            <div style={{ color: 'var(--text-secondary)', fontSize: '0.75rem', marginTop: '0.25rem' }}>
              {currentFile}
            </div>
          </div>
        )}

        <div
          onClick={handleClick}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          style={{
            border: `2px dashed ${isDragOver ? 'var(--neon-blue)' : 'rgba(0, 243, 255, 0.3)'}`,
            borderRadius: 'var(--border-radius)',
            padding: '1rem',
            textAlign: 'center',
            cursor: 'pointer',
            backgroundColor: isDragOver ? 'rgba(0, 243, 255, 0.1)' : 'rgba(0, 243, 255, 0.05)',
            transition: 'all 0.3s ease'
          }}
        >
          <div style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>📁</div>
          <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            Click or drop files
          </div>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".png,.jpg,.jpeg,.pdf"
          onChange={handleFiles}
          disabled={uploading}
          style={{ display: 'none' }}
        />

        {error && (
          <div style={{ marginTop: 10, color: 'red', fontSize: 13 }}>
            Error: {error}
          </div>
        )}
      </div>
    );
  }

  // Full-size drag & drop box
  return (
    <div
      onClick={handleClick}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      style={{
        position: 'relative',
        border: `3px dashed ${isDragOver ? 'var(--neon-blue)' : 'rgba(0, 243, 255, 0.4)'}`,
        borderRadius: '16px',
        padding: '4rem 2rem',
        textAlign: 'center',
        cursor: 'pointer',
        backgroundColor: isDragOver ? 'rgba(0, 243, 255, 0.15)' : 'rgba(0, 243, 255, 0.05)',
        transition: 'all 0.3s ease',
        boxShadow: isDragOver
          ? '0 0 30px rgba(0, 243, 255, 0.3), inset 0 0 30px rgba(0, 243, 255, 0.1)'
          : '0 0 20px rgba(0, 243, 255, 0.1)',
        minHeight: '300px',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center'
      }}
    >
      {uploading ? (
        <>
          <div className="spinner" style={{ width: '60px', height: '60px', marginBottom: '1.5rem' }} />
          <div style={{
            color: 'var(--neon-blue)',
            fontSize: '1.25rem',
            fontWeight: 'bold',
            marginBottom: '0.5rem'
          }}>
            Uploading... {uploadProgress}%
          </div>
          <div style={{ color: 'var(--text-secondary)', fontSize: '1rem' }}>
            {currentFile}
          </div>
          <div style={{
            width: '60%',
            height: '6px',
            backgroundColor: 'rgba(0, 243, 255, 0.2)',
            borderRadius: '3px',
            marginTop: '1rem',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${uploadProgress}%`,
              height: '100%',
              backgroundColor: 'var(--neon-blue)',
              borderRadius: '3px',
              transition: 'width 0.3s ease',
              boxShadow: '0 0 10px var(--neon-blue)'
            }} />
          </div>
        </>
      ) : (
        <>
          <div style={{
            fontSize: '4rem',
            marginBottom: '1.5rem',
            filter: isDragOver ? 'drop-shadow(0 0 10px var(--neon-blue))' : 'none',
            transition: 'filter 0.3s ease'
          }}>
            {isDragOver ? '📥' : '📄'}
          </div>
          <div style={{
            color: 'var(--neon-blue)',
            fontSize: '1.5rem',
            fontWeight: 'bold',
            marginBottom: '0.75rem'
          }}>
            {isDragOver ? 'Drop files here!' : 'Drag & Drop Files'}
          </div>
          <div style={{ color: 'var(--text-secondary)', fontSize: '1rem', marginBottom: '1rem' }}>
            or click to browse
          </div>
          <div style={{
            color: 'var(--text-secondary)',
            fontSize: '0.85rem',
            padding: '0.5rem 1rem',
            backgroundColor: 'rgba(0, 0, 0, 0.3)',
            borderRadius: '20px'
          }}>
            Supports: PNG, JPG, JPEG, PDF
          </div>
        </>
      )}

      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept=".png,.jpg,.jpeg,.pdf"
        onChange={handleFiles}
        disabled={uploading}
        style={{ display: 'none' }}
      />

      {error && (
        <div style={{
          marginTop: '1.5rem',
          color: '#ff4444',
          fontSize: '0.9rem',
          padding: '0.5rem 1rem',
          backgroundColor: 'rgba(255, 0, 0, 0.1)',
          borderRadius: '8px'
        }}>
          Error: {error}
        </div>
      )}
    </div>
  );
}