import unittest
from fastapi.testclient import TestClient
from src.server.api.route import app

class TestBackendEndpoints(unittest.TestCase):
    def test_invalid_object_id_returns_400(self):
        with TestClient(app) as client:
            response = client.get("/api/architectures/invalid_id_123")
            self.assertEqual(response.status_code, 400)
            self.assertIn("Invalid architecture ID format", response.json()["detail"])

    def test_get_architectures_projection(self):
        with TestClient(app) as client:
            response = client.get("/api/architectures")
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertIsInstance(data, dict)
            self.assertIn("items", data)
            self.assertIn("total", data)
            self.assertIn("has_more", data)
            items = data["items"]
            self.assertIsInstance(items, list)
            if items:
                item = items[0]
                self.assertIn("id", item)
                self.assertIn("title", item)
                self.assertIn("use_case", item)
                self.assertNotIn("topology", item)
                self.assertNotIn("nodes", item)
                self.assertNotIn("description", item)

    def test_recommendation_endpoint_valid_payload(self):
        payload = {
            "use_case": "web_application",
            "scale": "medium",
            "traffic_pattern": "steady",
            "latency_sensitivity": "medium",
            "processing_style": "request_response",
            "data_intensity": "medium",
            "availability_requirement": "high",
            "ops_preference": "managed_services",
            "budget_sensitivity": "medium"
        }
        with TestClient(app) as client:
            response = client.post("/api/recommendations", json=payload)
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertIn("match_status", data)

if __name__ == "__main__":
    unittest.main()



