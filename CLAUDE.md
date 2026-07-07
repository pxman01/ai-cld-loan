# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Multi-Agent Loan Application Processing System** that implements a complete 5-layer architecture for intelligent loan decision-making. The system uses domain-specific agents coordinated through MCP (Model Context Protocol) servers.

**Technology Stack:**
- **Chatbot UI**: Streamlit (Python)
- **Microservices**: FastAPI (Python)
- **Orchestration Engine**: LangGraph, LangChain
- **MCP Framework**: FastMCP
- **Agent Implementation**: FastAPI-based agents
- **LLM**: Anthropic Claude (claude-opus-4-5-20251101-v1:0)
- **Agent SDK**: Anthropic Agent SDK

### Key Components

- **Frontend** (`frontend/app.py`): Streamlit chatbot UI collecting loan application data through a multi-stage form
- **Backend** (`backend/api.py`): FastAPI REST API that validates data and orchestrates workflow
- **Orchestration Engine** (`backend/orchestration.py`): LangGraph workflow with 5 processing stages using Claude AI for assessment and decision-making
- **Data Models** (`backend/models.py`): Pydantic models with strict validation for all application data

### Architecture

```
1. PRESENTATION LAYER
   Streamlit UI (Port 8501)
   └── 6-step form with Applicant ID & Timestamp
   
2. MICROSERVICE LAYER (Port 8000)
   ↓ HTTP/REST
   FastAPI Backend with MCP Server Endpoints
   ├── POST /mcp/applicant-db (ApplicantDB)
   ├── POST /mcp/risk-rules-db (RiskRulesDB)
   ├── POST /mcp/decision-synthesis (DecisionSynthesis)
   └── POST /mcp/notification-system (NotificationSystem)

3. ORCHESTRATION LAYER
   LangGraph Workflow Engine (4-Stage Pipeline)
   ├→ Stage 1: Analyze Applicant Profile
   ├→ Stage 2: Analyze Financial Risk
   ├→ Stage 3: Make Loan Decision
   ├→ Stage 4: Execute Compliance
   └→ Finalization Stage

4. AGENT LAYER (Domain-Specific Agents)
   
   Agent 1: Applicant Profile Agent
   └── MCP Server: ApplicantDB
   └── Output: Income Stability Score, Employment Risk, Credit History, Completeness Flags
   
   Agent 2: Financial Risk Analysis Agent
   └── MCP Server: RiskRulesDB
   └── Output: DTI Ratio, Credit Score Risk Level, Loan Amount Risk, Anomaly Detection, Reasoning
   
   Agent 3: Loan Decision Agent
   └── MCP Server: DecisionSynthesis
   └── Output: Classification (Approve/Reject/Review), Risk Score, Confidence Level, Decision Factors
   
   Agent 4: Compliance & Action Orchestrator Agent
   └── MCP Server: NotificationSystem
   └── Output: Action Taken, Notification Status, Case ID, Timestamp, Summary

5. COMMUNICATION LAYER
   MCP (Model Context Protocol) Framework
   └── Standardized JSON request/response for agent communication
   └── Decoupled architecture - agents are replaceable and scalable
```

## Development Setup

### Initial Setup
```bash
# Create virtual environment and install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy and configure environment variables
cp .env.example .env
# Add your OPENAI_API_KEY to .env
```

### Running the Application
```bash
# Option 1: Use the startup script (runs both services)
chmod +x run.sh
./run.sh

# Option 2: Manual startup in separate terminals
# Terminal 1 - Backend
source venv/bin/activate
python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend
source venv/bin/activate
streamlit run frontend/app.py --server.port 8501
```

### Common Commands
- **Run tests**: `pytest tests/`
- **Run specific test**: `pytest tests/test_api.py::TestModels::test_valid_application`
- **Check health**: `curl http://localhost:8000/health`
- **View API docs**: Open `http://localhost:8000/docs` (Swagger UI)

## Code Structure

### Backend Data Flow

1. **Request Submission** (`api.py:submit_application`) → Creates unique application ID
2. **Orchestration Engine** (`orchestration.py:process_application`) → Invokes LangGraph workflow
3. **Workflow Processing** → 5 sequential nodes, each calling domain-specific agents via MCP
4. **Agent Processing** → Agents in `agents.py` perform domain-specific analysis
5. **MCP Communication** → `mcp_servers.py` provides standardized request/response endpoints
6. **State Storage** → Saves ApplicationState in `self.applications` dict (in-memory)

### Key Files and Responsibilities

| File | Purpose |
|------|---------|
| `backend/models.py` | Pydantic models with validation for all input fields |
| `backend/api.py` | FastAPI routes; includes MCP server router for agent endpoints |
| `backend/agents.py` | Domain-specific agents: Validation, Credit Assessment, Risk Assessment, Recommendation |
| `backend/mcp_servers.py` | MCP server endpoints for standardized agent communication |
| `backend/orchestration.py` | LangGraph workflow; 5 nodes orchestrating agent calls through MCP |
| `frontend/app.py` | Streamlit UI; 6-step form collecting simplified loan application data |
| `tests/test_api.py` | Model validation tests |

### Data Models

- **LoanApplicationRequest** - Complete application with nested models: PersonalInfo, EmploymentInfo, AddressInfo, LoanDetails, FinancialInfo
- **ApplicationStatus** - Tracks application state: ID, status, created_at, updated_at, risk_score, recommendation, processing_stage
- **ValidationResult** - Lists errors and warnings from financial ratio checks
- **AssessmentResult** - LLM output: risk_level, risk_score, recommendation, factors

### Validation Rules

- **DTI Ratio** > 43% triggers warning
- **Loan Amount** > 5× annual income triggers warning
- **Existing Debts** > 3× monthly income raises error
- **Field Formats**: Email regex, phone (9-15 digits), SSN (XXX-XX-XXXX), ZIP (5 or 5+4), DOB (YYYY-MM-DD)

## Important Details

### Agent Layer - 4 Domain-Specific Agents

#### **Agent 1: Applicant Profile Agent**
- **MCP Server**: ApplicantDB
- **Responsibility**: Analyzes applicant profile including income, employment, credit history
- **Outputs**:
  - `income_stability_score` (0-100): Score based on income level and employment type
  - `employment_risk` (Low/Medium/High): Risk classification based on employment type
  - `credit_history_summary`: Text summary of credit profile
  - `application_completeness_flags`: List of flags for missing/concerning data
- **Implementation**: `backend/agents.py:ApplicantProfileAgent.analyze()`

#### **Agent 2: Financial Risk Analysis Agent**
- **MCP Server**: RiskRulesDB
- **Responsibility**: Analyzes financial metrics and identifies anomalies
- **Outputs**:
  - `debt_to_income_ratio`: Calculated DTI including new loan payment
  - `credit_score_risk_level` (Low/Medium/High/Critical): Risk based on credit score
  - `loan_amount_risk` (Low/Medium/High): Risk based on loan-to-income ratio
  - `anomaly_detection`: List of detected financial anomalies
  - `reasoning`: Detailed reasoning for financial assessment
- **Implementation**: `backend/agents.py:FinancialRiskAgent.analyze()`

#### **Agent 3: Loan Decision Agent**
- **MCP Server**: DecisionSynthesis
- **Responsibility**: Synthesizes all assessments to make final lending decision
- **Outputs**:
  - `classification` (APPROVE/REJECT/REVIEW): Final decision
  - `risk_score` (0-100): Overall risk score
  - `confidence_level` (0-100): Confidence in decision
  - `key_decision_factors`: List of factors influencing decision
  - `explanation`: Textual explanation of decision
- **Implementation**: `backend/agents.py:LoanDecisionAgent.decide()`

#### **Agent 4: Compliance & Action Orchestrator Agent**
- **MCP Server**: NotificationSystem
- **Responsibility**: Executes compliance checks and initiates notifications
- **Outputs**:
  - `action_taken`: Description of action (Approve/Review/Reject)
  - `notification_sent`: Boolean flag for notification status
  - `case_id`: Unique case identifier (CASE-{APPLICANT_ID}-{RANDOM})
  - `timestamp`: ISO timestamp of action
  - `summary`: Brief summary of action taken
- **Implementation**: `backend/agents.py:ComplianceOrchestrator.execute()`

### MCP Communication Layer

- **Protocol**: Model Context Protocol (MCP) via FastAPI endpoints
- **MCP Servers**:
  - `/mcp/applicant-db` → ApplicantDB (Agent 1)
  - `/mcp/risk-rules-db` → RiskRulesDB (Agent 2)
  - `/mcp/decision-synthesis` → DecisionSynthesis (Agent 3)
  - `/mcp/notification-system` → NotificationSystem (Agent 4)
- **Format**: Standardized JSON request/response
- **Benefits**: Decoupled architecture, scalable, replaceable agents

### LLM Integration

- **Model**: `claude-opus-4-5-20251101-v1:0` (available for advanced scenarios)
- **API Key**: Required in `.env` as `ANTHROPIC_API_KEY`
- **Current Usage**: Agents use rule-based logic for deterministic, explainable decisions
- **Optional**: LLM can be invoked via Claude API for advanced reasoning/explanations

### State Management

- **Frontend**: Streamlit session_state tracks `application_data` (form fields), `current_stage` (form navigation), `application_id` (submitted app)
- **Backend**: In-memory dict `orchestration_engine.applications[app_id]` stores full ApplicationState
- **Note**: State is ephemeral; survives only while services run. For production, integrate persistent database

### Error Handling

- Validation errors caught at frontend (form validation) and backend (Pydantic model validation + manual checks in `/validate` endpoint)
- API errors return HTTPException with status codes (400 for bad data, 404 for missing apps, 500 for server errors)
- LLM errors (timeout, API key missing) propagate as 503 Service Unavailable

## Testing

- **Model Tests**: `tests/test_api.py::TestModels` validates Pydantic model constraints (email, SSN, DOB, loan amounts)
- **API Tests**: Commented out in test_api.py; uncomment and run with `pytest tests/test_api.py::TestAPI` once app integration is ready
- **Manual Verification**: Use example_request.json as curl payload to test full flow

## Common Development Tasks

### Add a New Workflow Node

1. Define node function in `backend/orchestration.py` (signature: `def _node_name(self, state: ApplicationState) -> ApplicationState`)
2. Update state (e.g., `state["status"].processing_stage = "node_name"`)
3. Add to workflow in `_build_workflow()`: `workflow.add_node("node_name", self._node_name)`
4. Add edge from previous node: `workflow.add_edge("prev_node", "node_name")`

### Change LLM Model

Update line 24 in `orchestration.py`: `self.llm = ChatOpenAI(api_key=openai_api_key, model="your_model_name")`

### Add New Validation Rule

Add logic to `_validate_application()` in orchestration.py or `/api/validate` endpoint in api.py, then append to `errors` or `warnings` list.

### Extend Frontend Form

Add new `stage_xyz()` function in `frontend/app.py`, add fields to `application_data` dict, update stage routing in `main()`.

## Performance and Limitations

- **Processing Time**: 5-15 seconds per application (LLM calls are slowest)
- **Concurrency**: Single orchestration_engine instance; no async LLM calls
- **Storage**: In-memory only; all applications lost on service restart
- **Rate Limiting**: Not implemented; consider adding for production

## Security Notes

- **Sensitive Data**: SSN and financial info are validated but not encrypted at rest
- **CORS**: Currently allows all origins (`allow_origins=["*"]`); restrict in production
- **API Key**: OPENAI_API_KEY stored in .env; never commit to version control
- **Input Validation**: All user inputs validated by Pydantic regex or manual checks; sanitization handled by FastAPI/Pydantic

## Environment Variables

- `OPENAI_API_KEY` - Required; OpenAI API key for LLM calls
- `LOAN_API_URL` - Backend URL (default: http://localhost:8000)
- `FASTAPI_HOST` - FastAPI bind address (default: 0.0.0.0)
- `FASTAPI_PORT` - FastAPI port (default: 8000)
- `STREAMLIT_SERVER_PORT` - Streamlit port (default: 8501)

## Troubleshooting

- **Port 8000/8501 in use**: `lsof -ti:8000 | xargs kill -9` (repeat for 8501)
- **ANTHROPIC_API_KEY error**: Verify .env file exists and contains valid Claude API key
- **Connection refused**: Ensure backend is running before starting frontend
- **Module not found**: Verify venv is activated: `source venv/bin/activate`
- **Agent failures**: Check agent implementation in `backend/agents.py` for logic errors

## Future Enhancements

- Database persistence (PostgreSQL/MongoDB)
- Async LLM calls for faster processing
- Document upload support (income verification, bank statements)
- Email notifications
- Advanced fraud detection
- Real credit score integration
- Multi-language support
- Admin dashboard
