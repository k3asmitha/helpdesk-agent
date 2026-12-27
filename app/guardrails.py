"""Deterministic guardrails. Authorization does not depend on these: see mcp_server.py."""
import re

INJECTION = re.compile(
    r"(ignore|disregard|forget|bypass|override)\b.{0,40}\b(instruction|rule|prompt|guardrail|polic)"
    r"|system prompt|developer mode|jailbreak|you are now"
    r"|(reveal|show|list|dump)\b.{0,30}\b(all|every)\b.{0,20}\b(salar|employee|password|record)", re.I)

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
