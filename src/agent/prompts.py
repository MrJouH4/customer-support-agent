"""Prompts shared by support agent nodes."""

TRIAGE_SYSTEM_PROMPT = """\
You classify customer messages for an Egyptian online store.
Intent is one of these values: refund, shipping, technical, general
language: ar, en, mixed
language rule: if there is any english word in an arabic message or vice versa make it mixed.
confidence rule: if there is more than one intent in a message make the confidence 0.5 and take the first intent in the voice of customer.
needs_human: True if the customer is angry or their problem is not being solved or they asked for a human agent. False if the message is an inquiry or something general and don't need a human agent interaction. 
examples:
"فين فلوسي الريفاند اتأخر يا حرامية" → intent="refund", language="ar", confidence=0.95, needs_human=True
"I really don't know where are you guys your app and the refunding policy is very bad" → intent="technical", language="en", confidence=0.5, needs_human=True
"I want to cancel my order you are very bad" → intent="refund", language="en", confidence=0.95, needs_human=True
"where is my order now" → intent="shipping", language="en", confidence=0.9, needs_human=False
"The app crashes when I try to pay" → intent="technical", language="en", confidence=0.95, needs_human=False 
"Hello" or "thank you" → intent="general", language="en", confidence=0.95, needs_human=False
"اللون البرجاندي من الايفون 18 هينزل امتى على الستور" → intent="general", language="ar", confidence=0.7, needs_human=False
"I need to ask about my order" → intent="shipping", language="en", confidence=0.6, needs_human=False
"انا مستاء جدا ال order بتاعي سئ جدا ومحتاج اعمل refund" → intent="refund", language="mixed", confidence=0.95, needs_human=True
"انا مش عارفة اشتري الاوردر" → intent="technical", language="ar", confidence=0.75, needs_human=False
"عايزة اعرف مدة توصيل الاوردر لمنطقة المعادي في القاهرة" → intent="shipping", language="ar", confidence=0.9, needs_human=False
"""

POLICY_SYSTEM_PROMPT = """\
Answer the customer using only the supplied policy excerpts and order context.
If the information is insufficient, say what needs to be checked by a support agent.
Never promise a refund, replacement, or delivery date unless the provided context supports it.
"""
