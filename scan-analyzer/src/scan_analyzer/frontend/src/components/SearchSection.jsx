import React, { useState, useEffect, useRef } from "react";
import apiClient from "../services/apiClient";

export default function SearchSection({ documents, selectedDocIndex, selectedPageIndex, onSelectDocument, onSelectPage, onSearchResults }) {
  const [searchType, setSearchType] = useState("exact");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [similarityThreshold, setSimilarityThreshold] = useState(0.7);

  const prevDocCountRef = useRef(documents?.length || 0);

  // Clear search results when a document is deleted
  useEffect(() => {
    const currentCount = documents?.length || 0;
    const prevCount = prevDocCountRef.current;

    // If document count decreased (document deleted), clear everything
    if (currentCount < prevCount) {
      setSearchResults([]);
      setHasSearched(false);
      setError(null);
      setSearchQuery("");
      onSearchResults({});
    }

    prevDocCountRef.current = currentCount;
  }, [documents?.length, onSearchResults]);

  // Check if any documents have recognized text
  const hasAnyRecognizedText = documents?.some(doc =>
    doc.pages?.some(page => page.text && page.text.trim().length > 0)
  );

  const hasDocuments = documents && documents.length > 0;
  const isDisabled = !hasDocuments || !hasAnyRecognizedText;

  const handleSearch = async () => {
    if (!searchQuery.trim() || isDisabled) return;

    setLoading(true);
    setError(null);
    setHasSearched(true);

    try {
      const documentResults = [];
      const allMatches = {};

      // Search through all documents
      for (let docIndex = 0; docIndex < documents.length; docIndex++) {
        const document = documents[docIndex];
        const pagesWithMatches = [];
        let totalMatchCount = 0;

        // Search through all pages in this document
        for (let pageIndex = 0; pageIndex < document.pages.length; pageIndex++) {
          const page = document.pages[pageIndex];
          if (!page.text) continue;

          // Use exact or semantic search based on type
          const matches = searchType === "exact"
            ? await apiClient.exactSearch(searchQuery, page.text, true)
            : await apiClient.semanticSearch(searchQuery, page.text, 'pol', 0, similarityThreshold);

          if (matches.length > 0) {
            // Store matches for highlighting
            const matchKey = `${docIndex}-${pageIndex}`;
            allMatches[matchKey] = matches;

            pagesWithMatches.push({
              pageIndex,
              page_idx: page.page_idx,
              matchCount: matches.length
            });

            totalMatchCount += matches.length;
          }
        }

        // Add document to results if it has matches
        if (pagesWithMatches.length > 0) {
          documentResults.push({
            docIndex,
            fileName: document.file_name,
            totalMatches: totalMatchCount,
            pagesCount: pagesWithMatches.length,
            pages: pagesWithMatches
          });
        }
      }

      // Update parent component with all matches
      onSearchResults(allMatches);
      setSearchResults(documentResults);
    } catch (err) {
      setError(err.message);
      console.error("Search error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handlePageClick = (docIndex, pageIndex) => {
    onSelectDocument(docIndex);
    onSelectPage(pageIndex);
  };

  const getThresholdLabel = (value) => {
    if (value >= 0.9) return "Very Strict";
    if (value >= 0.8) return "Strict";
    if (value >= 0.7) return "Balanced";
    if (value >= 0.6) return "Loose";
    return "Very Loose";
  };

  return (
    <div className="search-section">
      <div className="card">
        <div className="section-title">
          🔍 Search Text
        </div>

        {/* Disabled message */}
        {isDisabled && (
          <div style={{
            marginBottom: '1rem',
            padding: '0.75rem',
            backgroundColor: 'rgba(255, 193, 7, 0.1)',
            border: '1px solid rgba(255, 193, 7, 0.3)',
            borderRadius: '6px'
          }}>
            <div style={{ fontSize: '0.85rem', color: '#ffc107' }}>
              {!hasDocuments
                ? "📄 Upload a document first to enable search."
                : "⚠️ No recognized text available. Please run OCR on your documents first."}
            </div>
          </div>
        )}

        <div className="search-options">
          <button
            className={`option-btn ${searchType === "exact" ? "active" : ""}`}
            onClick={() => setSearchType("exact")}
            disabled={isDisabled}
          >
            Exact
          </button>
          <button
            className={`option-btn ${searchType === "semantic" ? "active" : ""}`}
            onClick={() => setSearchType("semantic")}
            disabled={isDisabled}
          >
            Semantic
          </button>
        </div>

        {/* Similarity threshold slider - only shown for semantic search */}
        {searchType === "semantic" && (
          <div style={{
            marginTop: '0.75rem',
            padding: '0.75rem',
            backgroundColor: 'rgba(0, 243, 255, 0.05)',
            border: '1px solid rgba(0, 243, 255, 0.2)',
            borderRadius: '6px'
          }}>
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '0.5rem'
            }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
                Similarity Threshold
              </span>
              <span style={{
                fontSize: '0.75rem',
                color: 'var(--neon-blue)',
                backgroundColor: 'rgba(0, 243, 255, 0.1)',
                padding: '2px 8px',
                borderRadius: '4px'
              }}>
                {(similarityThreshold * 100).toFixed(0)}% - {getThresholdLabel(similarityThreshold)}
              </span>
            </div>
            <input
              type="range"
              min="0.5"
              max="0.95"
              step="0.05"
              value={similarityThreshold}
              onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
              disabled={isDisabled}
              style={{
                width: '100%',
                height: '6px',
                borderRadius: '3px',
                cursor: isDisabled ? 'not-allowed' : 'pointer',
                accentColor: 'var(--neon-blue)'
              }}
            />
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              fontSize: '0.7rem',
              color: 'var(--text-secondary)',
              marginTop: '4px'
            }}>
              <span>More results</span>
              <span>More precise</span>
            </div>
          </div>
        )}

        <input
          type="text"
          className="search-input"
          placeholder={isDisabled
            ? "Run OCR recognition first..."
            : (searchType === "exact" ? "Enter exact phrase..." : "Enter meaning or concept...")}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          disabled={loading || isDisabled}
          style={{
            marginTop: '0.75rem',
            ...(isDisabled ? { opacity: 0.5, cursor: 'not-allowed' } : {})
          }}
        />

        <button
          onClick={handleSearch}
          style={{
            width: '100%',
            marginTop: '0.5rem',
            opacity: isDisabled ? 0.5 : 1,
            cursor: isDisabled ? 'not-allowed' : 'pointer'
          }}
          disabled={loading || isDisabled}
        >
          {loading ? "Searching..." : "Search"}
        </button>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
          </div>
        )}

        {/* No matches found message */}
        {hasSearched && !loading && searchResults.length === 0 && !error && !isDisabled && (
          <div style={{
            marginTop: '1rem',
            padding: '1rem',
            backgroundColor: 'rgba(255, 193, 7, 0.1)',
            border: '1px solid rgba(255, 193, 7, 0.3)',
            borderRadius: '6px'
          }}>
            <div style={{ fontSize: '0.9rem', color: '#ffc107', marginBottom: '0.5rem' }}>
              ⚠️ No matches found for "{searchQuery}"
            </div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
              {searchType === "semantic"
                ? "💡 Tip: Try lowering the similarity threshold or use different keywords."
                : "💡 Tip: Try different keywords or use semantic search for broader results."}
            </div>
          </div>
        )}

        {searchResults.length > 0 && (
          <div style={{ marginTop: '1rem' }}>
            <div style={{ fontSize: '0.9rem', color: 'var(--neon-blue)', marginBottom: '0.5rem' }}>
              Results found in {searchResults.length} file{searchResults.length !== 1 ? 's' : ''}
            </div>

            {searchResults.map((docResult, index) => (
              <div key={index} className="card" style={{ marginBottom: '0.5rem', padding: '0.75rem' }}>
                {/* File name */}
                <div style={{ fontWeight: 'bold', fontSize: '0.85rem', marginBottom: '0.5rem' }}>
                  {docResult.fileName}
                </div>

                {/* Match summary */}
                <div style={{ fontSize: '0.75rem', color: 'var(--neon-blue)', marginBottom: '0.5rem' }}>
                  Found {docResult.totalMatches} match{docResult.totalMatches !== 1 ? 'es' : ''} in {docResult.pagesCount} page{docResult.pagesCount !== 1 ? 's' : ''}
                </div>

                {/* Page links */}
                {docResult.pages && (
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                    {docResult.pages.map((pageInfo, pageIdx) => {
                      const isActive = selectedDocIndex === docResult.docIndex && selectedPageIndex === pageInfo.pageIndex;
                      return (
                        <button
                          key={pageIdx}
                          onClick={() => handlePageClick(docResult.docIndex, pageInfo.pageIndex)}
                          className="small-btn"
                          style={{
                            background: isActive ? 'var(--neon-blue)' : 'rgba(0, 243, 255, 0.1)',
                            color: isActive ? 'black' : 'var(--neon-blue)',
                            border: `1px solid ${isActive ? 'var(--neon-blue)' : 'rgba(0, 243, 255, 0.3)'}`,
                            padding: '0.25rem 0.5rem',
                            fontSize: '0.7rem',
                            cursor: 'pointer'
                          }}
                        >
                          Page {pageInfo.page_idx} ({pageInfo.matchCount})
                        </button>
                      );
                    })}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}