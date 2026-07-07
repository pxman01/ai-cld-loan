import os
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from backend.models import (
    LoanApplicationRequest,
    ApplicationStatus,
    ValidationResult
)
from backend.orchestration import OrchestrationEngine
from backend.mcp_servers import MCPServerRouter

load_dotenv()

# Global orchestration engine
orchestration_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global orchestration_engine
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY environment variable not set")
    orchestration_engine = OrchestrationEngine(api_key)
    yield
    # Cleanup on shutdown
    orchestration_engine = None

app = FastAPI(
    title="Loan Application API",
    description="REST API for loan application processing with LangGraph orchestration",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register MCP Server endpoints
mcp_router = MCPServerRouter()
app.include_router(mcp_router.get_router())

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "loan-application-api"}

@app.post("/api/applications", response_model=ApplicationStatus)
async def submit_application(
    request: LoanApplicationRequest,
    background_tasks: BackgroundTasks
) -> ApplicationStatus:
    """
    Submit a new loan application for processing.

    The application will be processed asynchronously through the LangGraph workflow:
    1. Validation stage - validates all input data
    2. Credit assessment - evaluates credit worthiness
    3. Risk assessment - determines risk level
    4. Recommendation generation - produces final recommendation
    """
    try:
        if not orchestration_engine:
            raise HTTPException(
                status_code=503,
                detail="Orchestration engine not initialized"
            )

        # Process application through orchestration engine
        status = orchestration_engine.process_application(request)

        return status

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error processing application: {str(e)}"
        )

@app.get("/api/applications/{application_id}", response_model=ApplicationStatus)
async def get_application_status(application_id: str) -> ApplicationStatus:
    """Get the current status of a loan application"""
    try:
        if not orchestration_engine:
            raise HTTPException(status_code=503, detail="Service unavailable")

        status = orchestration_engine.get_application_status(application_id)

        if not status:
            raise HTTPException(
                status_code=404,
                detail=f"Application {application_id} not found"
            )

        return status

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving application: {str(e)}"
        )

@app.get("/api/applications/{application_id}/details")
async def get_application_details(application_id: str):
    """Get full details of a loan application including workflow messages"""
    try:
        if not orchestration_engine:
            raise HTTPException(status_code=503, detail="Service unavailable")

        details = orchestration_engine.get_application_details(application_id)

        if not details:
            raise HTTPException(
                status_code=404,
                detail=f"Application {application_id} not found"
            )

        return {
            "application_id": application_id,
            "status": details["status"].dict(),
            "assessment": details["assessment_result"].dict(),
            "validation": details["validation_result"].dict(),
            "messages": details["messages"]
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving details: {str(e)}"
        )

@app.post("/api/validate", response_model=ValidationResult)
async def validate_application(request: LoanApplicationRequest) -> ValidationResult:
    """
    Validate application data without processing it.
    Useful for frontend validation before submission.
    """
    try:
        if not orchestration_engine:
            raise HTTPException(status_code=503, detail="Service unavailable")

        errors = []
        warnings = []

        # Check debt-to-income ratio
        monthly_income = request.applicant_profile.income / 12
        dti_ratio = request.liabilities.monthly_obligations / monthly_income if monthly_income > 0 else 0
        if dti_ratio > 0.43:
            warnings.append(f"Debt-to-income ratio is high: {dti_ratio:.2%}")

        # Check income-to-loan-amount ratio
        if request.loan_details.loan_amount > request.applicant_profile.income * 5:
            warnings.append("Loan amount is significantly higher than annual income")

        # Check existing debts
        if request.liabilities.existing_debts > monthly_income * 3:
            errors.append("Existing debts are too high relative to income")

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings
        )

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Validation error: {str(e)}"
        )

@app.get("/api/loan-types")
async def get_loan_types():
    """Get available loan types"""
    return {
        "loan_types": ["Personal", "Home", "Auto", "Student"]
    }

@app.get("/api/employment-types")
async def get_employment_types():
    """Get available employment types"""
    return {
        "employment_types": ["Full-time", "Part-time", "Self-employed", "Retired"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        port=int(os.getenv("FASTAPI_PORT", 8000))
    )
