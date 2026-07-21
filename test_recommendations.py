import asyncio
import pprint
from unittest.mock import AsyncMock, MagicMock
from httpx import AsyncClient, ASGITransport
from src.server.api.route import app

payload = {
    "use_case": "ecommerce",
    "scale": "medium",
    "traffic_pattern": "bursty",
    "latency_sensitivity": "medium",
    "processing_style": "request_response",
    "data_intensity": "medium",
    "availability_requirement": "high",
    "ops_preference": "managed_services",
    "budget_sensitivity": "medium"
}

sample_mongo_doc = {
    "_id": "60d5ec49f1b2c81234567890",
    "title": "E-Commerce Microservices Topology",
    "use_case": "ecommerce",
    "description": "Scalable e-commerce platform with API Gateway, Order Service, Catalog Service, and Redis caching.",
    "scale": "medium",
    "traffic_pattern": "bursty",
    "latency_sensitivity": "medium",
    "processing_style": "request_response",
    "data_intensity": "medium",
    "availability_requirement": "high",
    "ops_preference": "managed_services",
    "budget_sensitivity": "medium",
    "components": [
        {"name": "API Gateway"},
        {"name": "Order Microservice"},
        {"name": "Catalog Microservice"},
        {"name": "Redis Cache"}
    ],
    "topology": {
        "nodes": [
            {"name": "Cloudfront CDN"},
            {"name": "Application Load Balancer"},
            {"name": "EKS Cluster"},
            {"name": "Aurora PostgreSQL"}
        ]
    }
}

async def mock_to_list(length=1):
    return [dict(sample_mongo_doc)]

async def test_recommendations_endpoint():
    print("Request Payload for POST /recommendations:\n")
    pprint.pprint(payload)
    print("\n" + "="*50 + "\n")
    
    mock_cursor = MagicMock()
    mock_cursor.to_list = AsyncMock(side_effect=mock_to_list)
    mock_collection = MagicMock()
    mock_collection.aggregate.return_value = mock_cursor
    
    app.state.collection = mock_collection
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/recommendations", json=payload)
        print("Status Code:", response.status_code)
        print("\nJSON Response:")
        try:
            pprint.pprint(response.json())
        except Exception:
            print("Raw Response:", response.text)

if __name__ == "__main__":
    asyncio.run(test_recommendations_endpoint())
