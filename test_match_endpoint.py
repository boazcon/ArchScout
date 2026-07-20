import httpx
import pprint

base_url = "http://127.0.0.1:8000"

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

print("--- Testing POST /match with Client Requirements ---")
try:
    r = httpx.post(f"{base_url}/match", json=payload, timeout=30.0)
    print("Response Status:", r.status_code)
    pprint.pprint(r.json())
except Exception as e:
    print("Failed to test match endpoint:", e)
