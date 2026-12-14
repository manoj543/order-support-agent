import os
from functools import lru_cache

from fastapi import Depends, FastAPI, HTTPException
from groq import APIConnectionError, APIStatusError
from langchain_groq import ChatGroq
from langgraph.errors import GraphRecursionError
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated

from agent import answer_question, build_agent

app = FastAPI(title="Order Support Agent")


class Question(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)] = Field(
        examples=["Can I return order 1042?"]
    )


class Answer(BaseModel):
    answer: str
    tools_used: list[str]


@lru_cache
def get_agent():
    if not os.getenv("GROQ_API_KEY") or not os.getenv("GROQ_MODEL"):
        raise HTTPException(503, "Set GROQ_API_KEY and GROQ_MODEL, then restart the service.")
    model = ChatGroq(model=os.environ["GROQ_MODEL"], temperature=0, timeout=25, max_retries=1)
    return build_agent(model)


@app.post("/ask", response_model=Answer)
async def ask(body: Question, agent=Depends(get_agent)):
    try:
        return await answer_question(agent, body.question)
    except APIStatusError as exc:
        details = {
            401: "Check GROQ_API_KEY.",
            403: "Check Groq project permissions.",
            404: "Choose an available tool-calling model for GROQ_MODEL.",
            429: "Groq rate or quota limit reached.",
        }
        raise HTTPException(503, details.get(exc.status_code, "Groq could not complete the request.")) from exc
    except APIConnectionError as exc:
        raise HTTPException(503, "Could not reach Groq. Check connectivity and retry.") from exc
    except GraphRecursionError as exc:
        raise HTTPException(502, "The agent reached its step limit. Try a simpler question.") from exc
