# Technology Knowledge Transfer (KT) - Beginner's Guide

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Technology Stack Explained](#technology-stack-explained)
3. [Core Technologies Deep Dive](#core-technologies-deep-dive)
4. [How Everything Works Together](#how-everything-works-together)
5. [Setup & Configuration Guide](#setup--configuration-guide)
6. [Common Tasks & Troubleshooting](#common-tasks--troubleshooting)

---

## Architecture Overview

### What is This System?

This is a **Loan Application Processing System** that uses **Artificial Intelligence** and **multiple specialized agents** to automatically evaluate and approve/reject loan applications.

Think of it like this:
- **Without AI**: A human loan officer would read your application and make a decision
- **With Our System**: Multiple AI "specialists" read your application, each checking different aspects, then make a collective decision

### 5-Layer Architecture

```
┌─────────────────────────────────────────┐
│  Layer 1: PRESENTATION (Frontend)       │ ← User sees this
│  - Streamlit Chatbot UI                 │
│  - 6-step loan application form         │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│  Layer 2: MICROSERVICES (Backend)       │ ← Receives requests
│  - FastAPI REST API                     │
│  - Handles user requests                │
│  - Returns decisions                    │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│  Layer 3: ORCHESTRATION (Workflow)      │ ← Coordinates agents
│  - LangGraph State Machine              │
│  - Manages 4-stage pipeline             │
│  - Tracks application state             │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│  Layer 4: AGENTS (Intelligence)         │ ← Makes decisions
│  - 4 specialized agents                 │
│  - Each evaluates one aspect            │
│  - Rule-based deterministic logic       │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│  Layer 5: COMMUNICATION (Protocol)      │ ← Standardized messages
│  - MCP (Model Context Protocol)         │
│  - JSON request/response format         │
│  - Agent-to-orchestrator communication  │
└─────────────────────────────────────────┘
```

---

## Technology Stack Explained

### Frontend: **Streamlit**

**What is it?**
A Python library that lets you build interactive web applications with minimal code.

**Why Streamlit?**
- Written entirely in Python (no JavaScript needed)
- Perfect for data applications
- Hot reload (changes appear instantly)
- Built-in widgets (buttons, forms, text input)

**How it works:**
```
User fills form → Streamlit detects changes → Sends data to backend → Displays result
```

**Example:**
```python
import streamlit as st

# This creates a text input
name = st.text_input("Enter your name:")

# This creates a button
if st.button("Submit"):
    st.write(f"Hello {name}!")
```

**Files Location**: `frontend/app.py`

---

### Backend: **FastAPI**

**What is it?**
A modern Python web framework for building REST APIs (web services that respond to HTTP requests).

**Why FastAPI?**
- High performance (one of the fastest Python frameworks)
- Automatic data validation using Pydantic
- Built-in API documentation (Swagger UI)
- Easy to test
- Modern Python features (async/await)

**How it works:**
```
1. Frontend sends HTTP request to backend
2. FastAPI receives the request
3. Validates the data
4. Calls business logic
5. Returns response as JSON
```

**Example:**
```python
from fastapi import FastAPI

app = FastAPI()

@app.post("/api/submit-loan")  # Endpoint definition
async def submit_loan(data: LoanData):
    # Process the loan
    result = process_loan(data)
    return result
```

**Files Location**: `backend/api.py`

**Key Endpoints:**
- `POST /api/applications` - Submit loan application
- `GET /api/applications/{id}` - Get application status
- `GET /docs` - View API documentation

---

### Orchestration: **LangGraph**

**What is it?**
A library for building multi-step workflows with explicit state management.

**Why LangGraph?**
- Manages complex workflows with multiple steps
- Each step can depend on previous steps
- Tracks state throughout the process
- Easy to visualize the workflow

**How it works:**
```
State (ApplicationData)
  ↓
Step 1: Analyze Profile → Update State
  ↓
Step 2: Analyze Risk → Update State
  ↓
Step 3: Make Decision → Update State
  ↓
Step 4: Execute Compliance → Update State
  ↓
Final State (Result)
```

**Key Concept - State:**
Think of state as a "file folder" that gets passed between steps. Each step reads the folder, adds information, and passes it to the next step.

```python
class ApplicationState(TypedDict):
    application_id: str
    request: LoanApplicationRequest
    validation_data: dict
    credit_data: dict
    risk_data: dict
    recommendation_data: dict
    status: ApplicationStatus
    messages: list
```

**Files Location**: `backend/orchestration.py`

---

### Communication: **MCP (Model Context Protocol)**

**What is it?**
A standardized protocol for communication between components.

**Why MCP?**
- Standardized communication format
- Easy to add new agents
- Each agent is independent
- Easy to test individual agents

**How it works:**
```
Agent sends:
{
  "status": "success",
  "agent": "ApplicantProfileAgent",
  "data": { ... results ... }
}

Orchestrator receives and processes the response
```

**MCP Servers in Our System:**
1. `/mcp/applicant-db` - Applicant Profile Agent
2. `/mcp/risk-rules-db` - Financial Risk Agent
3. `/mcp/decision-synthesis` - Loan Decision Agent
4. `/mcp/notification-system` - Compliance Agent

**Files Location**: `backend/mcp_servers.py`

---

### LLM Integration: **Anthropic Claude**

**What is it?**
An advanced AI language model that can understand text and generate intelligent responses.

**Why Claude?**
- State-of-the-art reasoning capabilities
- Can handle complex financial analysis
- Multiple model sizes (Haiku for speed, Opus for accuracy)
- Good for generating explanations

**How it's used in our system:**
```
Optional: When agents need advanced reasoning
- Generate detailed explanations
- Answer complex edge cases
- Provide natural language justifications
```

**Model Used**: `claude-opus-4-5-20251101-v1:0`

**Note**: Our current implementation uses rule-based logic (no LLM calls). Claude API is available for future enhancement.

**Files Location**: `backend/orchestration.py` (optional usage)

---

### Data Validation: **Pydantic**

**What is it?**
A Python library that validates data using type hints.

**Why Pydantic?**
- Automatically validates incoming data
- Converts types (string "123" → int 123)
- Provides error messages
- Works perfectly with FastAPI

**How it works:**
```python
from pydantic import BaseModel, Field

class ApplicantProfile(BaseModel):
    age: int = Field(..., ge=18, le=120)  # Must be 18-120
    income: float = Field(..., gt=0)      # Must be > 0
    employment_type: str                  # Must be a string

# Validation happens automatically
profile = ApplicantProfile(age=25, income=50000, employment_type="Full-time")
# ✅ Valid

profile = ApplicantProfile(age=15, income=50000, employment_type="Full-time")
# ❌ Error: age must be >= 18
```

**Files Location**: `backend/models.py`

---

## Core Technologies Deep Dive

### 4-Agent Architecture

#### **Agent 1: Applicant Profile Agent**

**Purpose**: Analyze applicant's background and stability

**What it checks:**
- Income level and stability
- Employment type and risk
- Credit history
- Application completeness

**Input:**
```json
{
  "applicant_profile": {
    "age": 35,
    "income": 150000,
    "employment_type": "Full-time"
  },
  "credit_info": {
    "credit_score": 750
  }
}
```

**Output:**
```json
{
  "income_stability_score": 100,
  "employment_risk": "Low",
  "credit_history_summary": "Excellent credit history",
  "application_completeness_flags": []
}
```

**Decision Logic:**
```
Score = 50 (base)
+ Income component (0-30 points based on income level)
+ Employment component (0-25 points based on employment type)
+ Debt component (0-30 points based on debt ratio)
= Final Score (0-100)
```

**File**: `backend/agents.py:ApplicantProfileAgent`

---

#### **Agent 2: Financial Risk Analysis Agent**

**Purpose**: Analyze financial metrics and detect anomalies

**What it checks:**
- Debt-to-Income (DTI) ratio
- Credit score risk level
- Loan amount risk
- Financial anomalies

**Key Calculations:**

1. **DTI Ratio** (how much debt relative to income)
```
DTI = (Existing Debts + Estimated New Loan Payment) / Monthly Income
- < 20%: Low risk
- 20-43%: Medium risk
- > 43%: High risk (warning)
```

2. **Credit Risk**
```
Score >= 750: Low risk
Score >= 700: Medium risk
Score >= 650: High risk
Score < 650: Critical risk
```

3. **Loan-to-Income Ratio**
```
< 2x income: Low risk
2-4x income: Medium risk
> 4x income: High risk
```

**Anomaly Detection Examples:**
- DTI exceeds 50%
- Existing debts > 3x monthly income
- Young applicant (< 25) with low credit score
- Loan amount significantly exceeds annual income

**File**: `backend/agents.py:FinancialRiskAgent`

---

#### **Agent 3: Loan Decision Agent**

**Purpose**: Synthesize all data and make final lending decision

**Decision Logic:**
```
Risk Score = 50 (base)
- (Income Stability Score × 0.3)
- (Employment Risk Points: Low -10, High +15)
- (Credit Risk Points)
- (Loan Risk Points)
+ (Anomaly Count × 5)

Final Decision:
- Risk Score < 50: APPROVE
- Risk Score 50-75: REVIEW
- Risk Score >= 75: REJECT
```

**Output:**
```json
{
  "classification": "APPROVE",
  "risk_score": 35,
  "confidence_level": 92,
  "key_decision_factors": [
    "Income Stability: 100%",
    "DTI Ratio: 45%",
    "Credit Risk: Low"
  ],
  "explanation": "Application meets lending criteria..."
}
```

**File**: `backend/agents.py:LoanDecisionAgent`

---

#### **Agent 4: Compliance & Action Orchestrator**

**Purpose**: Execute compliance checks and create audit trail

**Responsibilities:**
- Log the decision
- Generate case ID for tracking
- Send notifications
- Create audit record

**Output:**
```json
{
  "action_taken": "Application Approved - Proceed to funding",
  "notification_sent": true,
  "case_id": "CASE-test-001-A47DB4",
  "timestamp": "2026-07-07T11:01:40",
  "summary": "Loan approved for processing"
}
```

**File**: `backend/agents.py:ComplianceOrchestrator`

---

## How Everything Works Together

### Complete Workflow Example

```
1. USER INTERACTION
   └─ User fills 6-step form in Streamlit UI
   └─ Clicks "Submit Application"
   
2. DATA TRANSMISSION
   └─ Streamlit sends data to FastAPI via HTTP POST
   └─ Endpoint: /api/applications
   
3. VALIDATION
   └─ FastAPI validates data using Pydantic
   └─ Ensures all fields are correct type and within ranges
   └─ Returns error if invalid
   
4. ORCHESTRATION STARTS
   └─ LangGraph workflow begins
   └─ Creates ApplicationState (folder of data)
   
5. STAGE 1: PROFILE ANALYSIS
   └─ Passes data to ApplicantProfileAgent
   └─ Agent analyzes income, employment, credit
   └─ Updates ApplicationState with profile_data
   └─ Adds message to audit trail
   
6. STAGE 2: FINANCIAL RISK
   └─ Passes data to FinancialRiskAgent
   └─ Agent calculates DTI, detects anomalies
   └─ Updates ApplicationState with risk_data
   └─ Adds message to audit trail
   
7. STAGE 3: DECISION
   └─ Passes data to LoanDecisionAgent
   └─ Agent synthesizes profile + risk
   └─ Makes final decision (APPROVE/REJECT/REVIEW)
   └─ Updates ApplicationState with decision
   └─ Adds message to audit trail
   
8. STAGE 4: COMPLIANCE
   └─ Passes decision to ComplianceOrchestrator
   └─ Generates case ID
   └─ Records action
   └─ Sends notification
   └─ Updates ApplicationState
   
9. FINALIZATION
   └─ LangGraph saves ApplicationState in memory
   └─ Returns ApplicationStatus to FastAPI
   
10. RESPONSE TO USER
    └─ FastAPI returns result as JSON
    └─ Streamlit receives and displays result
    └─ User sees: APPROVED, with risk score and details
```

### Data Flow Diagram

```
Streamlit UI
    │
    │ HTTP POST /api/applications
    ↓
FastAPI Backend
    │
    │ Validate data (Pydantic)
    ↓
LangGraph Workflow
    │
    ├─→ ApplicantProfileAgent ──→ /mcp/applicant-db
    │   (Income, Employment, Credit)
    │
    ├─→ FinancialRiskAgent ──→ /mcp/risk-rules-db
    │   (DTI, Credit Risk, Anomalies)
    │
    ├─→ LoanDecisionAgent ──→ /mcp/decision-synthesis
    │   (Synthesize & Decide)
    │
    ├─→ ComplianceOrchestrator ──→ /mcp/notification-system
    │   (Log, Case ID, Notification)
    │
    └─→ Finalize & Save
    │
    ↓
FastAPI Response
    │
    │ JSON: {application_id, status, decision, risk_score}
    ↓
Streamlit UI (Display Result)
```

---

## Setup & Configuration Guide

### Prerequisites

**System Requirements:**
- Linux/Mac/Windows
- Python 3.10+
- Internet connection
- ~500MB disk space

**Required Accounts:**
- GitHub (for version control)
- Anthropic (for Claude API - optional)

### Step-by-Step Installation

#### 1. Clone the Repository

```bash
git clone https://github.com/pxman01/ai-cld-loan.git
cd ai-cld-loan
```

#### 2. Create Virtual Environment

```bash
# Create isolated Python environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

Why? Virtual environments isolate project dependencies from system Python.

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

What's installed:
- `fastapi` - Backend web framework
- `streamlit` - Frontend UI
- `langgraph` - Workflow orchestration
- `langchain` - LLM framework
- `pydantic` - Data validation
- `uvicorn` - ASGI server
- `anthropic` - Claude API client

#### 4. Configure Environment

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk_ant_...
nano .env
```

Environment variables:
- `ANTHROPIC_API_KEY` - For Claude API (optional, for future use)
- `LOAN_API_URL` - Backend URL (http://localhost:8000)
- `FASTAPI_HOST` - Where to run API (0.0.0.0)
- `FASTAPI_PORT` - API port (8000)
- `STREAMLIT_SERVER_PORT` - Streamlit port (8501)

#### 5. Run the Application

**Option 1: Using startup script**
```bash
chmod +x run.sh
./run.sh
```

**Option 2: Manual startup**

Terminal 1 (Backend):
```bash
source venv/bin/activate
python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 2 (Frontend):
```bash
source venv/bin/activate
streamlit run frontend/app.py --server.port 8501
```

#### 6. Access the Application

- **Frontend UI**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

---

## Common Tasks & Troubleshooting

### Task 1: Submit a Test Loan Application

**Using the Web UI:**
1. Go to http://localhost:8501
2. Fill out the 6-step form
3. Click "Submit Application"
4. View results

**Using API (Postman/curl):**
```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "test-001",
    "applicant_profile": {"age": 35, "income": 150000, "employment_type": "Full-time"},
    "credit_info": {"credit_score": 750},
    "loan_details": {"loan_amount": 50000, "tenure_months": 60},
    "liabilities": {"existing_debts": 25000, "monthly_obligations": 5000},
    "location": {"city": "San Francisco", "state": "CA"},
    "application_timestamp": "2026-07-07T11:01:40"
  }'
```

### Task 2: View Application Status

```bash
curl http://localhost:8000/api/applications/{application_id}
```

### Task 3: Get Detailed Application Report

```bash
curl http://localhost:8000/api/applications/{application_id}/details
```

---

### Troubleshooting Guide

#### Problem: "Port 8000 already in use"

**Solution:**
```bash
# Find process using port 8000
lsof -ti:8000

# Kill the process
kill -9 <PID>

# Or use different port
python -m uvicorn backend.api:app --port 8001
```

---

#### Problem: "Module not found" error

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Check Python version (should be 3.10+)
python --version
```

---

#### Problem: "ANTHROPIC_API_KEY not set"

**Solution:**
```bash
# Edit .env file
nano .env

# Add your API key (optional for current setup)
ANTHROPIC_API_KEY=sk_ant_...

# Or set as environment variable
export ANTHROPIC_API_KEY=sk_ant_...
```

---

#### Problem: Application returns "Service Unavailable"

**Solution:**
1. Check if backend is running: `ps aux | grep uvicorn`
2. Check logs: tail -100 /tmp/backend.log
3. Restart services:
```bash
# Kill all services
pkill -f uvicorn
pkill -f streamlit

# Restart
source venv/bin/activate
./run.sh
```

---

#### Problem: Loan application not processing

**Solution:**
1. Check API logs for errors
2. Verify all required fields are provided
3. Check if agents are running without errors
4. View detailed logs in `/tmp/backend.log`

---

## Key Concepts Summary

| Concept | What is it? | Why? |
|---------|-----------|------|
| **Agent** | Specialized AI component | Separates concerns, easier to maintain |
| **MCP** | Communication protocol | Standardized, decoupled architecture |
| **State** | Data folder passed between steps | Ensures data continuity |
| **Validation** | Data type/range checking | Prevents invalid data |
| **DTI Ratio** | Debt vs Income | Key lending metric |
| **Risk Score** | Overall risk assessment (0-100) | Determines decision |
| **Case ID** | Unique application identifier | Tracking & audit trail |

---

## Next Steps for Learning

1. **Understand the form fields**: What each field means for lending
2. **Study the agents**: How each agent makes decisions
3. **Run test cases**: Try different applicant profiles
4. **Read the code**: Look at agent implementation details
5. **Modify rules**: Adjust lending criteria in agent code
6. **Add LLM integration**: Enhance with Claude AI for explanations

---

## Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Streamlit Docs**: https://docs.streamlit.io/
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **Pydantic Docs**: https://docs.pydantic.dev/
- **Anthropic Claude**: https://www.anthropic.com/claude

