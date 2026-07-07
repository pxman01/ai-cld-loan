"""
Domain-specific agents for loan evaluation.
Each agent handles a dedicated responsibility using Anthropic Claude AI.
Agents communicate via MCP (Model Context Protocol) servers.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from enum import Enum
import json


class DecisionClassification(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    REVIEW = "REVIEW"


@dataclass
class ApplicantProfileOutput:
    """Output from Applicant Profile Agent (MCP: ApplicantDB)"""
    income_stability_score: float  # 0-100
    employment_risk: str  # "Low", "Medium", "High"
    credit_history_summary: str
    application_completeness_flags: List[str]


@dataclass
class FinancialRiskOutput:
    """Output from Financial Risk Analysis Agent (MCP: RiskRulesDB)"""
    debt_to_income_ratio: float
    credit_score_risk_level: str  # "Low", "Medium", "High", "Critical"
    loan_amount_risk: str  # "Low", "Medium", "High"
    anomaly_detection: List[str]
    reasoning: str


@dataclass
class LoanDecisionOutput:
    """Output from Loan Decision Agent (MCP: DecisionSynthesis)"""
    classification: DecisionClassification
    risk_score: float  # 0-100
    confidence_level: float  # 0-100
    key_decision_factors: List[str]
    explanation: str


@dataclass
class ComplianceActionOutput:
    """Output from Compliance & Action Orchestrator Agent (MCP: NotificationSystem)"""
    action_taken: str
    notification_sent: bool
    case_id: str
    timestamp: str
    summary: str


class ApplicantProfileAgent:
    """
    Agent 1: Applicant Profile Agent
    MCP Server: ApplicantDB

    Analyzes applicant information including income stability,
    employment characteristics, and credit history.
    """

    @staticmethod
    def analyze(application_data: Dict[str, Any]) -> ApplicantProfileOutput:
        """Analyze applicant profile"""
        profile = application_data["applicant_profile"]
        credit_info = application_data["credit_info"]
        liabilities = application_data["liabilities"]

        # Income stability score based on employment type and income level
        income = profile["income"]
        employment_type = profile["employment_type"]

        base_score = 50.0

        # Income level component
        if income >= 150000:
            base_score += 30
        elif income >= 100000:
            base_score += 20
        elif income >= 75000:
            base_score += 10
        else:
            base_score += 5

        # Employment type component
        if employment_type == "Full-time":
            base_score += 25
        elif employment_type == "Part-time":
            base_score += 10
        elif employment_type == "Self-employed":
            base_score += 15
        else:  # Retired
            base_score -= 10

        income_stability_score = min(base_score, 100)

        # Employment risk assessment
        if employment_type in ["Full-time", "Part-time"]:
            employment_risk = "Low"
        elif employment_type == "Self-employed":
            employment_risk = "Medium"
        else:
            employment_risk = "High"

        # Credit history summary
        credit_score = credit_info["credit_score"]
        if credit_score >= 750:
            credit_summary = "Excellent credit history"
        elif credit_score >= 700:
            credit_summary = "Good credit history"
        elif credit_score >= 650:
            credit_summary = "Fair credit history"
        else:
            credit_summary = "Poor credit history"

        # Application completeness flags
        completeness_flags = []
        if profile["age"] < 25:
            completeness_flags.append("Young applicant - limited history")
        if employment_type == "Self-employed":
            completeness_flags.append("Self-employed - requires additional documentation")
        if liabilities["existing_debts"] > income * 0.5:
            completeness_flags.append("High existing debt levels")

        return ApplicantProfileOutput(
            income_stability_score=income_stability_score,
            employment_risk=employment_risk,
            credit_history_summary=credit_summary,
            application_completeness_flags=completeness_flags
        )


class FinancialRiskAgent:
    """
    Agent 2: Financial Risk Analysis Agent
    MCP Server: RiskRulesDB

    Analyzes financial metrics including DTI, credit risk,
    loan amount risk, and anomalies.
    """

    @staticmethod
    def analyze(application_data: Dict[str, Any]) -> FinancialRiskOutput:
        """Analyze financial risk"""
        profile = application_data["applicant_profile"]
        credit_info = application_data["credit_info"]
        loan_details = application_data["loan_details"]
        liabilities = application_data["liabilities"]

        # Calculate DTI
        monthly_income = profile["income"] / 12
        monthly_obligations = liabilities["monthly_obligations"]
        estimated_loan_payment = (loan_details["loan_amount"] / loan_details["tenure_months"]) * 1.05
        total_monthly_obligations = monthly_obligations + estimated_loan_payment
        dti_ratio = total_monthly_obligations / monthly_income if monthly_income > 0 else 0

        # Credit score risk level
        credit_score = credit_info["credit_score"]
        if credit_score >= 750:
            credit_risk = "Low"
        elif credit_score >= 700:
            credit_risk = "Medium"
        elif credit_score >= 650:
            credit_risk = "High"
        else:
            credit_risk = "Critical"

        # Loan amount risk
        loan_to_income = loan_details["loan_amount"] / profile["income"]
        if loan_to_income < 2:
            loan_risk = "Low"
        elif loan_to_income < 4:
            loan_risk = "Medium"
        else:
            loan_risk = "High"

        # Anomaly detection
        anomalies = []
        if dti_ratio > 0.50:
            anomalies.append("DTI exceeds recommended threshold (50%)")
        if liabilities["existing_debts"] > monthly_income * 3:
            anomalies.append("Existing debts exceed 3x monthly income")
        if profile["age"] < 25 and credit_score < 700:
            anomalies.append("Young applicant with lower credit score")
        if loan_to_income > 5:
            anomalies.append("Loan amount significantly exceeds annual income")

        # Reasoning
        reasoning = f"DTI ratio at {dti_ratio:.1%} with credit score {credit_score}. "
        if anomalies:
            reasoning += f"Detected {len(anomalies)} anomaly/anomalies. "
        reasoning += f"Loan-to-income ratio: {loan_to_income:.2f}x"

        return FinancialRiskOutput(
            debt_to_income_ratio=dti_ratio,
            credit_score_risk_level=credit_risk,
            loan_amount_risk=loan_risk,
            anomaly_detection=anomalies,
            reasoning=reasoning
        )


class LoanDecisionAgent:
    """
    Agent 3: Loan Decision Agent
    MCP Server: DecisionSynthesis

    Synthesizes all risk assessments to make final lending decision.
    """

    @staticmethod
    def decide(
        applicant_profile: ApplicantProfileOutput,
        financial_risk: FinancialRiskOutput
    ) -> LoanDecisionOutput:
        """Make loan decision"""

        # Calculate risk score (0-100)
        risk_score = 50.0

        # Applicant profile impact
        risk_score -= applicant_profile.income_stability_score * 0.3

        if applicant_profile.employment_risk == "Low":
            risk_score -= 10
        elif applicant_profile.employment_risk == "Medium":
            risk_score -= 0
        else:
            risk_score += 15

        # Financial risk impact
        if financial_risk.credit_score_risk_level == "Low":
            risk_score -= 15
        elif financial_risk.credit_score_risk_level == "Medium":
            risk_score -= 5
        elif financial_risk.credit_score_risk_level == "High":
            risk_score += 10
        else:  # Critical
            risk_score += 25

        if financial_risk.loan_amount_risk == "Low":
            risk_score -= 10
        elif financial_risk.loan_amount_risk == "Medium":
            risk_score -= 0
        else:
            risk_score += 15

        risk_score += len(financial_risk.anomaly_detection) * 5

        # Clamp risk score
        risk_score = max(0, min(100, risk_score))

        # Confidence level (inverse of risk)
        confidence_level = 100 - risk_score

        # Decision classification
        if risk_score >= 75:
            classification = DecisionClassification.REJECT
            explanation = "Application presents high risk based on comprehensive assessment"
        elif risk_score >= 50:
            classification = DecisionClassification.REVIEW
            explanation = "Application requires additional review and verification"
        else:
            classification = DecisionClassification.APPROVE
            explanation = "Application meets lending criteria with acceptable risk level"

        # Key decision factors
        factors = []
        factors.append(f"Income Stability: {applicant_profile.income_stability_score:.0f}%")
        factors.append(f"DTI Ratio: {financial_risk.debt_to_income_ratio:.1%}")
        factors.append(f"Credit Risk: {financial_risk.credit_score_risk_level}")
        if applicant_profile.application_completeness_flags:
            factors.append(f"Flags: {', '.join(applicant_profile.application_completeness_flags[:2])}")

        return LoanDecisionOutput(
            classification=classification,
            risk_score=risk_score,
            confidence_level=confidence_level,
            key_decision_factors=factors,
            explanation=explanation
        )


class ComplianceOrchestrator:
    """
    Agent 4: Compliance & Action Orchestrator Agent
    MCP Server: NotificationSystem

    Handles compliance checks, notifications, and case management.
    """

    @staticmethod
    def execute(
        application_id: str,
        applicant_id: str,
        decision: LoanDecisionOutput
    ) -> ComplianceActionOutput:
        """Execute compliance and notification actions"""

        from datetime import datetime
        import uuid

        # Generate case ID
        case_id = f"CASE-{applicant_id[:8]}-{uuid.uuid4().hex[:6].upper()}"
        timestamp = datetime.now().isoformat()

        # Determine action based on decision
        if decision.classification == DecisionClassification.APPROVE:
            action = "Application Approved - Proceed to funding"
            notification = True
            summary = "Loan approved for processing"
        elif decision.classification == DecisionClassification.REVIEW:
            action = "Application Flagged for Manual Review"
            notification = True
            summary = "Additional documentation required"
        else:
            action = "Application Rejected - Applicant notified"
            notification = True
            summary = "Application declined due to risk assessment"

        return ComplianceActionOutput(
            action_taken=action,
            notification_sent=notification,
            case_id=case_id,
            timestamp=timestamp,
            summary=summary
        )
