import React from "react";

export default function FileUpload({ onDocumentReady }){
  const handleFiles = (e) => {
    const files = Array.from(e.target.files || []);
    if(files.length === 0) return;

    const pages = files.map((file, idx) => {
      const url = URL.createObjectURL(file);
      return {
        page_idx: idx,
        file,
        url,
        text: ""
      };
    });

    const doc = {
      file_path: files[0].name,
      page_num: pages.length,
      pages
    };

    onDocumentReady(doc);
  };

  return (
    <div>
      <input className="file-input" type="file" multiple accept=".png,.jpg,.jpeg,.pdf" onChange={handleFiles} />
      <div style={{marginTop:10, color:"var(--text-secondary)", fontSize:13}}>
        Select images (.png/.jpg) or PDF files. Use "Recognize" button for OCR processing.
      </div>
    </div>
  );
}