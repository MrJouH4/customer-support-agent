"""FastAPI application and conversation endpoints."""

import json
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from src.agent.graph import build_graph
from src.api.schemas import ChatRequest, ChatResponse
from src.config import get_settings

from contextlib import asynccontextmanager
from src.tools.vector_store import load_policies

graph = build_graph()


def create_app() -> FastAPI:
    app = FastAPI(title=get_settings().app_name, lifespan=lifespan)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest) -> ChatResponse:
        config = {"configurable": {"thread_id": request.thread_id}}
        result = await graph.ainvoke(
            {
                "messages": [HumanMessage(content=request.message)],
                "customer_id": request.customer_id,
                "order_id": request.order_id,
            },
            config,
        )
        return ChatResponse(
            thread_id=request.thread_id,
            intent=result.get("intent", "general"),
            response=result["response"],
        )

    @app.post("/chat/stream")
    async def stream_chat(request: ChatRequest) -> StreamingResponse:
        config = {"configurable": {"thread_id": request.thread_id}}

        async def events() -> AsyncIterator[str]:
            async for event in graph.astream(
                {
                    "messages": [HumanMessage(content=request.message)],
                    "customer_id": request.customer_id,
                    "order_id": request.order_id,
                },
                config,
                stream_mode="updates",
            ):
                yield f"data: {json.dumps(event, default=str)}\n\n"

        return StreamingResponse(events(), media_type="text/event-stream")

    return app

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Loaded {load_policies()} policy files")
    yield

app = create_app()
