# Comprehensive AWS Services Architecture Deep-Dive
**Project**: Renewable Energy News & Policy Tracker

This document serves as an exhaustive reference for every single AWS Service, logical component, and architectural decision utilized in this deployment. It breaks down the exact purpose of each service, the operational implications (security, cost, scale), and the precise number of instantiated resources.

---

## 1. Networking & Content Delivery

### Amazon Virtual Private Cloud (VPC)
- **Primary Use Case**: Provides the foundational, logically isolated virtual network where all backend compute resources reside. 
- **Implications**: Security is paramount in this application. By deploying into a VPC, we ensure that Lambda functions, databases, and message queues cannot be arbitrarily accessed from the public internet. It prevents unauthorized network interception and provides granular control via Security Groups and Network ACLs.
- **Resource Count**: 
  - **1x VPC** (`10.0.0.0/16` CIDR block)
  - **2x Availability Zones** (us-east-1a, us-east-1b) for high availability.

### Amazon VPC Subnets
- **Primary Use Case**: Segregating network traffic based on security requirements.
- **Implications**: 
  - *Public Subnets* directly route to the Internet Gateway, housing only the NAT Gateways and Load Balancers.
  - *Private App Subnets* are designed strictly for backend compute (Lambdas). They can access the internet only outbound through NAT.
  - *Private Data Subnets* are highly restricted, designed for any future database clusters, with zero internet exposure.
- **Resource Count**: 
  - **6x Subnets** (2 Public, 2 Private App, 2 Private Data).

### Internet Gateway (IGW) & NAT Gateways
- **Primary Use Case**: Facilitating inbound/outbound internet traffic.
- **Implications**: The IGW allows the public to reach the ALB. The NAT Gateways allow the private Lambda functions (like the Scraper) to fetch public policy websites (`mnre.gov.in`, `bundesnetzagentur.de`) without exposing the Lambda functions themselves to incoming public internet traffic.
- **Resource Count**: 
  - **1x Internet Gateway**
  - **2x NAT Gateways** (one per Availability Zone for redundancy)
  - **2x Elastic IPs** (attached to the NAT Gateways).

### VPC Endpoints (AWS PrivateLink)
- **Primary Use Case**: Ensuring that traffic between our private Subnets and internal AWS services (like S3, DynamoDB, Comprehend) never leaves the Amazon backbone network.
- **Implications**: Massively reduces latency, eliminates NAT Gateway data processing charges for AWS service traffic, and hardens security by bypassing the public internet entirely.
- **Resource Count**: 
  - **2x Gateway Endpoints** (S3, DynamoDB)
  - **4x Interface Endpoints** (Comprehend, Translate, SNS, API Gateway Execute-API).

### Application Load Balancer (ALB)
- **Primary Use Case**: While currently integrated tightly with API Gateway, the ALB provides a robust routing layer capable of scaling to millions of requests.
- **Implications**: Ensures that if we eventually move away from API Gateway to standard containers (ECS/EKS) or direct HTTP Lambda mapping, the load balancing architecture is already in place.
- **Resource Count**: 
  - **1x Application Load Balancer**
  - **1x Target Group** (Type: Lambda)
  - **1x HTTP Listener**.

---

## 2. Compute Services

### AWS Lambda
- **Primary Use Case**: The core compute engine for the entire platform. It runs our Python-based data gathering and AI processing logic in a fully serverless manner.
- **Implications**: Zero server maintenance (No EC2 patching). You only pay for the exact milliseconds the code executes. It scales instantly from zero to thousands of concurrent executions if suddenly 5,000 policies drop at once.
- **Resource Count**: 
  - **3x Lambda Functions**:
    1. `policy-scraper`: Connects to international URLs, extracts text, generates JSON payloads.
    2. `policy-processor`: Orchestrates AI Translation, Entity Extraction, and DynamoDB ingestion.
    3. `policy-api`: Exposes the processed DynamoDB records to the React frontend.

---

## 3. Storage & Databases

### Amazon S3 (Simple Storage Service)
- **Primary Use Case**: Object storage for raw data files, processed analytics data, application logging, and React frontend website hosting.
- **Implications**: S3 provides 11 9s (99.999999999%) of durability. Storing the raw JSON documents in S3 acts as a "data lake" architecture. If the database ever corrupts, we can completely rebuild it by replaying the raw JSON files from S3. The frontend bucket is configured to serve static web assets securely at scale.
- **Resource Count**: 
  - **4x S3 Buckets**:
    1. `renewable-energy-raw-*`: Holds the raw, un-translated JSON documents.
    2. `renewable-energy-processed-*`: Holds the enriched data (useful for AWS Athena/Glue analytics).
    3. `renewable-energy-cloudtrail-*`: Stores immutable audit logs.
    4. `renewable-energy-frontend-*`: Hosts the compiled React/Vite application.

### Amazon DynamoDB
- **Primary Use Case**: A NoSQL key-value database providing single-digit millisecond performance at any scale.
- **Implications**: We use a schemaless design to store the processed policy objects. This allows maximum flexibility. If a new policy introduces a new metadata field (like `subsidy_amount`), DynamoDB accepts it without requiring complex SQL schema migrations.
- **Resource Count**: 
  - **1x DynamoDB Table** (`RenewableEnergyPolicies` with Partition Key `country` and Sort Key `timestamp`).

---

## 4. Artificial Intelligence & Machine Learning

### Amazon Translate
- **Primary Use Case**: Automatically converting foreign-language policies into English.
- **Implications**: It uses deep learning models to deliver highly accurate translations. By translating both the `title` and `content` of documents from Spain (`.es`) and Germany (`.de`), we centralize the intelligence, allowing English-speaking analysts to immediately comprehend global shifts.
- **Resource Count**: 
  - **1x Integration Hook** (Called dynamically by the `policy-processor` Lambda).

### Amazon Comprehend
- **Primary Use Case**: Natural Language Processing (NLP) to extract named entities (Organizations, Locations, Commercial Items) and Key Phrases from the translated text.
- **Implications**: Instead of manually tagging documents, Comprehend automatically tags a document with entities like "Federal Network Agency" or "Government of India". This provides structured metadata for filtering and searching.
- **Resource Count**: 
  - **1x Integration Hook** (Called dynamically by the `policy-processor` Lambda).

---

## 5. Security & Authentication

### Amazon Cognito
- **Primary Use Case**: User identity and access management for the React frontend.
- **Implications**: Offloads the complex responsibility of securely storing passwords, handling password resets, and managing authentication tokens (JWT). Ensures only authorized company analysts can access the dashboard.
- **Resource Count**: 
  - **1x User Pool**
  - **1x Identity Pool**
  - **1x User Pool App Client**.

### AWS Identity and Access Management (IAM)
- **Primary Use Case**: Principle of Least Privilege enforcement.
- **Implications**: Every service has a custom IAM Role. The API Lambda can only read from DynamoDB, while the Processor Lambda can read/write. If the API Lambda is somehow compromised, the attacker cannot delete data.
- **Resource Count**: 
  - **1x Primary Lambda Execution Role** (with tightly scoped policy attachments).

### AWS CloudTrail
- **Primary Use Case**: Governance, compliance, and operational auditing.
- **Implications**: Every single API call made within the AWS account (e.g., someone modifying a security group, or an object being uploaded to S3) is logged. This provides an immutable paper trail for forensic analysis in case of a security breach.
- **Resource Count**: 
  - **1x CloudTrail Trail** (Multi-region).

---

## 6. Application Integration & Analytics

### Amazon API Gateway
- **Primary Use Case**: The "front door" for the frontend application to talk to the backend.
- **Implications**: We utilized HTTP API (v2) which is faster and cheaper than REST APIs. It natively handles CORS (Cross-Origin Resource Sharing), preventing browser security blocks, and proxies requests directly to the `policy-api` Lambda.
- **Resource Count**: 
  - **1x HTTP API Gateway**
  - **1x Integration Route** (`ANY /{proxy+}`)
  - **1x Deployment Stage** (`prod`).

### Amazon SNS (Simple Notification Service)
- **Primary Use Case**: Pub/Sub messaging for real-time alerts.
- **Implications**: Used by the processor to broadcast notifications. If a massive policy change occurs, SNS can fan out emails, SMS texts, or Slack Webhooks to analysts instantly.
- **Resource Count**: 
  - **1x SNS Topic** (`renewable-energy-alerts`).

### AWS Glue & Amazon Athena
- **Primary Use Case**: Serverless data cataloging and interactive SQL querying directly against S3.
- **Implications**: Analysts can write standard SQL queries to analyze years of processed policy JSON files sitting in the Processed S3 Bucket without needing to load them into an expensive data warehouse like Redshift.
- **Resource Count**: 
  - **1x Glue Database** (`renewable_energy_db`)
  - **1x Athena Workgroup** (`renewable_energy_workgroup`).
