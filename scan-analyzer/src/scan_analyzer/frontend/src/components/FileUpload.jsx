import React from "react";

/**
 * props:
 *  onDocumentReady(document) -> document = { file_path, page_num, pages: [ { page_idx, file, url, text } ] }
 */
export default function FileUpload({ onDocumentReady }){
  const handleFiles = (e) => {
    const files = Array.from(e.target.files || []);
    if(files.length === 0) return;

    // Create Document-like structure (all files treated as one document with pages)
    const pages = files.map((file, idx) => {
      const url = URL.createObjectURL(file);
      return {
        page_idx: idx,
        file,
        url,
        text: "" // not yet recognized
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
      <div style={{marginTop:10, color:"var(--muted)", fontSize:13}}>
        Wybierz obrazy (.png/.jpg) lub PDF. (OCR wykonujesz przyciskiem "Recognize")
      </div>
    </div>
  );
}
