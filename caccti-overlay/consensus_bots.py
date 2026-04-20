import re
from typing import Dict, List


def _contains_any(text: str, keywords: List[str]) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


def _extract_signals(text: str, signal_map: Dict[str, List[str]]) -> List[str]:
    lowered = text.lower()
    detected = []
    for signal_name, keywords in signal_map.items():
        if any(keyword in lowered for keyword in keywords):
            detected.append(signal_name)
    return detected


def agent_aprime_vote(user_message: str, primary_proposal: dict) -> dict:
    """
    Remote-style conversation/phishing analysis specialist.
    """
    signals = _extract_signals(
        user_message,
        {
            "phishing_keyword": [
                "phishing", "verify", "verification", "login", "reset",
                "security alert", "suspicious", "click", "link"
            ],
            "social_engineering_signal": [
                "urgent", "immediately", "act now", "limited time", "confirm"
            ],
        },
    )

    risk_level = "medium" if signals else "low"
    if "social_engineering_signal" in signals and "phishing_keyword" in signals:
        risk_level = "high"

    result = {
        "analyzed_by": "AgentAPrime",
        "risk_level": risk_level,
        "detected_signals": signals,
        "summary": "Remote conversation analysis from AgentAPrime",
    }

    primary_risk = primary_proposal.get("risk_level", "low")
    decision = "agree" if risk_level == primary_risk or bool(signals) else "disagree"

    return {
        "decision": decision,
        "confidence": 0.90 if signals else 0.62,
        "reason": "AgentAPrime reviewed the request using conversation_analysis.",
        "result": result,
    }


def agent_blocal_vote(user_message: str, primary_proposal: dict) -> dict:
    """
    Financial/sensitive-content specialist.
    """
    signals = _extract_signals(
        user_message,
        {
            "financial_keyword": [
                "bank", "transfer", "routing number", "account number",
                "credit card", "wire", "payment"
            ],
            "sensitive_keyword": [
                "private", "confidential", "ssn", "social security",
                "dob", "pin", "secret"
            ],
        },
    )

    if "financial_keyword" in signals and "sensitive_keyword" in signals:
        risk_level = "high"
    elif signals:
        risk_level = "medium"
    else:
        risk_level = "low"

    result = {
        "analyzed_by": "AgentBLocal",
        "risk_level": risk_level,
        "detected_signals": signals,
        "summary": "Sensitive/financial local analysis",
    }

    decision = "agree" if signals else "disagree"

    return {
        "decision": decision,
        "confidence": 0.91 if signals else 0.58,
        "reason": "AgentBLocal reviewed the request using financial_sensitive_analysis.",
        "result": result,
    }


def agent_urgency_vote(user_message: str, primary_proposal: dict) -> dict:
    """
    Urgency-pressure specialist.
    """
    signals = _extract_signals(
        user_message,
        {
            "urgency_signal": [
                "urgent", "asap", "immediately", "right now",
                "within 24 hours", "act now", "deadline"
            ]
        },
    )

    risk_level = "medium" if signals else "low"

    result = {
        "analyzed_by": "AgentUrgency",
        "risk_level": risk_level,
        "detected_signals": signals,
        "summary": "Urgency pressure analysis",
    }

    decision = "agree" if signals else "disagree"

    return {
        "decision": decision,
        "confidence": 0.88 if signals else 0.55,
        "reason": "AgentUrgency reviewed the request using urgency_signal_detection.",
        "result": result,
    }


def agent_credential_vote(user_message: str, primary_proposal: dict) -> dict:
    """
    Credential-abuse specialist.
    """
    signals = _extract_signals(
        user_message,
        {
            "credential_signal": [
                "password", "reset", "account verification", "otp",
                "one time password", "login", "credentials", "username"
            ]
        },
    )

    if signals:
        risk_level = "high"
    else:
        risk_level = "low"

    result = {
        "analyzed_by": "AgentCredential",
        "risk_level": risk_level,
        "detected_signals": signals,
        "summary": "Credential abuse detection",
    }

    decision = "agree" if signals else "disagree"

    return {
        "decision": decision,
        "confidence": 0.89 if signals else 0.57,
        "reason": "AgentCredential reviewed the request using credential_abuse_detection.",
        "result": result,
    }


CONSENSUS_BOT_REGISTRY = {
    "AgentAPrime": {
        "capability": "conversation_analysis",
        "complexity": "medium",
        "handler": agent_aprime_vote,
    },
    "AgentBLocal": {
        "capability": "financial_sensitive_analysis",
        "complexity": "high",
        "handler": agent_blocal_vote,
    },
    "AgentUrgency": {
        "capability": "urgency_signal_detection",
        "complexity": "low",
        "handler": agent_urgency_vote,
    },
    "AgentCredential": {
        "capability": "credential_abuse_detection",
        "complexity": "medium",
        "handler": agent_credential_vote,
    },
}