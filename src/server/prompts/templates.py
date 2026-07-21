"""
Prompt templates and builder functions for Gemini LLM calls.
"""

from typing import List, Any


def build_adaptation_prompt(req: Any, arch_summary: str) -> str:
    """
    Constructs the prompt for adapting a base architecture to client requirements.
    """
    return f"""You are an expert cloud solutions architect.

Client Requirements:
- Use Case: {req.use_case}
- Scale: {req.scale}
- Traffic Pattern: {req.traffic_pattern}
- Latency Sensitivity: {req.latency_sensitivity}
- Processing Style: {req.processing_style}
- Data Intensity: {req.data_intensity}
- Availability Requirement: {req.availability_requirement}
- Ops Preference: {req.ops_preference}
- Budget Sensitivity: {req.budget_sensitivity}

Base Architecture Selected from Database:
{arch_summary}

Task:
1. Analyze the base architecture selected from the database and explain how to adapt it to fit the client's specific requirements.
2. Assign a confidence score (0.0 to 1.0) and list step-by-step adaptations needed.
3. Construct a fully customized `adapted_architecture` JSON object containing the complete updated title, parameters matching the client requirements, updated list of AWS services, description, AND the complete updated topology (`nodes` and `edges`) reflecting all recommended modifications.
"""


def build_discovery_prompt(
    selected_domains: List[str],
    selected_tech_stack: str,
    selected_pattern: str,
    selected_source_type: str
) -> str:
    """
    Constructs a dynamic Google Search grounded discovery prompt for discovering 10 novel architectures.
    """
    domains_str = "\n".join(f"- {d}" for d in selected_domains)

    return (
        f"Search the web using Google Search for 10 distinct, production-grade cloud architecture topologies on AWS.\n\n"
        f"Target Domain Categories:\n{domains_str}\n\n"
        f"Specific Architectural Focus:\n"
        f"- Architectural Pattern: {selected_pattern}\n"
        f"- Core Technology Stack: {selected_tech_stack}\n"
        f"- Target Source Types: {selected_source_type}\n\n"
        f"Search & Extraction Guidelines:\n"
        f"1. Search for modern, real-world AWS architecture patterns published or updated recently (2024–2026).\n"
        f"2. Focus on technical engineering articles, architectural case studies, and enterprise blueprints matching '{selected_source_type}'.\n"
        f"3. Ensure high structural diversity across all 10 returned architectures.\n"
        f"4. For each architecture identified, extract its complete specification into the requested JSON list schema, including AWS services, processing style, scale parameters, node/edge connections, AND the exact real authoritative web URL as `source_url`.\n"
        f"5. Set `use_case` strictly to one of: web_application | public_api | ecommerce | real_time_analytics | batch_processing | event_processing | media_delivery | internal_tool | iot_ingestion | ml_inference."
    )
