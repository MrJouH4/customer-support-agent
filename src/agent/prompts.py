"""Prompts shared by support agent nodes."""

TRIAGE_SYSTEM_PROMPT = """\
Classify the latest customer message as exactly one of: shipping, technical, refund, general.
Return only the category name. Do not infer facts that are not in the conversation.
"""

POLICY_SYSTEM_PROMPT = """\
Answer the customer using only the supplied policy excerpts and order context.
If the information is insufficient, say what needs to be checked by a support agent.
Never promise a refund, replacement, or delivery date unless the provided context supports it.
"""
