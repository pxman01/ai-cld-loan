import os
import streamlit as st
import requests
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
import uuid

load_dotenv()

API_URL = os.getenv("LOAN_API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Loan Application",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
    .info-box {
        background-color: #d1ecf1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #17a2b8;
    }
    </style>
""", unsafe_allow_html=True)

# Session state initialization
if "application_data" not in st.session_state:
    st.session_state.application_data = {}
if "current_stage" not in st.session_state:
    st.session_state.current_stage = "applicant_profile"
if "applicant_id" not in st.session_state:
    st.session_state.applicant_id = str(uuid.uuid4())
if "application_id" not in st.session_state:
    st.session_state.application_id = None

def validate_age(age: int) -> bool:
    """Validate age is between 18 and 120"""
    return 18 <= age <= 120

def validate_income(income: float) -> bool:
    """Validate income is positive"""
    return income > 0

def validate_credit_score(score: int) -> bool:
    """Validate credit score range"""
    return 300 <= score <= 850

def validate_loan_amount(amount: float) -> bool:
    """Validate loan amount is positive"""
    return amount > 0

def stage_applicant_profile():
    """Collect applicant profile information"""
    st.subheader("👤 Applicant Profile")

    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", min_value=18, max_value=120, value=30, key="age")
        income = st.number_input("Annual Income ($)", min_value=0.0, step=1000.0, key="income")

    with col2:
        employment_type = st.selectbox(
            "Employment Type",
            ["Full-time", "Part-time", "Self-employed", "Retired"],
            key="employment_type"
        )

    if st.button("✓ Continue", key="profile_continue"):
        errors = []

        if not validate_age(age):
            errors.append("Age must be between 18 and 120")
        if not validate_income(income):
            errors.append("Annual income must be greater than 0")

        if errors:
            st.error("\n".join(errors))
        else:
            st.session_state.application_data["applicant_profile"] = {
                "age": age,
                "income": income,
                "employment_type": employment_type
            }
            st.session_state.current_stage = "credit_info"
            st.rerun()

    return "applicant_profile"

def stage_credit_info():
    """Collect credit score information"""
    st.subheader("💳 Credit Information")

    credit_score = st.number_input(
        "Credit Score",
        min_value=300,
        max_value=850,
        value=650,
        key="credit_score"
    )

    if st.button("✓ Continue", key="credit_continue"):
        if not validate_credit_score(credit_score):
            st.error("Credit score must be between 300 and 850")
        else:
            st.session_state.application_data["credit_info"] = {
                "credit_score": credit_score
            }
            st.session_state.current_stage = "loan_details"
            st.rerun()

    return "credit_info"

def stage_loan_details():
    """Collect loan amount and tenure"""
    st.subheader("💳 Loan Details")

    col1, col2 = st.columns(2)

    with col1:
        loan_amount = st.number_input(
            "Loan Amount ($)",
            min_value=1000.0,
            step=10000.0,
            value=50000.0,
            key="loan_amount"
        )

    with col2:
        tenure_months = st.slider(
            "Loan Tenure (months)",
            min_value=6,
            max_value=360,
            step=6,
            value=60,
            key="tenure_months"
        )

    if st.button("✓ Continue", key="loan_continue"):
        if not validate_loan_amount(loan_amount):
            st.error("Loan amount must be greater than 0")
        else:
            st.session_state.application_data["loan_details"] = {
                "loan_amount": loan_amount,
                "tenure_months": tenure_months
            }
            st.session_state.current_stage = "liabilities"
            st.rerun()

    return "loan_details"

def stage_liabilities():
    """Collect existing liabilities"""
    st.subheader("💰 Existing Liabilities")

    col1, col2 = st.columns(2)

    with col1:
        existing_debts = st.number_input(
            "Existing Debts ($)",
            min_value=0.0,
            step=1000.0,
            key="existing_debts"
        )

    with col2:
        monthly_obligations = st.number_input(
            "Monthly Obligations ($)",
            min_value=0.0,
            step=100.0,
            key="monthly_obligations"
        )

    if st.button("✓ Continue", key="liabilities_continue"):
        st.session_state.application_data["liabilities"] = {
            "existing_debts": existing_debts,
            "monthly_obligations": monthly_obligations
        }
        st.session_state.current_stage = "location"
        st.rerun()

    return "liabilities"

def stage_location():
    """Collect location information"""
    st.subheader("📍 Location")

    col1, col2 = st.columns(2)

    with col1:
        city = st.text_input("City", key="city")

    with col2:
        state = st.selectbox(
            "State",
            [
                "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
                "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
                "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
                "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
                "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"
            ],
            key="state"
        )

    if st.button("✓ Continue", key="location_continue"):
        errors = []

        if not city:
            errors.append("City is required")

        if errors:
            st.error("\n".join(errors))
        else:
            st.session_state.application_data["location"] = {
                "city": city,
                "state": state
            }
            st.session_state.current_stage = "review"
            st.rerun()

    return "location"

def stage_review():
    """Review and submit application"""
    st.subheader("📝 Review Your Application")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Applicant ID**")
        st.code(st.session_state.applicant_id)

        st.write("**Applicant Profile**")
        ap = st.session_state.application_data.get("applicant_profile", {})
        st.text(f"Age: {ap.get('age')}")
        st.text(f"Income: ${ap.get('income'):,.2f}/year")
        st.text(f"Employment: {ap.get('employment_type')}")

        st.write("**Credit Score**")
        ci = st.session_state.application_data.get("credit_info", {})
        st.text(f"Score: {ci.get('credit_score')}")

    with col2:
        st.write("**Loan Details**")
        ld = st.session_state.application_data.get("loan_details", {})
        st.text(f"Amount: ${ld.get('loan_amount'):,.2f}")
        st.text(f"Tenure: {ld.get('tenure_months')} months")

        st.write("**Existing Liabilities**")
        lib = st.session_state.application_data.get("liabilities", {})
        st.text(f"Existing Debts: ${lib.get('existing_debts'):,.2f}")
        st.text(f"Monthly Obligations: ${lib.get('monthly_obligations'):,.2f}")

        st.write("**Location**")
        loc = st.session_state.application_data.get("location", {})
        st.text(f"{loc.get('city')}, {loc.get('state')}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📤 Submit Application", key="submit_app", use_container_width=True):
            st.session_state.current_stage = "processing"
            st.rerun()

    with col2:
        if st.button("⬅️ Go Back", key="go_back", use_container_width=True):
            st.session_state.current_stage = "location"
            st.rerun()

    return "review"

def stage_processing():
    """Process and submit application"""
    st.subheader("⏳ Processing Your Application")

    with st.spinner("Submitting your application..."):
        try:
            app_data = st.session_state.application_data.copy()
            app_data["applicant_id"] = st.session_state.applicant_id
            app_data["application_timestamp"] = datetime.now().isoformat()

            response = requests.post(
                f"{API_URL}/api/applications",
                json=app_data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            st.session_state.application_id = result["application_id"]
            st.session_state.current_stage = "result"
            st.rerun()

        except requests.exceptions.RequestException as e:
            st.error(f"Error submitting application: {str(e)}")
            st.session_state.current_stage = "review"
            st.rerun()

    return "processing"

def stage_result():
    """Display application result"""
    st.subheader("✅ Application Submitted Successfully!")

    app_id = st.session_state.application_id

    st.markdown(f"""
    <div class="success-box">
    Your application has been submitted for processing.

    **Application ID:** `{app_id}`

    Please save this ID for your records.
    </div>
    """, unsafe_allow_html=True)

    st.write("### Application Status")

    with st.spinner("Fetching application status..."):
        try:
            response = requests.get(
                f"{API_URL}/api/applications/{app_id}",
                timeout=10
            )
            response.raise_for_status()
            status = response.json()

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Status", status.get("status", "Unknown"))
            with col2:
                st.metric("Processing Stage", status.get("processing_stage", "Unknown"))
            with col3:
                if status.get("risk_score"):
                    st.metric("Risk Score", f"{status['risk_score']:.1f}")

            if status.get("recommendation"):
                st.write(f"**Recommendation:** {status['recommendation']}")

        except Exception as e:
            st.error(f"Error fetching status: {str(e)}")

    # Fetch detailed messages
    try:
        response = requests.get(
            f"{API_URL}/api/applications/{app_id}/details",
            timeout=10
        )
        response.raise_for_status()
        details = response.json()

        st.write("### Processing Details")

        if details.get("messages"):
            for msg in details["messages"]:
                with st.expander(f"Agent: {msg.get('agent', 'Unknown')}"):
                    st.write(msg.get("message", ""))

    except Exception as e:
        st.error(f"Error fetching details: {str(e)}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 New Application", use_container_width=True):
            st.session_state.conversation = []
            st.session_state.application_data = {}
            st.session_state.current_stage = "greeting"
            st.session_state.application_id = None
            st.rerun()

    with col2:
        if st.button("📋 Check Status Later", use_container_width=True):
            st.session_state.current_stage = "status_check"
            st.rerun()

    return "result"

def stage_status_check():
    """Check status of an existing application"""
    st.subheader("📋 Check Application Status")

    app_id = st.text_input("Enter your Application ID", key="status_app_id")

    if st.button("Search", use_container_width=True):
        if not app_id:
            st.error("Please enter an application ID")
        else:
            try:
                with st.spinner("Fetching status..."):
                    response = requests.get(
                        f"{API_URL}/api/applications/{app_id}",
                        timeout=10
                    )
                    response.raise_for_status()
                    status = response.json()

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Status", status.get("status", "Unknown"))
                    with col2:
                        st.metric("Stage", status.get("processing_stage", "Unknown"))
                    with col3:
                        if status.get("risk_score"):
                            st.metric("Risk Score", f"{status['risk_score']:.1f}")

                    if status.get("recommendation"):
                        st.write(f"**Recommendation:** {status['recommendation']}")

            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 404:
                    st.error("Application not found. Please check your application ID.")
                else:
                    st.error(f"Error: {e}")
            except Exception as e:
                st.error(f"Error fetching status: {str(e)}")

    return "status_check"

def main():
    """Main application flow"""
    st.title("💰 Loan Application")

    # Sidebar
    with st.sidebar:
        st.write("### Navigation")
        page = st.radio(
            "Choose action",
            ["New Application", "Check Status"],
            index=0 if st.session_state.current_stage in ["applicant_profile", "credit_info", "loan_details", "liabilities", "location", "review", "processing", "result"] else 1
        )

        if page == "Check Status":
            st.session_state.current_stage = "status_check"
        elif page == "New Application" and st.session_state.current_stage == "status_check":
            st.session_state.applicant_id = str(uuid.uuid4())
            st.session_state.application_data = {}
            st.session_state.current_stage = "applicant_profile"

        st.divider()
        st.write("### About This Application")
        st.info(
            "This is a loan application system powered by FastAPI, LangGraph, and Streamlit. "
            "All information is collected securely and processed through our AI-powered workflow orchestration."
        )

    # Route to appropriate stage
    if st.session_state.current_stage == "applicant_profile":
        stage_applicant_profile()
    elif st.session_state.current_stage == "credit_info":
        stage_credit_info()
    elif st.session_state.current_stage == "loan_details":
        stage_loan_details()
    elif st.session_state.current_stage == "liabilities":
        stage_liabilities()
    elif st.session_state.current_stage == "location":
        stage_location()
    elif st.session_state.current_stage == "review":
        stage_review()
    elif st.session_state.current_stage == "processing":
        stage_processing()
    elif st.session_state.current_stage == "result":
        stage_result()
    elif st.session_state.current_stage == "status_check":
        stage_status_check()

if __name__ == "__main__":
    main()
