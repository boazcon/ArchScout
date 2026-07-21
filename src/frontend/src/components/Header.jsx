import React from 'react';

export default function Header({ isScraping, onScrapeTrigger, onOpenRecommendation }) {
  return (
    <header className="app-header">
      <div className="header-container">
        <div className="brand">
          <div className="brand-logo">⚡</div>
          <div>
            <h1 className="brand-title">ArchScout</h1>
            <p className="brand-subtitle">Cloud Architecture Intelligence Catalog</p>
          </div>
        </div>

        <div className="header-actions">
          <button className="btn-recommend" onClick={onOpenRecommendation}>
            <span className="btn-icon">🎯</span>
            <span>Get Recommendation</span>
          </button>

          <button
            className={`btn-scrape ${isScraping ? 'scraping' : ''}`}
            onClick={onScrapeTrigger}
            disabled={isScraping}
          >
            {isScraping ? (
              <>
                <span className="spinner"></span>
                <span>Scraping...</span>
              </>
            ) : (
              <>
                <span className="btn-icon">🔍</span>
                <span>Scrape Architecture</span>
              </>
            )}
          </button>
        </div>
      </div>
    </header>
  );
}

