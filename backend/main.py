from fastapi import FastAPI
from pydantic import BaseModel

from backend.graph import graph

app = FastAPI(title="Therapeutical/Logicalal Chatbot API")


class ChatIn(BaseModel):
    messages: list[dict]


class ChatOut(BaseModel):
    reply: str
    message_type: str | None
    messages: list[dict]


def to_text(content) -> str:
    """Normalisiert message.content (str oder Liste von Blöcken) zu reinem Text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "") for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn):
    state = {"messages": payload.messages, "message_type": None}
    result = graph.invoke(state)

    msgs = result["messages"]
    role_map = {"human": "user", "ai": "assistant"}

    history = []
    for m in msgs:
        if isinstance(m, dict):
            role, content = m["role"], m["content"]
        else:
            role = role_map.get(m.type, m.type)
            content = m.content
        history.append({"role": role, "content": to_text(content)})

    return ChatOut(
        reply=history[-1]["content"],
        message_type=result.get("message_type"),
        messages=history,
    )