from enum import Enum
from typing import List, Dict, Optional
from pydantic import BaseModel, Field

class ScraperConfig(BaseModel):
    """Configuration settings for the HTML crawler and parser."""
    timeout_seconds: float = Field(
        default=10.0,
        description="Timeout in seconds for HTTP requests."
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts for failed HTTP requests."
    )
    retry_backoff_factor: float = Field(
        default=2.0,
        description="Factor by which retry backoff time increases."
    )
    user_agent: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        description="User-Agent header to use for requests."
    )
    follow_redirects: bool = Field(
        default=True,
        description="Whether to follow redirects during scraping."
    )
    concurrency_limit: int = Field(
        default=2,
        description="Maximum concurrent HTTP requests."
    )
    request_delay_seconds: float = Field(
        default=1.0,
        description="Delay in seconds between requests to prevent rate limits."
    )
    disallowed_tags: List[str] = Field(
        default=[
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "aside",
            "form",
            "iframe",
            "noscript",
            "svg",
            "button",
            "select",
            "option",
            "textarea",
            "style",
            "link",
            "meta"
        ],
        description="HTML tags that should be stripped away during cleaning."
    )

class FilterConfig(BaseModel):
    """Configuration settings for the architectural heuristics filter."""
    keywords: List[str] = Field(
        default=[
            # General Concepts
            "architecture",
            "infrastructure",
            "cloud",
            "pipeline",
            "microservices",
            "database",
            "serverless",
            "devops",
            "kubernetes",
            "docker",
            "terraform",
            "virtualization",
            "load balancer",
            "autoscaling",
            "caching",
            "message queue",
            # AWS Common Services
            "aws",
            "s3",
            "ec2",
            "lambda",
            "rds",
            "dynamodb",
            "sqs",
            "sns",
            "vpc",
            "iam",
            "ecs",
            "eks",
            "cloudfront",
            "apigateway",
            "route53",
            "kinesis",
            "fargate"
        ],
        description="List of keywords to check for. Can include specific cloud services."
    )
    min_unique_keywords: int = Field(
        default=3,
        description="Minimum number of unique architectural keywords that must match."
    )
    min_total_matches: int = Field(
        default=5,
        description="Minimum total count of keyword occurrences required to pass."
    )
    case_sensitive: bool = Field(
        default=False,
        description="Whether keyword matching should be case-sensitive."
    )

class FilterResult(BaseModel):
    """Result model containing heuristic evaluation details."""
    is_passed: bool = Field(
        description="Whether the text passed the heuristic cloud architecture check."
    )
    unique_keyword_count: int = Field(
        description="Number of unique keywords matched in the text."
    )
    total_match_count: int = Field(
        description="Total frequency of all matching keywords."
    )
    matched_keywords: Dict[str, int] = Field(
        description="Map of matching keywords to their respective occurrence count."
    )

class ScrapingMetrics(BaseModel):
    """Metrics tracking text extraction efficiency."""
    raw_html_length: int = Field(
        description="Character length of the fetched raw HTML."
    )
    cleaned_text_length: int = Field(
        description="Character length of the aggressively cleaned text."
    )
    reduction_ratio: float = Field(
        description="The percentage reduction in content size (1 - clean/raw)."
    )

class PipelineResult(BaseModel):
    """Unified response model containing output text and execution metadata."""
    url: str = Field(
        description="The target URL processed by the pipeline."
    )
    is_passed: bool = Field(
        description="True if the URL met cloud architecture heuristic thresholds, False otherwise."
    )
    metrics: ScrapingMetrics = Field(
        description="Text cleaning efficiency statistics."
    )
    filter_details: FilterResult = Field(
        description="Heuristic filter metrics and matching keywords."
    )
    cleaned_text: Optional[str] = Field(
        default=None,
        description="The cleaned text content. Populated only if is_passed is True."
    )
    extracted_images: List[str] = Field(
        default_factory=list,
        description="List of extracted diagram image URLs from the document."
    )
    architecture_details: Optional['ArchitecturalStructure'] = Field(
        default=None,
        description="Structured architecture topology and metadata extraction results if LLM parsing was performed."
    )
    is_saved_to_db: Optional[bool] = Field(
        default=None,
        description="Whether the structured JSON document was successfully saved to MongoDB (True) or skipped as a duplicate (False)."
    )
    discovered_links: List[str] = Field(
        default_factory=list,
        description="List of absolute URLs discovered on the page."
    )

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
    use_case: str = Field(description="Primary use case, e.g., 'web_application', 'data_pipeline', 'microservices', 'iot'.")
    scale: str = Field(description="Estimated workload scale: 'small', 'medium', 'large', 'enterprise'.")
    traffic_pattern: str = Field(description="Workload traffic pattern: 'steady', 'bursty', 'predictable', 'spiky'.")
    latency_sensitivity: str = Field(description="Sensitivity to latency: 'high', 'medium', 'low'.")
    processing_style: str = Field(description="Workload processing style: 'request_response', 'event_driven', 'batch', 'realtime'.")
    data_intensity: str = Field(description="Intensity of data processing: 'high', 'medium', 'low'.")
    availability_requirement: str = Field(description="Required availability SLA level: 'low', 'medium', 'high', 'critical'.")
    ops_preference: str = Field(description="Operational management preference: 'managed', 'serverless', 'self_managed', 'balanced'.")
    budget_sensitivity: str = Field(description="Sensitivity to cost: 'high', 'medium', 'low'.")
    aws_services: List[str] = Field(default_factory=list, description="List of AWS services identified in the architecture.")
    topology: Topology = Field(default_factory=Topology, description="Topological layout mapping nodes and connections.")
    description: str = Field(description="Summarized description of the design benefits and goals.")

class LLMProvider(str, Enum):
    GEMINI = "gemini"
    OPENAI = "openai"
    MOCK = "mock"

class LLMConfig(BaseModel):
    """Configuration settings for LLM structured extraction."""
    provider: LLMProvider = Field(default=LLMProvider.GEMINI, description="The LLM API provider.")
    api_key: Optional[str] = Field(default=None, description="API Key. If not set, reads from GEMINI_API_KEY or OPENAI_API_KEY environment variables.")
    model_name: str = Field(default="gemini-3.5-flash", description="Model identifier to call, e.g., 'gemini-3.5-flash' or 'gpt-4o-mini'.")

class MongoConfig(BaseModel):
    """Configuration settings for MongoDB connection and storage."""
    uri: str = Field(default="mongodb://localhost:27017", description="MongoDB connection connection URI.")
    database: str = Field(default="cloud_scraper", description="The database to store architectures in.")
    collection: str = Field(default="architectures", description="The collection name to save to.")

