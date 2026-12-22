
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AgentResponse(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    category: Literal[
        "vpn",
        "server",
        "ticket",
        "general",
        "multiple",
        "other"
    ]

    answer: str = Field(min_length=1)

    requires_escalation: bool

    priority: Literal[
        "low",
        "medium",
        "critical",
        "high",
        "unknown"
    ]

    ticket_id: str
    
    next_steps: list[str]

