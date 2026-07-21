import React from 'react';

export default function ArchitectureCard({ item, onSelect }) {
  const formatDate = (rawTimestamp) => {
    if (!rawTimestamp) return 'Recently added';
    try {
      const date = new Date(rawTimestamp);
      if (isNaN(date.getTime())) return String(rawTimestamp);
      return date.toLocaleDateString(undefined, {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return String(rawTimestamp);
    }
  };

  const formatUseCase = (uc) => {
    if (!uc) return 'General Architecture';
    return uc.replace(/_/g, ' ').toUpperCase();
  };

  return (
    <div className="arch-card" onClick={() => onSelect(item.id)}>
      <div className="card-header">
        <span className="badge-use-case">{formatUseCase(item.use_case)}</span>
        <span className="card-timestamp">{formatDate(item.timestamp || item.created_at)}</span>
      </div>
      <h3 className="card-title">{item.title}</h3>
      <div className="card-footer">
        <span className="btn-view-details">
          Inspect Architecture <span>→</span>
        </span>
      </div>
    </div>
  );
}
