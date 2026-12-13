# Run the invoice demo locally

The engine takes an event, evaluates two JSON rules, and records which rules matched. This demo uses fictional invoices, a local database, and no API keys. Webhook actions in the engine are simulated; nothing is sent to a vendor.

## Start the API (macOS or Linux)

Use Python 3.11 or 3.12. From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
WAE_DATABASE_URL=sqlite+aiosqlite:///./wae-demo.db \
  python -m uvicorn wae.api:app --app-dir src --host 127.0.0.1 --port 8001
```

On PowerShell, activate with `.\.venv\Scripts\Activate.ps1`, set `$env:WAE_DATABASE_URL = "sqlite+aiosqlite:///./wae-demo.db"`, and run the same `python -m uvicorn` command.

## Show both decisions

Open `http://127.0.0.1:8001/docs`, expand **POST /events**, then choose **Try it out** and submit:

```json
{"event_type":"invoice.created","payload":{"amount":1200,"vendor":"Acme"}}
```

The API adds `HIGH_VALUE`, sets `review_required` to `true`, and sets `route` to `TEAM_AP`. Copy the `request_id` from the POST response. Under **GET /executions**, find the two rows with that ID. The GET request has its own header ID; use the POST ID when reading the audit rows.

Now try `{"event_type":"invoice.created","payload":{"amount":999,"vendor":"ExampleCo"}}`. The invoice stays unchanged, and the audit log still records two evaluations, both unmatched.

These examples verify routing labels and audit entries, not a live accounts-payable integration. Both cases were exercised over HTTP on a Linux test environment.
