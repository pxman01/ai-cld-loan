import pytest
import uuid
from datetime import datetime
from fastapi.testclient import TestClient
from backend.models import (
    ApplicantProfile,
    CreditInfo,
    LoanDetails,
    Liabilities,
    Location,
    LoanApplicationRequest
)

# Note: Update this import path based on your project structure
# from backend.api import app

# client = TestClient(app)

def create_valid_application():
    """Create a valid test application"""
    return LoanApplicationRequest(
        applicant_id=str(uuid.uuid4()),
        applicant_profile=ApplicantProfile(
            age=35,
            income=150000,
            employment_type="Full-time"
        ),
        credit_info=CreditInfo(credit_score=750),
        loan_details=LoanDetails(
            loan_amount=50000,
            tenure_months=60
        ),
        liabilities=Liabilities(
            existing_debts=25000,
            monthly_obligations=5000
        ),
        location=Location(city="San Francisco", state="CA"),
        application_timestamp=datetime.now().isoformat()
    )

class TestModels:
    """Test data models and validation"""

    def test_valid_application(self):
        """Test creating a valid application"""
        app = create_valid_application()
        assert app.applicant_profile.age == 35
        assert app.loan_details.loan_amount == 50000

    def test_invalid_age(self):
        """Test invalid age validation"""
        with pytest.raises(ValueError):
            ApplicantProfile(
                age=17,
                income=150000,
                employment_type="Full-time"
            )

    def test_negative_income(self):
        """Test negative income validation"""
        with pytest.raises(ValueError):
            ApplicantProfile(
                age=35,
                income=-50000,
                employment_type="Full-time"
            )

    def test_invalid_credit_score(self):
        """Test invalid credit score"""
        with pytest.raises(ValueError):
            CreditInfo(credit_score=200)

    def test_negative_loan_amount(self):
        """Test negative loan amount validation"""
        with pytest.raises(ValueError):
            LoanDetails(
                loan_amount=-50000,
                tenure_months=60
            )

    def test_loan_amount_exceeds_limit(self):
        """Test loan amount exceeds maximum"""
        with pytest.raises(ValueError):
            LoanDetails(
                loan_amount=15000000,
                tenure_months=60
            )

    def test_invalid_location(self):
        """Test invalid location"""
        with pytest.raises(ValueError):
            Location(city="", state="CA")

# Uncomment when FastAPI app is available
# class TestAPI:
#     """Test API endpoints"""
#
#     def test_health_check(self):
#         """Test health check endpoint"""
#         response = client.get("/health")
#         assert response.status_code == 200
#         assert response.json()["status"] == "healthy"
#
#     def test_submit_application(self):
#         """Test application submission"""
#         app_data = create_valid_application()
#         response = client.post(
#             "/api/applications",
#             json=app_data.dict()
#         )
#         assert response.status_code == 200
#         result = response.json()
#         assert "application_id" in result
#         assert result["status"] == "processing"
