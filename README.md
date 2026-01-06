# Workflow Automation Engine (Rules-Based)

I built this project to practice workflow automation concepts: you send in an event, rules decide what should happen, and the system keeps an audit trail.

The main goal was an extensible design where I can add new rules without changing Python code.

## What it does
- Loads rules from JSON (see `rules/default_rules.json`)
- Evaluates conditions (examples: equals, contains, regex, numeric comparisons)
- Applies actions:
	- `tag`
	- `set_field`
	- `log`
	- `webhook` (simulated; recorded as an action)
- Writes every rule evaluation to SQLite as an audit trail
- Exposes a REST API to submit events and query executions

## Run locally
```powershell
cd workflow-automation-engine
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn wae.api:app --reload
```

Open: http://127.0.0.1:8001/docs

## Demo
```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8001/events -ContentType application/json -Body '{"event_type":"invoice.created","payload":{"amount":1200,"vendor":"Acme"}}'
Invoke-RestMethod http://127.0.0.1:8001/executions?limit=5
```

## Tests
```powershell
pytest -q
```

## Notes
- This is a small engine on purpose; in a real system I’d add retries, a queue for webhooks, and versioned rule deployments.
