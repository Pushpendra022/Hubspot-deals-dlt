HubSpot DLT Integration Test – Task List
📌 Overview

Complete a test to validate the DLT Generator tool by implementing a HubSpot Deals data extraction service.

⚠️ Important rule:

First step is to generate the service structure
Then you must update documentation templates in docs/ folder
🟢 Phase 1: Generate Structure & Update Documentation
⏳ Timeline: Days 1–2
✅ Task 1.1: Generate Service Structure
🕒 Day 1 (Morning – 2 hours)
What you need to do:
Clone repository:
git clone https://github.com/Glynac-Al/Backend-Tools-and-assessment.git
Create configuration JSON file with project name:
"hubspot-deals-etl"
Set service name:
"hubspot_deals"
Configure ports:
dev = 5200
stage = 5201
prod = 5202
Run DLT generator:
python dlt_generator.py -c your-config.json
Navigate to generated project directory
Explore docs/ folder for templates
📘 Task 1.2: Update HubSpot Deals API Integration Document
🕒 Day 1 (Afternoon – 3 hours)
What you need to do:
Open API integration documentation in docs/
Update with HubSpot CRM API v3
Must include:
Authentication method:
Private app access tokens
Deals endpoint:
/crm/v3/objects/deals
Query parameters:
limit
after
properties
archived
Response structure (with sample JSON)
Rate limits + error handling
List all available HubSpot deal properties
🗄 Task 1.3: Update Database Schema Document
🕒 Day 2 (Morning – 2 hours)
What you need to do:
Open database schema template in docs/
Must design:
PostgreSQL table for deals
Include:
HubSpot → PostgreSQL type mapping
ETL metadata fields:
_extracted_at
_scan_id
tenant_id
Indexes:
tenant
dates
stages
CREATE TABLE statements
Multi-tenant data isolation design
📄 Task 1.4: Update API Documentation
🕒 Day 2 (Afternoon – 2 hours)
What you need to do:
Open API documentation template in docs/
Must include:
REST endpoints your service exposes
Request/response schemas for deal extraction
Authentication requirements
Error responses + status codes
Example requests:
start scan
get results
🟡 Phase 2: Data Addition Tasks
⏳ Timeline: Days 3–4
🧪 Task 2.1: Set Up HubSpot Developer Account
🕒 Day 3 (Full day – 4 hours)
What you need to do:
Go to:
https://developers.hubspot.com/
Create developer account
Create test account in portal
Go to:
Settings → Integrations → Private Apps
Create private app:
Name: "DLT Deals Extractor"
Configure scope:
crm.objects.deals.read
Generate access token and store securely
🧾 Task 2.2: Add Test Deal Records
🕒 Day 4 (Full day – 3 hours)
What you need to do:
Create 5 test deals in HubSpot
Must include variety:
Deal stages:
qualified
presentation scheduled
closed won
closed lost
Deal amounts:
$5K
$25K
$50K
$75K
$100K
Add:
descriptions
close dates
Record deal IDs for verification
🔵 Phase 3: Implementation Tasks
⏳ Timeline: Days 5–7
⚙ Task 3.1: Update Environment Configuration
🕒 Day 5 (Morning – 1 hour)
What you need to do:
Update .env file
Must configure:
HubSpot API settings
API base URL
timeout settings
pipeline name = hubspot_deals
database schema settings
Keep DB credentials for dev environment
💻 Task 3.2: Implement HubSpot API Service
🕒 Day 5 (Afternoon) – Day 6 (Morning – 6 hours)
Create file:
services/hubspot_api_service.py
Must implement:
Authentication using access tokens
get_deals() method with pagination
Rate limiting:
HubSpot limit: 150 requests / 10 seconds
Error handling for API failures
Credential validation method
Logging throughout service
📦 Task 3.3: Implement Data Source
🕒 Day 6 (Afternoon) – Day 7 (Morning – 6 hours)
Update file:
services/data_source.py
Must include:
DLT resource for deals
Proper primary key
Cursor-based pagination
Checkpoint support (every N pages)
Transform HubSpot → DB schema
Data type conversion:
dates
amounts
Add extraction metadata:
_extracted_at
_scan_id
tenant_id
Update extraction_service.py imports
🧪 Task 3.4: Test and Validate
🕒 Day 7 (Afternoon – 4 hours)
What you need to do:
Run Docker:
docker-compose up -d --build
Test health endpoint:
http://localhost:5200/health
Create test extraction request with token
Start scan and monitor
Verify:
all 5 deals extracted
Check database records
Test checkpointing (stop & resume)
Verify /docs/ endpoint
📦 Deliverables Checklist
🟢 Phase 1 Documentation
 Generated service structure using DLT Generator
 API integration doc updated (docs/api-integration.md)
 Database schema updated (docs/database-schema.md)
 API documentation updated (docs/api-documentation.md)
🟡 Phase 2 Data Setup
 HubSpot developer account created
 5 test deals created with IDs saved in test-results/
 Access token generated and NOT committed
🔵 Phase 3 Implementation
 .env.example updated
 hubspot_api_service.py implemented
 data_source.py implemented
 extraction service updated
 health check working
 successful extraction proven
 DB verification included
 API docs accessible
📘 Repository Quality Requirements
 README.md with setup instructions
 No secrets committed
 test-results folder included
 Clean code + comments
 Docker works properly
 All 5 deals extracted successfully
🎯 Success Criteria
DLT generator creates service structure
Docs templates exist and are editable
All 5 test deals extracted successfully
Data stored correctly in database
Checkpointing works
API responds properly
No auth or rate-limit issues
Service restarts without breaking
⚠️ Notes
Keep HubSpot access token secure (never commit)
Test small datasets first
Monitor rate limits carefully
Document any issues or deviations
🧮 Test Scoring System
Total: 100 Points
🟢 Phase 1 (20 Points)
API Integration Docs (7)
7: Complete
5: minor gaps
3: basic
1: incomplete
0: wrong/missing
Database Schema (7)
7: complete + indexes + multi-tenant
5: minor gaps
3: basic
1: incomplete
0: wrong
API Docs (6)
6: complete with examples
4: minor gaps
2: basic
0: missing
🟡 Phase 2 (20 Points)
Test Deals (10)
10: all 5 deals with variety
7: 4–5 deals
4: 3–4 deals
2: 1–2 deals
0: none
🔵 Phase 3 (55 Points)
Env Config (5)
5: complete
3: minor issues
1: incomplete
0: wrong
API Service (20)
20: full implementation
15: minor gaps
10: basic working
5: partial
0: failed
Data Source (20)
20: complete ETL + checkpointing
15: minor gaps
10: basic
5: partial
0: failed
🏁 Final Evaluation
90–100: Excellent (production ready)
75–89: Good
60–74: Satisfactory
40–59: Needs improvement
0–39: Unsatisfactory
🚨 Final Rule
Minimum passing score: 60
Automatic fail if:
0 deals extracted
Docker fails to run