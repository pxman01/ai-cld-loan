import json
import uuid
from datetime import datetime
from typing import TypedDict, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from backend.models import (
    LoanApplicationRequest,
    ValidationResult,
    AssessmentResult,
    ApplicationStatus
)
from backend.agents import (
    ApplicantProfileAgent,
    FinancialRiskAgent,
    LoanDecisionAgent,
    ComplianceOrchestrator,
)

class ApplicationState(TypedDict):
    application_id: str
    applicant_id: str
    request: LoanApplicationRequest
    validation_result: ValidationResult
    assessment_result: AssessmentResult
    status: ApplicationStatus
    messages: list
    validation_data: Dict[str, Any]
    credit_data: Dict[str, Any]
    risk_data: Dict[str, Any]
    recommendation_data: Dict[str, Any]

class OrchestrationEngine:
    def __init__(self, api_key: str):
        self.llm = ChatAnthropic(model="global.anthropic.claude-haiku-4-5-20251001-v1:0")
        self.workflow = self._build_workflow()
        self.applications = {}

    def _build_workflow(self):
        workflow = StateGraph(ApplicationState)

        workflow.add_node("analyze_profile", self._analyze_applicant_profile)
        workflow.add_node("analyze_financial_risk", self._analyze_financial_risk)
        workflow.add_node("make_decision", self._make_loan_decision)
        workflow.add_node("execute_compliance", self._execute_compliance)
        workflow.add_node("finalize", self._finalize_application)

        workflow.add_edge("analyze_profile", "analyze_financial_risk")
        workflow.add_edge("analyze_financial_risk", "make_decision")
        workflow.add_edge("make_decision", "execute_compliance")
        workflow.add_edge("execute_compliance", "finalize")
        workflow.add_edge("finalize", END)

        workflow.set_entry_point("analyze_profile")
        return workflow.compile()

    def _analyze_applicant_profile(self, state: ApplicationState) -> ApplicationState:
        """Agent 1: Applicant Profile Agent - Analyzes applicant information via MCP: ApplicantDB"""
        request = state["request"]

        # Convert request to dict for agent processing
        app_data = {
            "applicant_profile": {
                "age": request.applicant_profile.age,
                "income": request.applicant_profile.income,
                "employment_type": request.applicant_profile.employment_type
            },
            "credit_info": {
                "credit_score": request.credit_info.credit_score
            },
            "loan_details": {
                "loan_amount": request.loan_details.loan_amount,
                "tenure_months": request.loan_details.tenure_months
            },
            "liabilities": {
                "existing_debts": request.liabilities.existing_debts,
                "monthly_obligations": request.liabilities.monthly_obligations
            },
            "location": {
                "city": request.location.city,
                "state": request.location.state
            }
        }

        # Call Applicant Profile Agent via MCP: ApplicantDB
        profile_analysis = ApplicantProfileAgent.analyze(app_data)

        state["validation_data"] = {
            "income_stability_score": profile_analysis.income_stability_score,
            "employment_risk": profile_analysis.employment_risk,
            "credit_history_summary": profile_analysis.credit_history_summary,
            "completeness_flags": profile_analysis.application_completeness_flags
        }

        state["messages"].append({
            "agent": "applicant_profile_agent",
            "mcp_server": "ApplicantDB",
            "message": f"Income Stability: {profile_analysis.income_stability_score:.0f}%. Employment Risk: {profile_analysis.employment_risk}. {profile_analysis.credit_history_summary}."
        })
        state["status"].processing_stage = "profile_analyzed"
        return state

    def _analyze_financial_risk(self, state: ApplicationState) -> ApplicationState:
        """Agent 2: Financial Risk Analysis Agent - Analyzes financial metrics via MCP: RiskRulesDB"""
        request = state["request"]

        # Convert request to dict for agent processing
        app_data = {
            "applicant_profile": {
                "age": request.applicant_profile.age,
                "income": request.applicant_profile.income,
                "employment_type": request.applicant_profile.employment_type
            },
            "credit_info": {
                "credit_score": request.credit_info.credit_score
            },
            "loan_details": {
                "loan_amount": request.loan_details.loan_amount,
                "tenure_months": request.loan_details.tenure_months
            },
            "liabilities": {
                "existing_debts": request.liabilities.existing_debts,
                "monthly_obligations": request.liabilities.monthly_obligations
            }
        }

        # Call Financial Risk Analysis Agent via MCP: RiskRulesDB
        risk_analysis = FinancialRiskAgent.analyze(app_data)

        state["credit_data"] = {
            "debt_to_income_ratio": risk_analysis.debt_to_income_ratio,
            "credit_score_risk_level": risk_analysis.credit_score_risk_level,
            "loan_amount_risk": risk_analysis.loan_amount_risk,
            "anomaly_detection": risk_analysis.anomaly_detection,
            "reasoning": risk_analysis.reasoning
        }

        state["messages"].append({
            "agent": "financial_risk_agent",
            "mcp_server": "RiskRulesDB",
            "message": f"DTI: {risk_analysis.debt_to_income_ratio:.1%} | Credit Risk: {risk_analysis.credit_score_risk_level} | Loan Risk: {risk_analysis.loan_amount_risk} | Anomalies: {len(risk_analysis.anomaly_detection)}"
        })
        state["status"].processing_stage = "financial_risk_analyzed"
        return state

    def _make_loan_decision(self, state: ApplicationState) -> ApplicationState:
        """Agent 3: Loan Decision Agent - Makes decision via MCP: DecisionSynthesis"""
        from backend.agents import ApplicantProfileOutput, FinancialRiskOutput

        # Reconstruct output objects from validation_data and credit_data
        profile_obj = ApplicantProfileOutput(
            income_stability_score=state["validation_data"]["income_stability_score"],
            employment_risk=state["validation_data"]["employment_risk"],
            credit_history_summary=state["validation_data"]["credit_history_summary"],
            application_completeness_flags=state["validation_data"]["completeness_flags"]
        )

        risk_obj = FinancialRiskOutput(
            debt_to_income_ratio=state["credit_data"]["debt_to_income_ratio"],
            credit_score_risk_level=state["credit_data"]["credit_score_risk_level"],
            loan_amount_risk=state["credit_data"]["loan_amount_risk"],
            anomaly_detection=state["credit_data"]["anomaly_detection"],
            reasoning=state["credit_data"]["reasoning"]
        )

        # Call Loan Decision Agent via MCP: DecisionSynthesis
        decision = LoanDecisionAgent.decide(profile_obj, risk_obj)

        state["risk_data"] = {
            "classification": decision.classification.value,
            "risk_score": decision.risk_score,
            "confidence_level": decision.confidence_level,
            "key_decision_factors": decision.key_decision_factors,
            "explanation": decision.explanation
        }

        state["assessment_result"] = AssessmentResult(
            application_id=state["application_id"],
            risk_level=decision.classification.value,
            risk_score=decision.risk_score,
            recommendation=decision.classification.value,
            factors=decision.key_decision_factors
        )
        state["status"].risk_score = decision.risk_score
        state["status"].recommendation = decision.classification.value

        state["messages"].append({
            "agent": "loan_decision_agent",
            "mcp_server": "DecisionSynthesis",
            "message": f"Decision: {decision.classification.value} (Confidence: {decision.confidence_level:.0f}%). Risk Score: {decision.risk_score:.0f}/100. {decision.explanation}"
        })
        state["status"].processing_stage = "decision_made"
        return state

    def _execute_compliance(self, state: ApplicationState) -> ApplicationState:
        """Agent 4: Compliance & Action Orchestrator - Executes compliance via MCP: NotificationSystem"""
        from backend.agents import LoanDecisionOutput, DecisionClassification

        # Reconstruct decision object from risk_data
        decision_obj = LoanDecisionOutput(
            classification=DecisionClassification(state["risk_data"]["classification"]),
            risk_score=state["risk_data"]["risk_score"],
            confidence_level=state["risk_data"]["confidence_level"],
            key_decision_factors=state["risk_data"]["key_decision_factors"],
            explanation=state["risk_data"]["explanation"]
        )

        # Call Compliance & Action Orchestrator via MCP: NotificationSystem
        compliance = ComplianceOrchestrator.execute(
            state["application_id"],
            state["applicant_id"],
            decision_obj
        )

        state["recommendation_data"] = {
            "action_taken": compliance.action_taken,
            "notification_sent": compliance.notification_sent,
            "case_id": compliance.case_id,
            "timestamp": compliance.timestamp,
            "summary": compliance.summary
        }

        state["messages"].append({
            "agent": "compliance_orchestrator",
            "mcp_server": "NotificationSystem",
            "message": f"Action: {compliance.action_taken} | Case ID: {compliance.case_id} | Notification: {'Sent' if compliance.notification_sent else 'Not sent'}"
        })
        state["status"].processing_stage = "compliance_executed"
        return state

    def _finalize_application(self, state: ApplicationState) -> ApplicationState:
        """Finalize the application"""
        state["status"].updated_at = datetime.now()
        state["status"].processing_stage = "completed"
        self.applications[state["application_id"]] = state
        state["messages"].append({
            "agent": "system",
            "message": f"Application {state['application_id']} processing completed"
        })
        return state

    def process_application(self, request: LoanApplicationRequest) -> ApplicationStatus:
        """Process a loan application through the workflow"""
        application_id = str(uuid.uuid4())

        initial_state = ApplicationState(
            application_id=application_id,
            applicant_id=request.applicant_id,
            request=request,
            validation_result=ValidationResult(is_valid=True),
            assessment_result=AssessmentResult(
                application_id=application_id,
                risk_level="",
                risk_score=0,
                recommendation="",
                factors=[]
            ),
            status=ApplicationStatus(
                application_id=application_id,
                applicant_id=request.applicant_id,
                status="processing",
                created_at=datetime.now(),
                updated_at=datetime.now(),
                processing_stage="initiated"
            ),
            messages=[],
            validation_data={},
            credit_data={},
            risk_data={},
            recommendation_data={}
        )

        final_state = self.workflow.invoke(initial_state)

        return final_state["status"]

    def get_application_status(self, application_id: str) -> ApplicationStatus:
        """Get the status of an application"""
        if application_id in self.applications:
            return self.applications[application_id]["status"]
        return None

    def get_application_details(self, application_id: str):
        """Get full details of an application"""
        if application_id in self.applications:
            return self.applications[application_id]
        return None
