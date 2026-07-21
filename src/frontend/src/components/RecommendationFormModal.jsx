import React, { useState } from 'react';

const USE_CASES = [
  { value: 'web_application', label: 'Web Application' },
  { value: 'public_api', label: 'Public API Service' },
  { value: 'ecommerce', label: 'E-Commerce Platform' },
  { value: 'real_time_analytics', label: 'Real-Time Analytics' },
  { value: 'batch_processing', label: 'Batch Processing' },
  { value: 'event_processing', label: 'Event-Driven Processing' },
  { value: 'media_delivery', label: 'Media & Streaming Delivery' },
  { value: 'internal_tool', label: 'Internal Tool / Dashboard' },
  { value: 'iot_ingestion', label: 'IoT Ingestion' },
  { value: 'ml_inference', label: 'Machine Learning Inference' },
];

export default function RecommendationFormModal({ onSubmit, onClose, isSubmitting }) {
  const [form, setForm] = useState({
    use_case: 'web_application',
    scale: 'medium',
    traffic_pattern: 'steady',
    latency_sensitivity: 'medium',
    processing_style: 'request_response',
    data_intensity: 'medium',
    availability_requirement: 'high',
    ops_preference: 'managed_services',
    budget_sensitivity: 'medium',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(form);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container form-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-area">
            <span className="modal-tag">Architecture Advisor</span>
            <h2>Get Custom Recommendation</h2>
          </div>
          <button className="btn-close" onClick={onClose}>
            &times;
          </button>
        </div>

        <form className="modal-form-content" onSubmit={handleSubmit}>
          <div className="modal-body form-grid">
            {/* Primary Use Case */}
            <div className="form-group full-width">
              <label htmlFor="use_case">Primary Application Use Case</label>
              <select
                id="use_case"
                name="use_case"
                value={form.use_case}
                onChange={handleChange}
              >
                {USE_CASES.map((uc) => (
                  <option key={uc.value} value={uc.value}>
                    {uc.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Scale */}
            <div className="form-group">
              <label htmlFor="scale">Infrastructure Scale</label>
              <select id="scale" name="scale" value={form.scale} onChange={handleChange}>
                <option value="small">Small (Startup / MVP)</option>
                <option value="medium">Medium (Growing Business)</option>
                <option value="large">Large (High Volume / Enterprise)</option>
              </select>
            </div>

            {/* Traffic Pattern */}
            <div className="form-group">
              <label htmlFor="traffic_pattern">Traffic Pattern</label>
              <select
                id="traffic_pattern"
                name="traffic_pattern"
                value={form.traffic_pattern}
                onChange={handleChange}
              >
                <option value="steady">Steady / Predictable</option>
                <option value="bursty">Bursty / Variable</option>
                <option value="spiky">Spiky (Sudden Peaks)</option>
                <option value="scheduled">Scheduled Batches</option>
                <option value="unpredictable">Unpredictable</option>
              </select>
            </div>

            {/* Processing Style */}
            <div className="form-group">
              <label htmlFor="processing_style">Processing Style</label>
              <select
                id="processing_style"
                name="processing_style"
                value={form.processing_style}
                onChange={handleChange}
              >
                <option value="request_response">Request / Response (REST, GraphQL)</option>
                <option value="event_driven">Event Driven (Pub/Sub, Queues)</option>
                <option value="batch">Batch Jobs</option>
                <option value="streaming">Real-time Streaming</option>
              </select>
            </div>

            {/* Latency Sensitivity */}
            <div className="form-group">
              <label htmlFor="latency_sensitivity">Latency Requirement</label>
              <select
                id="latency_sensitivity"
                name="latency_sensitivity"
                value={form.latency_sensitivity}
                onChange={handleChange}
              >
                <option value="low">Low Latency (&lt; 100ms)</option>
                <option value="medium">Medium Latency (&lt; 500ms)</option>
                <option value="high">High Latency Tolerant</option>
              </select>
            </div>

            {/* Data Intensity */}
            <div className="form-group">
              <label htmlFor="data_intensity">Data Volume & Intensity</label>
              <select
                id="data_intensity"
                name="data_intensity"
                value={form.data_intensity}
                onChange={handleChange}
              >
                <option value="low">Low (Light DB Reads/Writes)</option>
                <option value="medium">Medium (Moderate Data)</option>
                <option value="high">High (Big Data / Heavy I/O)</option>
              </select>
            </div>

            {/* Availability Requirement */}
            <div className="form-group">
              <label htmlFor="availability_requirement">Availability SLA</label>
              <select
                id="availability_requirement"
                name="availability_requirement"
                value={form.availability_requirement}
                onChange={handleChange}
              >
                <option value="standard">Standard Uptime (99.0%)</option>
                <option value="high">High Availability (99.9%)</option>
                <option value="critical">Mission Critical (99.99%+)</option>
              </select>
            </div>

            {/* Operations Preference */}
            <div className="form-group">
              <label htmlFor="ops_preference">Operations Preference</label>
              <select
                id="ops_preference"
                name="ops_preference"
                value={form.ops_preference}
                onChange={handleChange}
              >
                <option value="managed_services">Fully Managed / Serverless</option>
                <option value="balanced">Balanced (Hybrid Managed)</option>
                <option value="self_managed_ok">Self Managed (EC2 / K8s)</option>
              </select>
            </div>

            {/* Budget Sensitivity */}
            <div className="form-group">
              <label htmlFor="budget_sensitivity">Cost & Budget Sensitivity</label>
              <select
                id="budget_sensitivity"
                name="budget_sensitivity"
                value={form.budget_sensitivity}
                onChange={handleChange}
              >
                <option value="high">Strict Budget (Cost Sensitive)</option>
                <option value="medium">Moderate Budget</option>
                <option value="low">Performance Priority (Budget Flexible)</option>
              </select>
            </div>
          </div>

          <div className="modal-footer">
            <button type="button" className="btn-secondary" onClick={onClose} disabled={isSubmitting}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={isSubmitting}>
              {isSubmitting ? (
                <>
                  <span className="spinner"></span>
                  <span>Finding Match & Adapting...</span>
                </>
              ) : (
                <>
                  <span>🎯 Generate Recommendation</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
