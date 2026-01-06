from __future__ import annotations

import re
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from wae.schemas import EventOut, Rule


def _get_path(obj: dict[str, Any], path: str) -> Any:
    current: Any = obj
    for part in path.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def _set_path(obj: dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    current: dict[str, Any] = obj
    for part in parts[:-1]:
        if part not in current or not isinstance(current[part], dict):
            current[part] = {}
        current = current[part]
    current[parts[-1]] = value


def _compare(actual: Any, op: str, expected: Any) -> bool:
    if op == "equals":
        return actual == expected
    if op == "contains" and isinstance(actual, str) and isinstance(expected, str):
        return expected in actual
    if op == "regex" and isinstance(actual, str) and isinstance(expected, str):
        return re.search(expected, actual) is not None

    # numeric
    if op in {">", ">=", "<", "<=", "==", "!="}:
        try:
            a = float(actual)
            b = float(expected)
        except (TypeError, ValueError):
            return False
        if op == ">":
            return a > b
        if op == ">=":
            return a >= b
        if op == "<":
            return a < b
        if op == "<=":
            return a <= b
        if op == "==":
            return a == b
        if op == "!=":
            return a != b

    return False


@dataclass
class EngineResult:
    output_event: dict[str, Any]
    matched: bool
    actions_applied: list[dict[str, Any]]


def evaluate_rule(rule: Rule, event: dict[str, Any]) -> bool:
    for cond in rule.conditions:
        actual = _get_path(event, cond.field)
        if not _compare(actual, cond.op, cond.value):
            return False
    return True


def apply_actions(rule: Rule, event: dict[str, Any]) -> EngineResult:
    output = deepcopy(event)
    tags: list[str] = list(output.get("tags") or [])
    actions_applied: list[dict[str, Any]] = []

    for action in rule.actions:
        if action.type == "tag":
            if isinstance(action.value, str):
                if action.value not in tags:
                    tags.append(action.value)
            actions_applied.append({"type": "tag", "value": action.value})
        elif action.type == "set_field":
            if not action.field:
                continue
            _set_path(output, action.field, action.value)
            actions_applied.append({"type": "set_field", "field": action.field, "value": action.value})
        elif action.type == "webhook":
            # Simulated: record the intent (production would enqueue an HTTP call)
            actions_applied.append({"type": "webhook", "value": action.value})
        elif action.type == "log":
            actions_applied.append({"type": "log", "message": action.message})

    output["tags"] = tags
    return EngineResult(output_event=output, matched=True, actions_applied=actions_applied)


def run_engine(rules: list[Rule], event_type: str, payload: dict[str, Any]) -> tuple[EventOut, list[tuple[Rule, EngineResult | None]]]:
    current: dict[str, Any] = {"event_type": event_type, "payload": payload, "tags": []}

    results: list[tuple[Rule, EngineResult | None]] = []
    for rule in rules:
        if not rule.enabled or rule.event_type != event_type:
            continue

        if evaluate_rule(rule, current):
            result = apply_actions(rule, current)
            current = result.output_event
            results.append((rule, result))
        else:
            results.append((rule, None))

    return EventOut.model_validate(current), results
