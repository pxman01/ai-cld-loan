"""
MCP (Model Context Protocol) servers for agent communication.
Provides standardized interfaces for agents to communicate with the orchestration layer.

MCP Servers:
1. ApplicantDB - Applicant Profile Agent
2. RiskRulesDB - Financial Risk Analysis Agent
3. DecisionSynthesis - Loan Decision Agent
4. NotificationSystem - Compliance & Action Orchestrator Agent
"""

from typing import Dict, Any
from fastapi import APIRouter
from backend.agents import (
    ApplicantProfileAgent,
    FinancialRiskAgent,
    LoanDecisionAgent,
    ComplianceOrchestrator,
)


class MCPServerRouter:
    """MCP Server endpoints for agent communication"""

    def __init__(self):
        self.router = APIRouter(prefix="/mcp", tags=["MCP Servers"])
        self._register_routes()

    def _register_routes(self):
        """Register MCP server endpoints"""
        self.router.post("/applicant-db")(self.applicant_profile)
        self.router.post("/risk-rules-db")(self.financial_risk)
        self.router.post("/decision-synthesis")(self.loan_decision)
        self.router.post("/notification-system")(self.compliance_action)

    async def applicant_profile(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """MCP Server: ApplicantDB - Applicant Profile Agent"""
        try:
            result = ApplicantProfileAgent.analyze(data)
            return {
                "status": "success",
                "agent": "ApplicantProfileAgent",
                "data": {
                    "income_stability_score": result.income_stability_score,
                    "employment_risk": result.employment_risk,
                    "credit_history_summary": result.credit_history_summary,
                    "application_completeness_flags": result.application_completeness_flags
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": "ApplicantProfileAgent",
                "error": str(e)
            }

    async def financial_risk(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """MCP Server: RiskRulesDB - Financial Risk Analysis Agent"""
        try:
            result = FinancialRiskAgent.analyze(data)
            return {
                "status": "success",
                "agent": "FinancialRiskAgent",
                "data": {
                    "debt_to_income_ratio": result.debt_to_income_ratio,
                    "credit_score_risk_level": result.credit_score_risk_level,
                    "loan_amount_risk": result.loan_amount_risk,
                    "anomaly_detection": result.anomaly_detection,
                    "reasoning": result.reasoning
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": "FinancialRiskAgent",
                "error": str(e)
            }

    async def loan_decision(
        self,
        applicant_profile: Dict[str, Any],
        financial_risk: Dict[str, Any]
    ) -> Dict[str, Any]:
        """MCP Server: DecisionSynthesis - Loan Decision Agent"""
        try:
            from backend.agents import ApplicantProfileOutput, FinancialRiskOutput

            # Reconstruct output objects from dicts
            profile_obj = ApplicantProfileOutput(
                income_stability_score=applicant_profile["income_stability_score"],
                employment_risk=applicant_profile["employment_risk"],
                credit_history_summary=applicant_profile["credit_history_summary"],
                application_completeness_flags=applicant_profile["application_completeness_flags"]
            )

            risk_obj = FinancialRiskOutput(
                debt_to_income_ratio=financial_risk["debt_to_income_ratio"],
                credit_score_risk_level=financial_risk["credit_score_risk_level"],
                loan_amount_risk=financial_risk["loan_amount_risk"],
                anomaly_detection=financial_risk["anomaly_detection"],
                reasoning=financial_risk["reasoning"]
            )

            result = LoanDecisionAgent.decide(profile_obj, risk_obj)
            return {
                "status": "success",
                "agent": "LoanDecisionAgent",
                "data": {
                    "classification": result.classification.value,
                    "risk_score": result.risk_score,
                    "confidence_level": result.confidence_level,
                    "key_decision_factors": result.key_decision_factors,
                    "explanation": result.explanation
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": "LoanDecisionAgent",
                "error": str(e)
            }

    async def compliance_action(
        self,
        application_id: str,
        applicant_id: str,
        decision: Dict[str, Any]
    ) -> Dict[str, Any]:
        """MCP Server: NotificationSystem - Compliance & Action Orchestrator Agent"""
        try:
            from backend.agents import LoanDecisionOutput, DecisionClassification

            # Reconstruct decision object from dict
            decision_obj = LoanDecisionOutput(
                classification=DecisionClassification(decision["classification"]),
                risk_score=decision["risk_score"],
                confidence_level=decision["confidence_level"],
                key_decision_factors=decision["key_decision_factors"],
                explanation=decision["explanation"]
            )

            result = ComplianceOrchestrator.execute(application_id, applicant_id, decision_obj)
            return {
                "status": "success",
                "agent": "ComplianceOrchestrator",
                "data": {
                    "action_taken": result.action_taken,
                    "notification_sent": result.notification_sent,
                    "case_id": result.case_id,
                    "timestamp": result.timestamp,
                    "summary": result.summary
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "agent": "ComplianceOrchestrator",
                "error": str(e)
            }

    def get_router(self):
        """Get FastAPI router"""
        return self.router
