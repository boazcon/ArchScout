import React, { useEffect, useRef } from 'react';
import ArchitectureCard from './ArchitectureCard';

export default function CatalogList({
  architectures,
  totalCount,
  isLoading,
  isLoadingMore,
  hasMore,
  searchTerm,
  onSearchChange,
  onLoadMore,
  onSelectArchitecture,
  onRefresh,
}) {
  const observerTarget = useRef(null);

  useEffect(() => {
    const target = observerTarget.current;
    if (!target) return;

    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting && hasMore && !isLoading && !isLoadingMore) {
          onLoadMore();
        }
      },
      { threshold: 0.1 }
    );

    observer.observe(target);
    return () => {
      if (target) observer.unobserve(target);
    };
  }, [hasMore, isLoading, isLoadingMore, onLoadMore]);

  return (
    <section className="catalog-section">
      <div className="catalog-bar">
        <div className="catalog-title-group">
          <h2>Architectures Catalog</h2>
          <span className="count-badge">
            {architectures.length} of {totalCount} Items
          </span>
        </div>
        <div className="catalog-controls">
          <input
            type="text"
            className="search-input"
            placeholder="Search by title or use case..."
            value={searchTerm}
            onChange={(e) => onSearchChange(e.target.value)}
          />
          <button className="btn-refresh" onClick={onRefresh} title="Refresh Catalog">
            ↻
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="loading-grid">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div className="skeleton-card" key={i}>
              <div className="skeleton-line short"></div>
              <div className="skeleton-line title"></div>
              <div className="skeleton-line footer"></div>
            </div>
          ))}
        </div>
      ) : architectures.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">📁</div>
          <h3>No Architectures Found</h3>
          <p>
            {searchTerm
              ? 'No architectures match your filter criteria.'
              : 'Click "Scrape New Architecture" above to discover and store cloud topologies.'}
          </p>
        </div>
      ) : (
        <>
          <div className="arch-grid">
            {architectures.map((arch) => (
              <ArchitectureCard
                key={arch.id}
                item={arch}
                onSelect={onSelectArchitecture}
              />
            ))}
          </div>

          {/* Infinite Scroll Trigger Sentinel */}
          {hasMore && (
            <div ref={observerTarget} className="infinite-scroll-sentinel">
              <div className="spinner large"></div>
              <span>Loading more architectures...</span>
            </div>
          )}

          {!hasMore && architectures.length > 0 && (
            <div className="end-of-catalog">
              ✓ All {totalCount} architectures loaded
            </div>
          )}
        </>
      )}
    </section>
  );
}

