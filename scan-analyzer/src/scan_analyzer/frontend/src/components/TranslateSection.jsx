import React, { useState } from "react";

export default function TranslateSection({ selectedText, onClearSelection }){
  const [translator, setTranslator] = useState("google");
  const [targetLanguage, setTargetLanguage] = useState("en");
  const [translatedText, setTranslatedText] = useState("");

  const handleTranslate = () => {
    if (!selectedText) return;

    // Placeholder translation
    const placeholder = translator === "google"
      ? `[Google Translate] Translation to ${targetLanguage}: "${selectedText}"`
      : `[DeepL Translate] Translation to ${targetLanguage}: "${selectedText}"`;

    setTranslatedText(placeholder);
  };

  const languages = [
    { code: "en", name: "English" },
    { code: "es", name: "Spanish" },
    { code: "fr", name: "French" },
    { code: "de", name: "German" },
    { code: "pl", name: "Polish" },
    { code: "ja", name: "Japanese" }
  ];

  return (
    <div className="translate-section">
      <div className="card">
        <div className="section-title">
          🌐 Translate Text
        </div>

        <div className="translate-options">
          <button
            className={`option-btn ${translator === "google" ? "active" : ""}`}
            onClick={() => setTranslator("google")}
          >
            Google Translate
          </button>
          <button
            className={`option-btn ${translator === "deepl" ? "active" : ""}`}
            onClick={() => setTranslator("deepl")}
          >
            DeepL Translate
          </button>
        </div>

        <select
          className="language-select"
          value={targetLanguage}
          onChange={(e) => setTargetLanguage(e.target.value)}
        >
          {languages.map(lang => (
            <option key={lang.code} value={lang.code}>
              {lang.name}
            </option>
          ))}
        </select>

        {selectedText && (
          <div style={{marginBottom: '1rem', padding: '0.5rem', background: 'rgba(0, 243, 255, 0.1)', borderRadius: '6px', fontSize: '0.9rem'}}>
            <div style={{color: 'var(--neon-blue)', fontSize: '0.8rem', marginBottom: '0.25rem'}}>Selected text:</div>
            <div style={{fontStyle: 'italic'}}>"{selectedText}"</div>
            <button
              onClick={onClearSelection}
              className="small-btn"
              style={{marginTop: '0.5rem', background: 'rgba(255,255,255,0.1)', fontSize: '0.7rem'}}
            >
              Clear Selection
            </button>
          </div>
        )}

        <button onClick={handleTranslate} style={{width: '100%'}} disabled={!selectedText}>
          {selectedText ? 'Translate Selected Text' : 'Select Text to Translate'}
        </button>

        {translatedText && (
          <div style={{marginTop: '1rem'}}>
            <div style={{fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem'}}>
              Translation:
            </div>
            <div style={{
              padding: '1rem',
              background: 'var(--bg-secondary)',
              borderRadius: '6px',
              fontSize: '0.9rem',
              border: '1px solid rgba(0, 243, 255, 0.2)'
            }}>
              {translatedText}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}