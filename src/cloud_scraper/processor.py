import logging
import os
from typing import Optional

from .models import LLMConfig, LLMProvider, ArchitecturalStructure

logger = logging.getLogger(__name__)

class ArchitectureExtractor:
    """Uses LLM APIs to perform structured parsing of architecture text into Pydantic models."""

    def __init__(self, config: LLMConfig):
        self.config = config

    def extract(self, text: str) -> ArchitecturalStructure:
        """
        Parses cleaned plain text and extracts the architectural metadata and topology mapping.
        
        Args:
            text: Cleaned text from the scraper parser.
            
        Returns:
            An ArchitecturalStructure Pydantic object.
        """
        prompt = (
            "You are a Cloud Architecture expert. Analyze the following document and extract its "
            "architecture description, metadata, AWS services, and service topology (nodes and connections).\n\n"
            "Format the output strictly according to the requested JSON schema.\n\n"
            f"Document:\n{text}"
        )

        if self.config.provider == LLMProvider.GEMINI:
            return self._extract_via_gemini(prompt)
        elif self.config.provider == LLMProvider.OPENAI:
            return self._extract_via_openai(prompt)
        elif self.config.provider == LLMProvider.MOCK:
            return self._extract_via_mock()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.config.provider}")

    def _extract_via_mock(self) -> ArchitecturalStructure:
        """Returns a high-fidelity mock representation of the AWS 3-tier architecture document."""
        from .models import Topology, TopologyNode, TopologyEdge
        logger.info("Generating mock architecture structure for testing...")
        return ArchitecturalStructure(
            title="Classic AWS 3-Tier Web Application Architecture",
            use_case="web_application",
            scale="medium",
            traffic_pattern="bursty",
            latency_sensitivity="medium",
            processing_style="request_response",
            data_intensity="medium",
            availability_requirement="high",
            ops_preference="balanced",
            budget_sensitivity="medium",
            aws_services=[
                "CloudFront",
                "Application Load Balancer",
                "EC2",
                "Elastic Beanstalk",
                "RDS",
                "S3"
            ],
            topology=Topology(
                nodes=[
                    TopologyNode(id="node_cf", name="Amazon CloudFront", service="CloudFront", layer="Presentation"),
                    TopologyNode(id="node_alb", name="Application Load Balancer", service="ALB", layer="Presentation"),
                    TopologyNode(id="node_app", name="Application Server (EC2)", service="EC2", layer="Logic"),
                    TopologyNode(id="node_db", name="Amazon RDS", service="RDS", layer="Data"),
                    TopologyNode(id="node_s3", name="Amazon S3", service="S3", layer="Data")
                ],
                edges=[
                    TopologyEdge(source="node_cf", target="node_alb", protocol="HTTPS", description="Edge routing to load balancer"),
                    TopologyEdge(source="node_alb", target="node_app", protocol="HTTP", description="Distributing traffic to app instances"),
                    TopologyEdge(source="node_app", target="node_db", protocol="SQL", description="Database queries and persistence"),
                    TopologyEdge(source="node_app", target="node_s3", protocol="HTTPS", description="Static assets storage")
                ]
            ),
            description="A classic three-tier AWS architecture separating presentation, logic, and database layers for scalable e-commerce or web applications."
        )

    def _extract_via_gemini(self, prompt: str) -> ArchitecturalStructure:
        """Invokes official Google GenAI SDK for structured schema output."""
        try:
            from google import genai
            from google.genai import types
        except ImportError:
            logger.error("google-genai package is not installed. Please run pip install google-genai.")
            raise RuntimeError("Missing dependency: google-genai")

        # Resolve API Key
        api_key = self.config.api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Gemini API key is missing. Please set it in config or GEMINI_API_KEY env var.")

        logger.info("Calling Gemini (%s) for structured extraction...", self.config.model_name)
        
        # Initialize Google GenAI client
        client = genai.Client(api_key=api_key)
        
        response = client.models.generate_content(
            model=self.config.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ArchitecturalStructure,
                temperature=0.1
            ),
        )
        
        if not response.text:
            raise RuntimeError("Gemini returned empty response text.")

        logger.debug("Successfully received response from Gemini: %s", response.text)
        return ArchitecturalStructure.model_validate_json(response.text)

    def _extract_via_openai(self, prompt: str) -> ArchitecturalStructure:
        """Invokes OpenAI SDK with structured Pydantic parsing format."""
        try:
            from openai import OpenAI
        except ImportError:
            logger.error("openai package is not installed. Please run pip install openai.")
            raise RuntimeError("Missing dependency: openai")

        # Resolve API Key
        api_key = self.config.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key is missing. Please set it in config or OPENAI_API_KEY env var.")

        logger.info("Calling OpenAI (%s) for structured extraction...", self.config.model_name)
        
        client = OpenAI(api_key=api_key)
        
        response = client.beta.chat.completions.parse(
            model=self.config.model_name,
            messages=[
                {
                    "role": "system",
                    "content": "You are a professional system designer who maps cloud architectures into strict topology definitions."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format=ArchitecturalStructure,
            temperature=0.1
        )
        
        parsed_result = response.choices[0].message.parsed
        if not parsed_result:
            raise RuntimeError("OpenAI failed to parse response into the ArchitecturalStructure schema.")

        logger.debug("Successfully received response from OpenAI.")
        return parsed_result
