from __future__ import annotations

import uuid

from fastapi import Depends, FastAPI, Query, Request
from fastapi.responses import ORJSONResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from wae.db import engine, get_session
from wae.engine import run_engine
from wae.models import Base, Execution
from wae.rules import load_rules
from wae.schemas import EventIn, ExecutionOut, Rule


app = FastAPI(title="Workflow Automation Engine")


@app.on_event("startup")
async def _startup() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.middleware("http")
async def request_id_mw(request: Request, call_next):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response


@app.get("/rules", response_model=list[Rule])
async def list_rules():
    return load_rules()


@app.post("/events")
async def submit_event(payload: EventIn, request: Request, session: AsyncSession = Depends(get_session)):
    rules = load_rules()
    out_event, evaluations = run_engine(rules, payload.event_type, payload.payload)

    req_id = getattr(request.state, "request_id", "n/a")

    for rule, result in evaluations:
        matched = result is not None
        actions_applied = result.actions_applied if result else []
        output_event = result.output_event if result else out_event.model_dump()
        session.add(
            Execution(
                request_id=req_id,
                event_type=payload.event_type,
                rule_id=rule.id,
                rule_name=rule.name,
                matched=matched,
                actions_applied=actions_applied,
                output_event=output_event,
                error=None,
            )
        )

    await session.commit()
    return {"request_id": req_id, "output_event": out_event.model_dump()}


@app.get("/executions", response_model=list[ExecutionOut])
async def list_executions(
    limit: int = Query(default=50, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(select(Execution).order_by(Execution.created_at.desc()).limit(limit))
    rows = result.scalars().all()
    return [
        ExecutionOut(
            id=r.id,
            request_id=r.request_id,
            event_type=r.event_type,
            rule_id=r.rule_id,
            rule_name=r.rule_name,
            matched=r.matched,
            actions_applied=r.actions_applied,
            output_event=r.output_event,
            error=r.error,
        )
        for r in rows
    ]
