from wae.engine import run_engine
from wae.schemas import Rule


def test_engine_applies_actions():
    rules = [
        Rule.model_validate(
            {
                "id": "r1",
                "name": "High",
                "enabled": True,
                "event_type": "invoice.created",
                "conditions": [{"field": "payload.amount", "op": ">=", "value": 1000}],
                "actions": [
                    {"type": "tag", "value": "HIGH"},
                    {"type": "set_field", "field": "payload.review", "value": True},
                ],
            }
        )
    ]

    out, evaluations = run_engine(rules, "invoice.created", {"amount": 1200})
    assert out.tags == ["HIGH"]
    assert out.payload["review"] is True
    assert evaluations[0][1] is not None
