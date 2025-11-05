import React from "react";
import Card from "../components/Card";
import Header from "../components/Header";

export default function About(){
  return (
    <div style={{padding:28, minHeight:"70vh"}}>
      <div style={{maxWidth:900, margin:"0 auto"}}>
        <Card>
          <Header title="About the Application" subtitle="Advanced OCR and document processing tool."/>
          <p style={{color:"var(--text-secondary)", marginTop:8}}>
            This interface is a prototype: it allows loading files, previewing pages, and simulated OCR recognition.
            You can connect Tesseract / Google OCR / other services on the backend - the frontend is ready for integration.
          </p>

          <div style={{marginTop:12, display:"flex", gap:12, flexWrap: 'wrap'}}>
            <div style={{flex:1, minWidth: 250}}>
              <div style={{fontWeight:700, color:"var(--neon-blue)"}}>Features</div>
              <ul style={{color:"var(--text-secondary)", marginTop:8}}>
                <li>Upload images / PDF</li>
                <li>Page listing and management</li>
                <li>Image preview + recognized text editing</li>
                <li>Download recognized text</li>
                <li>Advanced search (Keyword & AI Assistant)</li>
                <li>Translation (Google & DeepL)</li>
              </ul>
            </div>
            <div style={{flex:1, minWidth: 250}}>
              <div style={{fontWeight:700, color:"var(--neon-blue)"}}>How it works</div>
              <p style={{color:"var(--text-secondary)", marginTop:8}}>
                The frontend creates a document object in memory (page list). In a real application, each file page is sent
                to the backend (FastAPI) which runs OCR and returns the text.
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}