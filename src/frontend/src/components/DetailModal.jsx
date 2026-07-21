import React from 'react';

export default function DetailModal({ detail, isLoading, error, onClose }) {
  if (!detail && !isLoading && !error) return null;

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-area">
            <span className="modal-tag">Architecture Detail View</span>
            <h2>{detail?.title || 'Loading Architecture...'}</h2>
          </div>
          <button className="btn-close" onClick={onClose}>
            &times;
          </button>
        </div>

        <div className="modal-body">
          {isLoading ? (
            <div className="detail-loading">
              <div className="spinner large"></div>
              <p>Fetching complete unprojected architecture details...</p>
            </div>
          ) : error ? (
            <div className="detail-error">
              <div className="error-icon">⚠️</div>
              <h3>Unable to Load Details</h3>
              <p>{error}</p>
            </div>
          ) : detail ? (
            <div className="detail-content">
              {/* Overview Badges */}
              <div className="specs-pills">
                <span className="pill spec">Use Case: <strong>{detail.use_case}</strong></span>
                <span className="pill spec">Scale: <strong>{detail.scale || 'N/A'}</strong></span>
                <span className="pill spec">Traffic: <strong>{detail.traffic_pattern || 'N/A'}</strong></span>
                <span className="pill spec">Latency: <strong>{detail.latency_sensitivity || 'N/A'}</strong></span>
                <span className="pill spec">Availability: <strong>{detail.availability_requirement || 'N/A'}</strong></span>
                <span className="pill spec">Ops: <strong>{detail.ops_preference || 'N/A'}</strong></span>
              </div>

              {/* Description */}
              {detail.description && (
                <div className="detail-section">
                  <h4>Description & Benefits</h4>
                  <p className="detail-text">{detail.description}</p>
                </div>
              )}

              {/* AWS Services Identified */}
              {detail.aws_services && detail.aws_services.length > 0 && (
                <div className="detail-section">
                  <h4>AWS Services</h4>
                  <div className="aws-badges">
                    {detail.aws_services.map((svc, idx) => (
                      <span className="aws-badge" key={idx}>
                        ☁️ {svc}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Topology Nodes */}
              {detail.topology?.nodes && detail.topology.nodes.length > 0 && (
                <div className="detail-section">
                  <h4>Topology Service Nodes</h4>
                  <div className="nodes-grid">
                    {detail.topology.nodes.map((node, idx) => (
                      <div className="node-card" key={node.id || idx}>
                        <div className="node-layer">{node.layer || 'Service'}</div>
                        <div className="node-name">{node.name}</div>
                        <div className="node-service">{node.service}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Topology Connections */}
              {detail.topology?.edges && detail.topology.edges.length > 0 && (
                <div className="detail-section">
                  <h4>Topology Traffic Connections</h4>
                  <div className="table-responsive">
                    <table className="edges-table">
                      <thead>
                        <tr>
                          <th>Source Node</th>
                          <th>Target Node</th>
                          <th>Protocol / Ports</th>
                          <th>Interaction Description</th>
                        </tr>
                      </thead>
                      <tbody>
                        {detail.topology.edges.map((edge, idx) => (
                          <tr key={idx}>
                            <td><code>{edge.source}</code></td>
                            <td><code>{edge.target}</code></td>
                            <td><span className="badge-protocol">{edge.protocol}</span></td>
                            <td>{edge.description}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}

              {/* Source Reference */}
              {detail.source_url && (
                <div className="detail-section source-link">
                  <span>Source Reference: </span>
                  <a href={detail.source_url} target="_blank" rel="noopener noreferrer">
                    {detail.source_url}
                  </a>
                </div>
              )}
            </div>
          ) : null}
        </div>

        <div className="modal-footer">
          <button className="btn-secondary" onClick={onClose}>
            Back to List
          </button>
        </div>
      </div>
    </div>
  );
}
