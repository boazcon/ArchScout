from typing import Optional, List
from pydantic import BaseModel, Field, HttpUrl

class ScrapeRequest(BaseModel):
    url: HttpUrl
    max_depth: Optional[int] = 2
    max_pages: Optional[int] = 5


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
    confidence_score: float = Field(
        ..., 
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


