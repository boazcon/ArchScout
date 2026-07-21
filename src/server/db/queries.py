from models.pydantic_models import ArchitectureRequirements

def build_recommendation_pipeline(request: ArchitectureRequirements) -> list:
    """Builds a MongoDB aggregation pipeline to score and rank candidate architectures."""
    return [
        # Stage 1: Hard filter by use_case
        {
            "$match": {
                "use_case": request.use_case
            }
        },
        
        # Stage 2: Calculate dynamic match_score out of 10 points max
        {
            "$addFields": {
                "match_score": {
                    "$add": [
                        # processing_style (2.0 points)
                        {"$cond": [{"$eq": ["$processing_style", request.processing_style]}, 2.0, 0]},
                        
                        # budget_sensitivity & latency_sensitivity (1.5 points each)
                        {"$cond": [{"$eq": ["$budget_sensitivity", request.budget_sensitivity]}, 1.5, 0]},
                        {"$cond": [{"$eq": ["$latency_sensitivity", request.latency_sensitivity]}, 1.5, 0]},
                        
                        # Remaining fields (1.0 point each)
                        {"$cond": [{"$eq": ["$scale", request.scale]}, 1.0, 0]},
                        {"$cond": [{"$eq": ["$traffic_pattern", request.traffic_pattern]}, 1.0, 0]},
                        {"$cond": [{"$eq": ["$data_intensity", request.data_intensity]}, 1.0, 0]},
                        {"$cond": [{"$eq": ["$availability_requirement", request.availability_requirement]}, 1.0, 0]},
                        {"$cond": [{"$eq": ["$ops_preference", request.ops_preference]}, 1.0, 0]}
                    ]
                }
            }
        },
        
        # Stage 3: Sort by highest score
        {
            "$sort": {
                "match_score": -1
            }
        },
        
        # Stage 4: Limit to top 1 document
        {
            "$limit": 1
        }
    ]
