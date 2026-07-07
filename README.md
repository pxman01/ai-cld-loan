# Loan Application System

A comprehensive Python-based loan application platform with:
- **Streamlit Chatbot UI** for conversational loan application
- **FastAPI REST API** for application data validation and processing
- **LangGraph Orchestration Engine** for multi-agent workflow coordination

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Streamlit ChatBot Frontend (Port 8501)          │
│  - Conversational application form                       │
│  - Real-time validation                                  │
│  - Application tracking                                  │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP/REST
                     ▼
┌─────────────────────────────────────────────────────────┐
│        FastAPI Backend (Port 8000)                       │
│  - Application data validation                           │
│  - REST endpoints for submission & status check          │
│  - API documentation (Swagger)                           │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│    LangGraph Orchestration Engine                        │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Workflow Nodes:                                  │   │
│  │ 1. Validate - Input data validation              │   │
│  │ 2. Assess Credit - Credit worthiness evaluation  │   │
│  │ 3. Assess Risk - Overall risk determination      │   │
│  │ 4. Generate Recommendation - Final decision      │   │
│  │ 5. Finalize - Save application state             │   │
│  └──────────────────────────────────────────────────┘   │
│                        │                                  │
│                        ▼                                  │
│              Claude AI (GPT-4 Turbo)                      │
│         For intelligent assessment & analysis             │
└─────────────────────────────────────────────────────────┘
```

## Features

### Frontend (Streamlit)
- **Conversational Form**: Multi-step form collecting:
  - Personal Information (name, email, phone, SSN, DOB)
  - Employment Details (employer, job title, income, tenure)
  - Address Information (street, city, state, ZIP)
  - Loan Details (type, amount, purpose, term)
  - Financial Information (credit score, debts, expenses, assets)
- **Real-time Validation**: Client-side validation with clear error messages
- **Application Tracking**: Check status of submitted applications
- **Responsive Design**: Mobile-friendly interface

### Backend API (FastAPI)
- **POST /api/applications**: Submit new loan application
- **GET /api/applications/{id}**: Check application status
- **GET /api/applications/{id}/details**: Get full application details with agent messages
- **POST /api/validate**: Validate application data before submission
- **GET /api/loan-types**: Get available loan types
- **GET /api/employment-types**: Get available employment types
- **GET /health**: Health check endpoint
- **Auto-generated API docs**: Swagger UI at `/docs`

### Orchestration Engine (LangGraph)
Multi-stage workflow processing:

1. **Validation Stage**
   - Validates all input fields
   - Checks debt-to-income ratio
   - Verifies income-to-loan-amount ratio
   - Flags risky debt levels

2. **Credit Assessment**
   - Evaluates credit worthiness
   - Analyzes employment stability
   - Assesses financial position
   - Uses Claude AI for intelligent assessment

3. **Risk Assessment**
   - Determines overall risk level (LOW, MEDIUM, HIGH, CRITICAL)
   - Calculates risk score (0-100)
   - Identifies key risk factors
   - LLM-powered analysis

4. **Recommendation Generation**
   - Synthesizes all assessments
   - Generates final recommendation (APPROVE, CONDITIONAL_APPROVE, DENY)
   - Provides justification
   - LLM-based decision logic

5. **Finalization**
   - Saves application state
   - Completes workflow
   - Ready for further processing

## Installation

### Prerequisites
- Python 3.10+
- OpenAI API key (for Claude/GPT access)

### Setup Steps

1. **Clone and Navigate**
   ```bash
   cd loan-app
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Copy Environment Configuration**
   ```bash
   cp .env.example .env
   ```

4. **Update .env File**
   ```bash
   # Add your OpenAI API key
   OPENAI_API_KEY=your_actual_api_key_here
   ```

5. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Option 1: Using the Startup Script
```bash
chmod +x run.sh
./run.sh
```

### Option 2: Manual Startup

**Terminal 1 - Backend API**:
```bash
python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 - Frontend**:
```bash
streamlit run frontend/app.py --server.port 8501
```

## Usage

1. **Open Browser**
   - Frontend: http://localhost:8501
   - API Docs: http://localhost:8000/docs

2. **Submit Application**
   - Click "New Application"
   - Fill out the multi-step form
   - Submit and track your application

3. **Check Status**
   - Use your Application ID
   - Get real-time updates on processing stage

4. **API Integration**
   - Use REST endpoints for programmatic access
   - Full Swagger documentation available

## Project Structure

```
loan-app/
├── backend/
│   ├── __init__.py
│   ├── api.py                 # FastAPI application
│   ├── models.py              # Pydantic data models
│   └── orchestration.py       # LangGraph workflow engine
├── frontend/
│   └── app.py                 # Streamlit chatbot UI
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore
├── run.sh                    # Startup script
└── README.md                 # This file
```

## Data Models

### LoanApplicationRequest
Complete application data structure:
- **PersonalInfo**: Name, DOB, contact details, SSN
- **EmploymentInfo**: Employer, position, type, tenure, income
- **AddressInfo**: Street, city, state, ZIP
- **LoanDetails**: Type, amount, purpose, term
- **FinancialInfo**: Credit score, debts, expenses, assets

### ApplicationStatus
Workflow status tracking:
- Application ID (UUID)
- Current processing stage
- Risk score and level
- Final recommendation
- Timestamps

## API Examples

### Submit Application
```bash
curl -X POST "http://localhost:8000/api/applications" \
  -H "Content-Type: application/json" \
  -d '{
    "personal_info": {
      "first_name": "John",
      "last_name": "Doe",
      "date_of_birth": "1990-01-15",
      "email": "john@example.com",
      "phone": "+1-555-123-4567",
      "ssn": "123-45-6789"
    },
    "employment_info": {
      "employer_name": "Tech Corp",
      "job_title": "Software Engineer",
      "employment_type": "Full-time",
      "years_employed": 5.5,
      "annual_income": 150000
    },
    "address_info": {
      "street": "123 Main St",
      "city": "San Francisco",
      "state": "CA",
      "zip_code": "94102",
      "country": "USA"
    },
    "loan_details": {
      "loan_type": "Personal",
      "loan_amount": 50000,
      "loan_purpose": "Consolidate existing debts and fund home improvement projects",
      "desired_term_months": 60
    },
    "financial_info": {
      "credit_score": 750,
      "existing_debts": 25000,
      "monthly_expenses": 5000,
      "liquid_assets": 100000
    }
  }'
```

### Check Application Status
```bash
curl "http://localhost:8000/api/applications/{application_id}"
```

### Get Full Details
```bash
curl "http://localhost:8000/api/applications/{application_id}/details"
```

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `LOAN_API_URL`: Backend API URL (default: http://localhost:8000)
- `FASTAPI_HOST`: FastAPI bind address (default: 0.0.0.0)
- `FASTAPI_PORT`: FastAPI port (default: 8000)
- `STREAMLIT_SERVER_PORT`: Streamlit port (default: 8501)

## Validation Rules

### Personal Information
- SSN format: XXX-XX-XXXX
- Email: Standard email format
- Phone: 9-15 digits with optional +1 prefix
- DOB: YYYY-MM-DD format

### Financial Validation
- DTI Ratio > 43%: Warning issued
- Loan > 5× annual income: Warning issued
- Debt > 3× monthly income: Error raised

### Loan Details
- Loan amount: $1,000 - $10,000,000
- Term: 6 - 360 months (0.5 - 30 years)

## Extending the System

### Adding New Workflow Nodes
Edit `backend/orchestration.py`:
```python
def _new_assessment(self, state: ApplicationState) -> ApplicationState:
    # Your assessment logic
    return state

# Add to workflow in _build_workflow()
workflow.add_node("new_assessment", self._new_assessment)
```

### Customizing AI Assessments
Modify LLM prompts in orchestration.py assessment methods to change evaluation criteria.

### Adding More API Endpoints
Add new routes in `backend/api.py` for additional functionality.

## Troubleshooting

### Port Already in Use
```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Find and kill process on port 8501
lsof -ti:8501 | xargs kill -9
```

### OpenAI API Key Issues
- Verify `OPENAI_API_KEY` is set correctly in `.env`
- Check API key has necessary permissions
- Ensure sufficient credits on account

### Connection Errors
- Ensure backend is running before starting frontend
- Check firewall settings for port access
- Verify CORS configuration

## Performance Considerations

- Application processing typically takes 5-15 seconds
- LLM inference accounts for most processing time
- Database is in-memory; for production, use persistent storage
- Consider rate limiting for API endpoints

## Security Considerations

- Validate and sanitize all user inputs (already implemented)
- Use HTTPS in production
- Implement proper authentication/authorization
- Encrypt sensitive data (SSN, financial info)
- Add rate limiting and DDoS protection
- Implement audit logging
- Use environment variables for secrets

## Future Enhancements

- Database persistence (PostgreSQL/MongoDB)
- Email notifications
- Document upload support (income verification, bank statements)
- Real credit score integration
- Advanced fraud detection
- Multi-language support
- Mobile app
- Admin dashboard
- Integration with actual lending platforms

## License

MIT License

## Support

For issues or questions, please create an issue in the repository or contact the development team.
