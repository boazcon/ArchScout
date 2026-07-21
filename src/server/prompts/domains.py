"""
Specialized domain categories, tech combinations, and patterns used for Google Search grounded architecture discovery.
"""

DOMAIN_CATEGORIES = [
    "Healthcare & Life Sciences (e.g. HIPAA compliant EHR processing, medical imaging AI, genomic sequencing pipelines)",
    "Financial Services & FinTech (e.g. high-frequency trading, real-time fraud detection, core banking, PCI-DSS payment gateways)",
    "Gaming & Interactive Entertainment (e.g. multiplayer matchmaking, game state synchronization, global leaderboard caching)",
    "AdTech & Marketing Analytics (e.g. real-time bidding, clickstream attribution, hyper-personalized recommendation engines)",
    "Supply Chain & Smart Logistics (e.g. cold-chain IoT tracking, warehouse automated routing, fleet telematics)",
    "Security & Zero Trust (e.g. automated threat detection, SIEM log ingestion, automated incident response, KMS key rotation)",
    "GenAI & Advanced LLM RAG (e.g. multi-tenant vector search, agentic workflow orchestration, document parsing pipelines)",
    "DevOps & Platform Engineering (e.g. GitOps Kubernetes deployments, automated canary testing, cloud infrastructure provisioning)",
    "Smart Cities & Connected Mobility (e.g. EV charging station grids, traffic camera computer vision, smart meter telemetry)",
    "Media & Content Delivery (e.g. low-latency live streaming, automated DRM encryption, dynamic video transcoding)",
    "E-Commerce & Retail (e.g. flash-sale flash crowd handling, distributed inventory reservation, multi-region catalog search)",
    "Energy & Utilities (e.g. smart grid telemetry, SCADA integration, predictive maintenance for wind/solar farms)"
]

TECH_STACK_COMBINATIONS = [
    "AWS EKS + MSK (Kafka) + Fargate + ElastiCache Redis",
    "AWS Lambda + EventBridge + DynamoDB Streams + Step Functions",
    "Amazon Bedrock + OpenSearch Serverless + AWS Glue Iceberg",
    "AWS AppRunner + Aurora Serverless v2 + Amazon SQS + CloudFront",
    "Amazon EMR Serverless + Redshift + Kinesis Data Streams",
    "AWS ECS + Global Accelerator + AWS WAF + KMS + Secrets Manager",
    "AWS Batch + ParallelCluster + FSx for Lustre + S3 Express One Zone",
    "AWS IoT Core + Timestream + Lambda + Managed Grafana"
]

ARCHITECTURAL_PATTERNS = [
    "Event-Driven Microservices with Saga Pattern for Distributed Transactions",
    "CQRS & Event Sourcing with Read-Model Projection",
    "Zero Trust Microsegmentation & Service Mesh with Mutual TLS",
    "Real-Time Stream Processing Kappa Architecture",
    "Multi-Region Active-Active High Availability & Disaster Recovery",
    "Serverless Async Fan-Out & Outbox Pattern",
    "Retrieval-Augmented Generation (RAG) Vector Indexing Pipeline"
]

TARGET_SOURCE_TYPES = [
    "Tech engineering blogs (e.g. Netflix, Uber, Airbnb, Pinterest, Stripe, DoorDash engineering blogs)",
    "AWS Official Architecture Center & AWS Blogs (Architecture / Big Data / AI)",
    "Enterprise Cloud Architecture Whitepapers & Case Studies (InfoQ, DZone, CNCF)"
]
