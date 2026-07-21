import hashlib
from enum import Enum
from typing import List, Optional, Literal
from pydantic import BaseModel, Field

UseCaseType = Literal[
    "web_application",
    "public_api",
    "ecommerce",
    "real_time_analytics",
    "batch_processing",
    "event_processing",
    "media_delivery",
    "internal_tool",
    "iot_ingestion",
    "ml_inference"
]


class TopologyNode(BaseModel):
    """Represents a service node in the architecture diagram."""
    id: str = Field(description="Unique identifier for the node, e.g. 'node_cf', 'node_alb'.")
    name: str = Field(description="Descriptive name of the component, e.g. 'Amazon CloudFront'.")
    service: str = Field(description="Normalized service or component name, e.g. 'CloudFront', 'ALB', 'EC2', 'RDS', 'S3'.")
    layer: str = Field(description="Architectural layer: Presentation, Logic, Data, Security, Integration, Management, etc.")


class TopologyEdge(BaseModel):
    """Represents a connection/traffic flow between two service nodes."""
    source: str = Field(description="ID of the source node.")
    target: str = Field(description="ID of the target node.")
    protocol: str = Field(description="Network protocol or ports used, e.g. 'HTTPS', 'HTTP', 'TCP (3306)', 'AMQP'.")
    description: str = Field(description="Brief description of the interaction/traffic flow.")


class Topology(BaseModel):
    """Represents the architectural service and connectivity structure."""
    nodes: List[TopologyNode] = Field(default_factory=list, description="List of components/nodes.")
    edges: List[TopologyEdge] = Field(default_factory=list, description="List of connections/edges.")


class ArchitecturalStructure(BaseModel):
    """Normalized structured architecture schema containing design details and topology."""
    title: str = Field(description="A descriptive title of the architecture.")
    use_case: UseCaseType = Field(
        description="Primary use case. MUST be strictly one of: 'web_application', 'public_api', 'ecommerce', 'real_time_analytics', 'batch_processing', 'event_processing', 'media_delivery', 'internal_tool', 'iot_ingestion', 'ml_inference'."
    )
    scale: str = Field(description="Estimated workload scale: 'small', 'medium', 'large', 'enterprise'.")
    traffic_pattern: str = Field(description="Workload traffic pattern: 'steady', 'bursty', 'predictable', 'spiky'.")
    latency_sensitivity: str = Field(description="Sensitivity to latency: 'high', 'medium', 'low'.")
    processing_style: str = Field(description="Workload processing style: 'request_response', 'event_driven', 'batch', 'realtime'.")
    data_intensity: str = Field(description="Intensity of data processing: 'high', 'medium', 'low'.")
    availability_requirement: str = Field(description="Required availability SLA level: 'low', 'medium', 'high', 'critical'.")
    ops_preference: str = Field(description="Operational management preference: 'managed', 'serverless', 'self_managed', 'balanced'.")
    budget_sensitivity: str = Field(description="Sensitivity to cost: 'high', 'medium', 'low'.")
    aws_services: List[str] = Field(default_factory=list, description="List of AWS services identified in the architecture.")
    source_url: Optional[str] = Field(default=None, description="The authoritative website URL or reference documentation link where this architecture specification was found.")
    topology: Topology = Field(default_factory=Topology, description="Topological layout mapping nodes and connections.")
    description: str = Field(description="Summarized description of the design benefits and goals.")

    def compute_data_signature(self) -> str:
        """
        Generates a deterministic unique SHA256 signature based on key structural workload data.
        """
        raw_components = [
            str(self.title).strip().lower(),
            str(self.use_case).strip().lower(),
            str(self.scale).strip().lower(),
            str(self.traffic_pattern).strip().lower(),
            str(self.latency_sensitivity).strip().lower(),
            str(self.processing_style).strip().lower(),
            str(self.data_intensity).strip().lower(),
            str(self.availability_requirement).strip().lower(),
            str(self.ops_preference).strip().lower(),
            str(self.budget_sensitivity).strip().lower(),
            ",".join(sorted(s.strip().lower() for s in self.aws_services))
        ]
        composite_str = "|".join(raw_components)
        return hashlib.sha256(composite_str.encode("utf-8")).hexdigest()


class LLMProvider(str, Enum):
    GEMINI = "gemini"
    OPENAI = "openai"
    MOCK = "mock"


class LLMConfig(BaseModel):
    """Configuration settings for LLM structured extraction."""
    provider: LLMProvider = Field(default=LLMProvider.GEMINI, description="The LLM API provider.")
    api_key: Optional[str] = Field(default=None, description="API Key.")
    model_name: str = Field(default="gemini-3.5-flash", description="Model identifier to call.")


class MongoConfig(BaseModel):
    """Configuration settings for MongoDB connection and storage."""
    uri: str = Field(default="mongodb://localhost:27017", description="MongoDB connection URI.")
    database: str = Field(default="cloud_scraper", description="The database to store architectures in.")
    collection: str = Field(default="architectures", description="The collection name to save to.")


class ArchitectureRequirements(BaseModel):
    use_case: str = Field(
        ...,
        description="The primary application domain, e.g., web_application | public_api | ecommerce | real_time_analytics | batch_processing | event_processing | media_delivery | internal_tool | iot_ingestion | ml_inference"
    )
    scale: str = Field(
        ...,
        description="The infrastructure or processing scale, e.g., small | medium | large"
    )
    traffic_pattern: str = Field(
        ...,
        description="The traffic pattern, e.g., steady | bursty | spiky | scheduled | unpredictable"
    )
    latency_sensitivity: str = Field(
        ...,
        description="Response latency requirements, e.g., low | medium | high"
    )
    processing_style: str = Field(
        ...,
        description="System processing workflow, e.g., request_response | event_driven | batch | streaming"
    )
    data_intensity: str = Field(
        ...,
        description="Data volume/intensity, e.g., low | medium | high"
    )
    availability_requirement: str = Field(
        ...,
        description="Availability/uptime requirements, e.g., standard | high | critical"
    )
    ops_preference: str = Field(
        ...,
        description="Operations and hosting preferences, e.g., managed_services | balanced | self_managed_ok"
    )
    budget_sensitivity: str = Field(
        ...,
        description="Cost limits and cost sensitivity, e.g., low | medium | high"
    )


class ArchitectureAdaptation(BaseModel):
    confidence_score: Optional[float] = Field(
        default=None, 
        description="Confidence score from 0.0 to 1.0 indicating suitability of adapting this base architecture."
    )
    relevance_explanation: str = Field(
        ..., 
        description="Detailed explanation of how the base architecture satisfies the client's requirements."
    )
    tailored_adaptations: List[str] = Field(
        ..., 
        description="Specific modifications, scaling options, or service additions needed to adapt the base architecture exactly to the client's requirements."
    )
    adapted_architecture: Optional[ArchitecturalStructure] = Field(
        default=None,
        description="The complete modified architectural structure (including updated title, specs, aws_services, and topology nodes/edges) tailored specifically to the client requirements."
    )
