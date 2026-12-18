from typing import Literal

from pydantic import BaseModel, Field


class TriageResult(BaseModel):
    """Represents the result of a triage operation.
        You can use this model to classify the intent of a message, determine its language, assess the confidence of the classification, and decide if human intervention is needed."""

    intent: Literal["refund", "technical", "shipping", "general"] = Field(description="""The classified intent of the message whether it is a refund request, technical issue, shipping inquiry, or general question. ex: "Where is my refund?" -> intent: "refund" """)
    language: Literal["en", "ar", "mixed"] = Field(description="The language of the message. whether it is English, Arabic, or a mix of both.")
    confidence: float = Field(
        ge=0.0,
        le=1.0, 
        description="The confidence score of the classification of intent, ranging from 0.0 to 1.0.",
        strict=True
    )
    needs_human: bool = Field(description="True if the message requires human intervention, an angry customer, a legal threat or the bot can't help, otherwise False.")
