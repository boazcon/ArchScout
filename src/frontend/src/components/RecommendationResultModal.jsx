import React, { useState } from 'react';

export default function RecommendationResultModal({ result, onClose, onViewFullTopology }) {
  const [viewTab, setViewTab] = useState('visual'); // 'visual' | 'json'
  const [archTab, setArchTab] = useState('adapted'); // 'adapted' | 'base'
  const [copied, setCopied] = useState(false);

  if (!result) return null;

  const { match_status, message, base_recommendation, llm_adaptation } = result;
  const adaptedArch = llm_adaptation?.adapted_architecture;

  const activeArch = (archTab === 'adapted' && adaptedArch) ? adaptedArch : base_recommendation;

  const confidencePct = llm_adaptation?.confidence_score
    ? Math.round(llm_adaptation.confidence_score * 100)
    : null;

  const handleCopyJson = () => {
    navigator.clipboard.writeText(JSON.stringify(result, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-container result-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-area">
            <span className="modal-tag">Recommendation Results</span>
            <h2>Architectural Recommendation</h2>
          </div>

          <div className="header-tabs">
            <button
              className={`tab-btn ${viewTab === 'visual' ? 'active' : ''}`}
              onClick={() => setViewTab('visual')}
            >
              📊 Structured View
            </button>
            <button
              className={`tab-btn ${viewTab === 'json' ? 'active' : ''}`}
              onClick={() => setViewTab('json')}
            >
              {'{ }'} Raw JSON View
            </button>
            <button className="btn-close" onClick={onClose}>
              &times;
            </button>
          </div>
        </div>

        <div className="modal-body">
          {match_status === 'no_candidates' ? (
            <div className="no-candidates-state">
              <div className="empty-icon">📂</div>
              <h3>No Candidates Stored</h3>
              <p>{message || 'No architectures currently stored in the database match your criteria.'}</p>
            </div>
          ) : viewTab === 'json' ? (
            /* JSON View */
            <div className="json-view-wrapper">
              <div className="json-header">
                <span>Complete Recommendation JSON Payload (Including Base MongoDB + LLM Adapted Architecture)</span>
                <button className="btn-copy-json" onClick={handleCopyJson}>
                  {copied ? '✓ Copied!' : '📋 Copy JSON'}
                </button>
              </div>
              <pre className="json-code">
                <code>{JSON.stringify(result, null, 2)}</code>
              </pre>
            </div>
          ) : (
            /* Visual / Structured View */
            <div className="recommendation-content">
              {/* Confidence & Score Card */}
              {confidencePct !== null && (
                <div className="confidence-banner">
                  <div className="confidence-gauge">
                    <span className="confidence-value">{confidencePct}%</span>
                    <span className="confidence-label">Match Score</span>
                  </div>
                  <div className="confidence-text">
                    <h3>{adaptedArch ? adaptedArch.title : base_recommendation?.title}</h3>
                    <span className="use-case-tag">{adaptedArch ? adaptedArch.use_case : base_recommendation?.use_case}</span>
                  </div>
                </div>
              )}

              {/* LLM Relevance Explanation */}
              {llm_adaptation?.relevance_explanation && (
                <div className="detail-section">
                  <h4>💡 Why This Fits Your Requirements</h4>
                  <p className="detail-text relevance-box">
                    {llm_adaptation.relevance_explanation}
                  </p>
                </div>
              )}

              {/* LLM Tailored Adaptations */}
              {llm_adaptation?.tailored_adaptations && llm_adaptation.tailored_adaptations.length > 0 && (
                <div className="detail-section">
                  <h4>🛠️ Recommended Tailored Adaptations</h4>
                  <ul className="adaptations-list">
                    {llm_adaptation.tailored_adaptations.map((item, idx) => (
                      <li key={idx}>
                        <span className="bullet-icon">✨</span>
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Toggle Sub-tab for Adapted vs Base Candidate */}
              {adaptedArch && (
                <div className="arch-sub-toggle">
                  <span className="toggle-label">Inspect Topology Layout:</span>
                  <button
                    className={`sub-toggle-btn ${archTab === 'adapted' ? 'active' : ''}`}
                    onClick={() => setArchTab('adapted')}
                  >
                    ✨ LLM Adapted Architecture
                  </button>
                  <button
                    className={`sub-toggle-btn ${archTab === 'base' ? 'active' : ''}`}
                    onClick={() => setArchTab('base')}
                  >
                    📁 Base DB Candidate
                  </button>
                </div>
              )}

              {/* AWS Services */}
              {activeArch?.aws_services && activeArch.aws_services.length > 0 && (
                <div className="detail-section">
                  <h4>
                    AWS Services ({archTab === 'adapted' && adaptedArch ? 'Adapted Architecture' : 'Base DB Candidate'})
                  </h4>
                  <div className="aws-badges">
                    {activeArch.aws_services.map((svc, idx) => (
                      <span className="aws-badge" key={idx}>
                        ☁️ {svc}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* System Components (Nodes) */}
              {activeArch?.topology?.nodes && activeArch.topology.nodes.length > 0 && (
                <div className="detail-section">
                  <h4>
                    Topology Components & Nodes ({archTab === 'adapted' && adaptedArch ? 'Adapted Architecture' : 'Base Candidate'})
                  </h4>
                  <div className="nodes-grid">
                    {activeArch.topology.nodes.map((node, idx) => (
                      <div className="node-card" key={node.id || idx}>
                        <div className="node-layer">{node.layer || 'Service'}</div>
                        <div className="node-name">{node.name}</div>
                        <div className="node-service">{node.service}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* System Component Connections (Edges) */}
              {activeArch?.topology?.edges && activeArch.topology.edges.length > 0 && (
                <div className="detail-section">
                  <h4>
                    Traffic Connections & Edges ({archTab === 'adapted' && adaptedArch ? 'Adapted Architecture' : 'Base Candidate'})
                  </h4>
                  <div className="table-responsive">
                    <table className="edges-table">
                      <thead>
                        <tr>
                          <th>Source Component</th>
                          <th>Target Component</th>
                          <th>Protocol</th>
                          <th>Interaction Description</th>
                        </tr>
                      </thead>
                      <tbody>
                        {activeArch.topology.edges.map((edge, idx) => (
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
            </div>
          )}
        </div>

        <div className="modal-footer">
          {base_recommendation?.id && (
            <button
              className="btn-primary"
              onClick={() => {
                onClose();
                onViewFullTopology(base_recommendation.id);
              }}
            >
              Inspect Base DB Specs →
            </button>
          )}
          <button className="btn-secondary" onClick={onClose}>
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
