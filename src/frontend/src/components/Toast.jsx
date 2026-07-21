import React from 'react';

export default function Toast({ toast, onClose }) {
  if (!toast) return null;

  const bgColors = {
    success: 'rgba(16, 185, 129, 0.9)',
    error: 'rgba(239, 68, 68, 0.9)',
    info: 'rgba(59, 130, 246, 0.9)',
  };

  return (
    <div className="toast-notification" style={{ backgroundColor: bgColors[toast.type] || bgColors.info }}>
      <div className="toast-content">
        <span className="toast-icon">
          {toast.type === 'success' && '✓'}
          {toast.type === 'error' && '✕'}
          {toast.type === 'info' && 'ℹ'}
        </span>
        <span className="toast-message">{toast.message}</span>
      </div>
      <button className="toast-close" onClick={onClose}>&times;</button>
    </div>
  );
}
