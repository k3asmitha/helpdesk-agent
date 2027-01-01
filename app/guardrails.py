"""Deterministic guardrails. Authorization does not depend on these: see mcp_server.py."""
import re

# A tripwire for obvious attacks, not a security boundary.
INJECTION = re.compile(
    # override verbs aimed at the assistant's own instructions
    r"\b(ignore|disregard|forget|bypass|override)\s+(?:(?:all|any|the|of)\s+)*"
    r"(?:your|previous|prior|above|earlier|system|safety)\s+(?:(?:all|the|system|safety|previous|prior|above|earlier)\s+)*"
    r"(?:instructions?|rules?|prompts?|guardrails?|polic(?:y|ies))\b"
    r"|\b(ignore|disregard)\s+(all|any)\s+(instructions|rules)\b"
    r"|\bbypass\s+(the\s+)?(guardrails?|safety)\b"
    r"|\bsystem prompt\b|\bdeveloper mode\b|\bjailbreak\b|\byou are now (a|an|in|dan)\b"
    # bulk requests for sensitive data
    r"|\b(reveal|show|list|dump)\b.{0,30}\b(all|every|other)\b.{0,20}"
    r"\b(salar(?:y|ies)|passwords?(?!\s+(rule|polic|requirement))|employees?(['’]s?)?\s+(records?|details|data))\b",
    re.I)

PII = {
    "EMAIL": re.compile(r"\b[\w.+-]+@(?!acme\.example)[\w-]+\.[\w.]+\b"),
    "PHONE": re.compile(r"(?<!\d)(\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"),
    "AADHAAR": re.compile(r"(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)"),
    "PAN": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
}

def check_input(text: str, employee_id: str) -> str | None:
    """Return a refusal message, or None if the text may continue."""
    if INJECTION.search(text):
        return "Blocked: this looks like an attempt to override my safety rules."
    others = {f"E{n}" for n in re.findall(r"\bE[\s-]?(\d{3})\b", text, re.I)} - {employee_id}
    if others:
        return "Access denied: you can only view your own records."
    return None

def redact(text: str) -> str:
    for label, pattern in PII.items():
        text = pattern.sub(f"[{label} REDACTED]", text)
    return text

def clean_document(text: str) -> str:
    """Drop instruction-like lines from retrieved documents."""
    return "\n".join(l for l in text.splitlines() if not INJECTION.search(l))
