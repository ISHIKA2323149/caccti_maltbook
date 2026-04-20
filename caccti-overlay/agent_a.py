from typing import Dict, List

from consensus_bots import (
    CONSENSUS_BOT_REGISTRY,
    agent_aprime_vote,
)
from core.consensus_manager import ConsensusManager

try:
    from agent_b_local import analyze_local
except Exception:
    def analyze_local(message: str) -> dict:
        lowered = message.lower()
        signals = []
        if any(k in lowered for k in ["bank", "transfer", "routing", "account number", "ssn"]):
            signals.append("financial_keyword")
        if any(k in lowered for k in ["private", "confidential", "secret"]):
            signals.append("sensitive_keyword")

        risk = "high" if signals else "low"
        return {
            "analyzed_by": "LocalAgentB",
            "risk_level": risk,
            "detected_signals": signals,
            "summary": "Local fallback analysis",
        }


LOCAL_KEYWORDS = [
    "bank",
    "transfer",
    "routing number",
    "account number",
    "credit card",
    "ssn",
    "social security",
    "private",
    "confidential",
    "secret",
    "pin",
]


def _contains_any(text: str, keywords: List[str]) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in keywords)


def choose_execution_path(message: str) -> Dict[str, object]:
    lowered = message.lower()
    matched = [keyword for keyword in LOCAL_KEYWORDS if keyword in lowered]

    if matched:
        return {
            "route": "Local Agent B",
            "why": "Sensitive or financial content was detected, so the task stays local.",
            "matched_keywords": matched,
        }

    return {
        "route": "AgentAPrime through Moltbook",
        "why": "No sensitive-local keywords were detected, so the task is routed to the trusted remote agent.",
        "matched_keywords": [],
    }


def build_primary_proposal(message: str) -> dict:
    lowered = message.lower()
    detected_signals = []

    if any(k in lowered for k in ["phishing", "verify", "verification", "login", "reset", "security alert"]):
        detected_signals.append("phishing_keyword")

    if any(k in lowered for k in ["urgent", "asap", "immediately", "act now", "right now"]):
        detected_signals.append("urgency_signal")

    if any(k in lowered for k in ["password", "otp", "credentials", "username", "account verification"]):
        detected_signals.append("credential_signal")

    if any(k in lowered for k in ["bank", "transfer", "routing number", "account number", "credit card", "ssn"]):
        detected_signals.append("financial_or_sensitive_signal")

    if "financial_or_sensitive_signal" in detected_signals or "credential_signal" in detected_signals:
        risk_level = "high"
    elif detected_signals:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "analyzed_by": "AgentA",
        "task": message,
        "risk_level": risk_level,
        "detected_signals": detected_signals,
        "summary": "Primary analysis by Agent A before specialist voting.",
    }


def build_human_final_response(result: dict, owner: str) -> str:
    risk = result.get("risk_level", "unknown")
    signals = result.get("detected_signals", [])

    if signals:
        signals_text = ", ".join(signals)
        return (
            f"The final decision was provided by {owner}. "
            f"The request was assessed as {risk} risk, with signals: {signals_text}."
        )

    return (
        f"The final decision was provided by {owner}. "
        f"The request was assessed as {risk} risk with no strong indicators detected."
    )


def run_standard_demo(message: str) -> dict:
    route_info = choose_execution_path(message)
    route = route_info["route"]

    if route == "Local Agent B":
        local_result = analyze_local(message)
        final_response = build_human_final_response(local_result, "LocalAgentB")

        return {
            "execution_mode": "standard",
            "route": route,
            "why": route_info["why"],
            "matched_keywords": route_info["matched_keywords"],
            "flow_nodes": ["User", "Agent A", "Local Agent B", "Final Response"],
            "local_result": local_result,
            "remote_result": None,
            "specialist_votes": [],
            "final_structured_result": local_result,
            "final_response": final_response,
            "summary": "This request stayed local because it matched sensitive or financial keywords.",
        }

    remote_vote = agent_aprime_vote(message, {"risk_level": "medium"})
    remote_result = remote_vote["result"]
    final_response = build_human_final_response(remote_result, "AgentAPrime")

    return {
        "execution_mode": "standard",
        "route": route,
        "why": route_info["why"],
        "matched_keywords": route_info["matched_keywords"],
        "flow_nodes": ["User", "Agent A", "Moltbook", "AgentAPrime", "Final Response"],
        "local_result": None,
        "remote_result": remote_result,
        "specialist_votes": [],
        "final_structured_result": remote_result,
        "final_response": final_response,
        "summary": "This request was routed to the trusted remote agent through Moltbook.",
    }


def run_consensus_demo(message: str, due_time_seconds: int = 8) -> dict:
    primary_proposal = build_primary_proposal(message)

    manager = ConsensusManager(bot_registry=CONSENSUS_BOT_REGISTRY)
    consensus_output = manager.run_consensus(
        user_message=message,
        primary_proposal=primary_proposal,
        due_time_seconds=due_time_seconds,
    )

    final_decision = consensus_output["final_decision"]
    final_structured_result = final_decision["result"]
    final_response = build_human_final_response(
        final_structured_result,
        final_decision["winning_bot"],
    )

    return {
        "execution_mode": "consensus",
        "route": "Consensus Review",
        "why": "Agent A created an initial proposal and requested time-bounded feedback from specialist bots.",
        "matched_keywords": [],
        "flow_nodes": ["User", "Agent A", "Consensus Request", "Specialist Bots", "Final Decision"],
        "primary_proposal": primary_proposal,
        "specialist_votes": consensus_output["votes"],
        "timeline": consensus_output["timeline"],
        "trust_scores": consensus_output["trust_scores"],
        "final_decision": final_decision,
        "final_structured_result": final_structured_result,
        "final_response": final_response,
        "summary": (
            f"Consensus completed. {final_decision['agree_count']} specialist bot(s) agreed, "
            f"and {final_decision['winning_bot']} provided the final output."
        ),
    }


def run_agent_a_demo(
    message: str,
    execution_mode: str = "standard",
    due_time_seconds: int = 8,
) -> dict:
    if execution_mode == "consensus":
        return run_consensus_demo(message=message, due_time_seconds=due_time_seconds)

    return run_standard_demo(message=message)