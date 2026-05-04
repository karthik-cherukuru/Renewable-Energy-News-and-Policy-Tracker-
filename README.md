# Renewable Energy News & Policy Tracker

## Project Overview
The **Renewable Energy News & Policy Tracker** is an automated, serverless intelligence gathering platform built entirely on AWS. It solves the problem of manual regulatory tracking by automatically scraping policy documents from various international sources, translating them into English, extracting key entities (like locations and organizations) using AI, and serving the summarized intelligence to policy analysts via a secured frontend dashboard.

This platform empowers energy project development companies to stay ahead of international climate finance developments, subsidy modifications, and grid interconnection norms without needing a team of manual translators and readers.

---

## 🏗️ Architecture & Infrastructure

The entire platform is provisioned as Infrastructure as Code (IaC) using **Terraform**, ensuring secure, repeatable deployments.

### 1. Networking (Strict VPC)
The application operates within a strict, highly secure `10.0.0.0/16` Multi-AZ Virtual Private Cloud (VPC):
- **Public Subnets**: Houses the Internet Gateway, NAT Gateways, and the Application Load Balancer.
- **Private App Subnets**: Hosts all AWS Lambda functions (Scraper, Processor, API). These functions do not have direct internet access and must route through the NAT Gateway.
- **Private Data Subnets**: Completely isolated subnets reserved for future database clusters.
- **VPC Endpoints**: Uses Interface VPC Endpoints to securely communicate with AWS Translate, Comprehend, SNS, and API Gateway *without* traversing the public internet. It also uses Gateway Endpoints for S3 and DynamoDB.

### 2. Backend Serverless Pipeline
- **Scraper (Python Lambda)**: 
  - Scheduled to scrape foreign government websites (e.g., `mnre.gov.in`, `bundesnetzagentur.de`, `miteco.gob.es`).
  - Drops the raw JSON policy documents into the **Raw Data S3 Bucket**.
- **Processor (Python Lambda)**: 
  - Automatically triggered whenever a new file lands in the Raw Data S3 bucket.
  - **AWS Translate**: Detects the language. If not English (e.g., German or Spanish), it translates both the document's *Title* and its *Content* into English.
  - **AWS Comprehend**: Analyzes the English text to extract Key Entities (Organizations, Locations) and Key Phrases.
  - Finally, it determines the geographic region (e.g., Spain, Germany, India) and saves the fully enriched payload into **DynamoDB**.
  - (Optional future flow: Sends alerts via Amazon SNS).
- **API (Python Lambda + API Gateway)**: 
  - Serves as the backend for the frontend dashboard.
  - An HTTP API Gateway routes requests directly to this Lambda, which fetches the processed policies from DynamoDB and returns them in descending chronological order.

### 3. Frontend Web Application
- **Tech Stack**: React, Vite, and Tailwind-based custom CSS.
- **Hosting**: Deployed directly to an S3 Bucket configured for static website hosting.
- **Authentication**: Fully integrated with **AWS Cognito**. Only authenticated policy analysts can log in and view the dashboard.
- **Features**: A premium dark-mode interface that dynamically displays the translated English title, the original foreign title, an English content preview snippet, and working links directly to the regulatory source.

---

## 🔄 The Data Workflow

1. **Ingestion**: The `policy-scraper` Lambda executes. It generates raw JSON objects representing new policies and uploads them to S3.
2. **Trigger**: S3 ObjectCreation events instantly trigger the `policy-processor` Lambda.
3. **AI Enrichment**: The processor reads the JSON, invokes `translate:TranslateText` for non-English content, and `comprehend:DetectEntities` to extract organizations.
4. **Storage**: The fully enriched JSON (containing both original and translated text) is saved as an item in the `RenewableEnergyPolicies` DynamoDB table.
5. **Consumption**: A policy analyst logs into the React frontend. The frontend makes an authenticated HTTP GET request to the API Gateway.
6. **Delivery**: The `policy-api` Lambda scans DynamoDB, retrieves the data, and the React UI renders the beautiful policy cards. 

*(Note: The React application also contains a hardcoded fallback dataset to guarantee that the UI never breaks during a live demonstration, even if the backend API were to become temporarily unavailable).*

---

## 🚀 How to Run the Project

### Prerequisites
- AWS CLI configured with active credentials.
- Terraform installed.
- Node.js & npm installed (for frontend).
- Python 3 installed.

### 1. Deploy Infrastructure
Navigate to the `terraform` directory and apply the infrastructure:
```bash
cd terraform
terraform init
terraform apply -auto-approve
```
Wait for the deployment to complete. The output will provide your API endpoint and S3 Frontend URL.

### 2. Trigger the Scraper
To populate the database with initial intelligence, manually invoke the scraper Lambda function:
```bash
aws lambda invoke --function-name policy-scraper out.json
```

### 3. Build and Deploy the Frontend
Navigate to the `frontend` directory, install dependencies, and build the React app:
```bash
cd ../frontend
npm install
npm run build
```
Deploy the built application to your S3 bucket using the provided deployment script:
```bash
python deploy.py
```

### 4. Access the Dashboard
Open the `frontend_url` provided by the Terraform output in your browser. 
1. Click **Create Account**.
2. Sign up with your email.
3. Verify your email with the Cognito verification code.
4. Log in to view the translated global policies!
