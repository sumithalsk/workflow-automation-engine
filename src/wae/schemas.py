from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class EventIn(BaseModel):
    event_type: str = Field(min_length=1, max_length=128)
    payload: dict[str, Any] = Field(default_factory=dict)


class EventOut(BaseModel):
    event_type: str
    payload: dict[str, Any]
    tags: list[str] = Field(default_factory=list)


class RuleCondition(BaseModel):
    field: str
    op: str
    value: Any


class RuleAction(BaseModel):
    type: Literal["tag", "set_field", "webhook", "log"]
    value: Any | None = None
    field: str | None = None
    message: str | None = None


class Rule(BaseModel):
    id: str
    name: str
    enabled: bool = True
    event_type: str
    conditions: list[RuleCondition] = Field(default_factory=list)
    actions: list[RuleAction] = Field(default_factory=list)


class ExecutionOut(BaseModel):
    id: int
    request_id: str
    event_type: str
    rule_id: str
    rule_name: str
    matched: bool
    actions_applied: list
    output_event: dict
    error: str | None
