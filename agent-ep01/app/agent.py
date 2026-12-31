import logging
import os

from ollama import Client
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import Fact, Message

log = logging.getLogger(__name__)

client = Client()  # reads OLLAMA_HOST
MODEL = os.getenv("MODEL", "qwen3")
MAX_STEPS = 5


def run_agent(db: Session, session_id: str, user_text: str) -> str:
    def save_fact(fact: str) -> str:
        """Save a lasting fact about the user, such as their name, job or goals.

        Args:
            fact: One short sentence to remember.
        """
        if not db.scalar(select(Fact).where(Fact.content == fact)):
            db.add(Fact(content=fact))
            db.flush()
        return "Saved."

    tools = {"save_fact": save_fact}

    facts = db.scalars(select(Fact.content)).all()
    system = (
        "You are a helpful personal assistant. "
        "When the user shares something lasting about themselves, call save_fact.\n"
        "What you know about the user:\n"
        + ("\n".join(f"- {f}" for f in facts) or "- Nothing yet")
    )

    recent = db.scalars(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.id.desc())
        .limit(20)
    ).all()

    messages = [{"role": "system", "content": system}]
    messages += [{"role": m.role, "content": m.content} for m in reversed(recent)]
    messages.append({"role": "user", "content": user_text})

    reply = "I got stuck. Try asking another way."
    for _ in range(MAX_STEPS):
        response = client.chat(model=MODEL, messages=messages, tools=list(tools.values()))
        messages.append(response.message)

        if not response.message.tool_calls:
            reply = response.message.content or reply
            break

        for call in response.message.tool_calls:
            try:
                result = tools[call.function.name](**call.function.arguments)
            except Exception as e:
                log.exception("tool %s failed", call.function.name)
                result = f"Tool error: {e}"
            messages.append(
                {"role": "tool", "tool_name": call.function.name, "content": result}
            )

    db.add(Message(session_id=session_id, role="user", content=user_text))
    db.flush()
    db.add(Message(session_id=session_id, role="assistant", content=reply))
    db.commit()
    return reply