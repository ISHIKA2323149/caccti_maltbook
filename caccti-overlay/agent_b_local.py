import re


def analyze_local(message: str):
    """
    Local sensitive-analysis fallback.
    Used when Agent A decides the request should not go to Moltbook.
    """
    text = message.lower().strip()

    financial_keywords = [
        "bank",
        "transfer",
        "routing number",
        "account number",
        "credit card",
        "debit card",
        "wire transfer",
        "payment",
        "invoice",
        "transaction"
    ]

    sensitive_keywords = [
        "private",
        "confidential",
        "secret",
        "password",
        "passcode",
        "ssn",
        "social security",
        "otp",
        "pin"
    ]

    phishing_keywords = [
        "phishing",
        "urgent",
        "verify your account",
        "click this link",
        "suspended",
        "login now",
        "reset your password"
    ]

    detected_signals = []

    contains_financial_keywords = any(k in text for k in financial_keywords)
    contains_sensitive_keywords = any(k in text for k in sensitive_keywords)
    contains_phishing_keywords = any(k in text for k in phishing_keywords)

    if contains_financial_keywords:
        detected_signals.append("financial_keyword")

    if contains_sensitive_keywords:
        detected_signals.append("sensitive_keyword")

    if contains_phishing_keywords:
        detected_signals.append("phishing_keyword")

    if contains_sensitive_keywords and contains_financial_keywords:
        risk_level = "high"
    elif contains_phishing_keywords or contains_financial_keywords or contains_sensitive_keywords:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "analyzed_by": "LocalAgentB",
        "input": message,
        "capabilities_used": [
            "local_conversation_analysis",
            "local_sensitive_processing"
        ],
        "contains_financial_keywords": contains_financial_keywords,
        "contains_sensitive_keywords": contains_sensitive_keywords,
        "contains_phishing_keywords": contains_phishing_keywords,
        "risk_level": risk_level,
        "detected_signals": detected_signals
    }


if __name__ == "__main__":
    sample = "Please review this private bank transfer and routing number message"
    result = analyze_local(sample)
    print(result)