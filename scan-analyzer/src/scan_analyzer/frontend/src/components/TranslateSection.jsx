import React, { useState } from "react";
import apiClient from "../services/apiClient"; // Importujemy klienta API

export default function TranslateSection({ selectedText, onClearSelection }) {
  const [translator, setTranslator] = useState("google");
  const [targetLanguage, setTargetLanguage] = useState("en");
  const [translatedText, setTranslatedText] = useState("");
  const [isLoading, setIsLoading] = useState(false); // Stan ładowania
  const [error, setError] = useState(null); // Stan błędu

  const handleTranslate = async () => {
    if (!selectedText) return;

    setIsLoading(true);
    setError(null);
    setTranslatedText("");

    try {
      const result = await apiClient.translateText(
        selectedText,
        targetLanguage,
        translator
      );
      setTranslatedText(result.translated_text);
    } catch (err) {
      console.error(err);
      setError(err.message || "Translation failed");
    } finally {
      setIsLoading(false);
    }
  };

  // Upewnij się, że te języki pokrywają się z tym, co masz w backendzie (languages.py)
  const languages = [
    { code: "pl", name: "Polish" },
    { code: "en", name: "English" },
    { code: "de", name: "German" },
    { code: "es", name: "Spanish" },
    { code: "fr", name: "French" },
    // { code: "ja", name: "Japanese" } // Odkomentuj tylko jeśli dodałeś to w backendzie!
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
          <div style={{ marginBottom: '1rem', padding: '0.5rem', background: 'rgba(0, 243, 255, 0.1)', borderRadius: '6px', fontSize: '0.9rem' }}>
            <div style={{ color: 'var(--neon-blue)', fontSize: '0.8rem', marginBottom: '0.25rem' }}>Selected text:</div>
            <div style={{ fontStyle: 'italic', wordBreak: 'break-word' }}>"{selectedText}"</div>
            <button
              onClick={() => {
                onClearSelection();
                setTranslatedText(""); // Czyścimy tłumaczenie po odznaczeniu
                setError(null);
              }}
              className="small-btn"
              style={{ marginTop: '0.5rem', background: 'rgba(255,255,255,0.1)', fontSize: '0.7rem' }}
            >
              Clear Selection
            </button>
          </div>
        )}

        {error && (
          <div style={{ marginBottom: '1rem', padding: '0.5rem', background: 'rgba(255, 0, 0, 0.1)', border: '1px solid rgba(255,0,0,0.3)', borderRadius: '6px', fontSize: '0.8rem', color: '#ff6b6b' }}>
            Error: {error}
          </div>
        )}

        <button
          onClick={handleTranslate}
          style={{ width: '100%' }}
          disabled={!selectedText || isLoading}
        >
          {isLoading ? 'Translating...' : (selectedText ? 'Translate Selected Text' : 'Select Text to Translate')}
        </button>

        {translatedText && (
          <div style={{ marginTop: '1rem' }}>
            <div style={{ fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem' }}>
              Translation ({targetLanguage}):
            </div>
            <div style={{
              padding: '1rem',
              background: 'var(--bg-secondary)',
              borderRadius: '6px',
              fontSize: '0.9rem',
              border: '1px solid rgba(0, 243, 255, 0.2)',
              whiteSpace: 'pre-wrap' // Zachowuje formatowanie tekstu
            }}>
              {translatedText}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}