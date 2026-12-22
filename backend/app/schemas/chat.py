from typing import Literal

from pydantic import BaseModel, Field


AgentChoice = Literal[
    "auto",
    "cybersecurity",
    "business",
    "startup",
    "threat_detection",
    "log_analyzer",
    "vulnerability_assessment",
    "security_reporter",
    "market_research",
    "business_planner",
    "workflow_assistant",
    "data_analyst",
]


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    agent: AgentChoice = "auto"


class ChatResponse(BaseModel):
    agent: str
    specialist: str
    specialist_name: str
    response: str
