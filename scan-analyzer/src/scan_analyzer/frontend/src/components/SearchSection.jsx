import React, { useState } from "react";
import apiClient from "../services/apiClient";

export default function SearchSection({ documents, selectedDocIndex, selectedPageIndex, onSelectDocument, onSelectPage, onSearchResults }) {
  const [searchType, setSearchType] = useState("exact");
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSearch = async () => {
    if (!searchQuery.trim() || !documents || documents.length === 0) return;

    setLoading(true);
    setError(null);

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
            : await apiClient.semanticSearch(searchQuery, page.text, 'pol', 0, 0.7);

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

  return (
    <div className="search-section">
      <div className="card">
        <div className="section-title">
          🔍 Search Text
        </div>

        <div className="search-options">
          <button
            className={`option-btn ${searchType === "exact" ? "active" : ""}`}
            onClick={() => setSearchType("exact")}
          >
            Exact
          </button>
          <button
            className={`option-btn ${searchType === "semantic" ? "active" : ""}`}
            onClick={() => setSearchType("semantic")}
          >
            Semantic
          </button>
        </div>

        <input
          type="text"
          className="search-input"
          placeholder={searchType === "exact" ? "Enter exact phrase..." : "Enter meaning or concept..."}
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
          disabled={loading}
        />

        <button onClick={handleSearch} style={{ width: '100%' }} disabled={loading}>
          {loading ? "Searching..." : "Search"}
        </button>

        {error && (
          <div style={{ marginTop: 10, color: "red", fontSize: 13 }}>
            Error: {error}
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
