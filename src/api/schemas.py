"""HTTP request and response models."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10_000)
    thread_id: str = Field(min_length=1, max_length=200)
    customer_id: str | None = None
    order_id: str | None = Field(default=None, pattern=r"^order-\d+$")


class ChatResponse(BaseModel):
    thread_id: str
    intent: str
    response: str


class InterruptPayload(BaseModel):
    """Payload reserved for future human-review interrupts."""

    reason: str
    details: dict[str, str] = Field(default_factory=dict)
