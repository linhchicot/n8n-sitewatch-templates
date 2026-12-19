#!/usr/bin/env python3
"""Bring templates 02/03 to the same Creator Hub review standard as 01:
verb+object+destination title, descriptive node names, overview sticky
(How it works / Setup / Customization) + section stickies. Logic unchanged."""
import json, uuid, pathlib

HERE = pathlib.Path(__file__).parent

def sticky(name, pos, color, w, h, content):
    return {"parameters": {"color": color, "width": w, "height": h, "content": content},
            "id": str(uuid.uuid4()), "name": name,
            "type": "n8n-nodes-base.stickyNote", "typeVersion": 1, "position": pos}

def upgrade(fname, title, renames, overview, sections):
    p = HERE / fname
    d = json.loads(p.read_text())
    d["name"] = title
    for n in d["nodes"]:
        if n["name"] in renames:
            n["name"] = renames[n["name"]]
    conn = {}
    for src, v in d["connections"].items():
        v = json.loads(json.dumps(v))
        for outs in v.values():
            for lst in outs:
                for e in lst:
                    e["node"] = renames.get(e["node"], e["node"])
        conn[renames.get(src, src)] = v
    d["connections"] = conn
    d["nodes"] = [sticky("Overview", [180, -40], 4, 520, 560, overview)] + \
                 [sticky(nm, pos, 7, 420, 90, txt) for nm, pos, txt in sections] + \
                 d["nodes"]
    p.write_text(json.dumps(d, indent=2) + "\n")
    words = len(overview.split())
    print(fname, "title:", title, "| overview words:", words)
    assert 150 <= words <= 300

OV2 = """## Detect breaking JSON API changes and send a webhook alert

Your integration can break while the API still returns HTTP 200: a field disappears, or `id` quietly changes from a number to a string. This workflow fetches one JSON endpoint every hour, compares the response *shape* (field names and types, not values) against a baseline you approved, and POSTs a JSON alert to your webhook only when a breaking change is found.

### How it works
1. A schedule trigger runs hourly.
2. An HTTP Request node fetches your API endpoint as JSON.
3. A Code node flattens both the baseline and the live response into path-to-type maps (nested objects and the first array element included) and diffs them.
4. Removed fields and type changes count as breaking; newly added fields are reported separately and never trigger the alert. A field that was `null` in the baseline may later gain a type without alerting.
5. An IF node passes only breaking changes to a webhook POST listing each `removed:` / `type change:` path, any `added:` paths, and the check time.

### Setup
1. Replace `https://example.com/api/health` in **Fetch API endpoint** with your endpoint. Add credentials to that node if your API needs auth.
2. Paste a known-good response into `BASELINE` in the Code node.
3. Replace the placeholder alert URL with your Slack, Discord, or custom webhook endpoint.
4. Activate the workflow.

### Customization
Change the schedule interval, or watch several endpoints by duplicating the fetch and compare nodes. Value-only changes (a new price, a different name) never alert by design — this guards the contract your code depends on, not the data. Import- and execution-tested on n8n 3.6.8."""

OV3 = """## Validate CSV rows from a webhook and return a rejected-rows report

CSV imports usually fail silently: bad rows are dropped, or one malformed line kills the whole batch. This workflow exposes a webhook that accepts CSV text, validates every row, and responds with the accepted records plus a rejected-rows report giving the row number, the reason, and the raw line — nothing is silently dropped.

### How it works
1. A Webhook node receives a POST with JSON body `{"csv": "email,name\\na@example.com,Ann"}`.
2. A Code node strips a UTF-8 BOM, reads the header row, and checks each data row: cell count must match the header, an `email` column (when present) must contain a valid email address, and a formula-like first cell (`=`, `+`, `-`, `@`) is rejected as a spreadsheet-injection guard.
3. A Respond to Webhook node returns `{header, acceptedCount, rejectedCount, accepted, rejected}` as JSON, so the caller can fix and resubmit only the rejected rows.

### Setup
1. Activate the workflow and copy the production webhook URL from **Receive CSV by webhook** (path `csv-intake`).
2. POST your CSV as the `csv` string field. No credentials are required; add webhook authentication in the node options if the endpoint is public.
3. Feed `accepted` into your CRM, sheet, or database nodes, and route `rejected` back to whoever sent the file.

### Customization
Edit the checks in the Code node to match your columns (required fields, number ranges, allowed values). Note the parser is intentionally simple: it splits on commas and does not support quoted cells containing commas or newlines — use a full CSV parser node for those files. Import- and execution-tested on n8n 3.6.8."""

upgrade("02-json-api-drift-alert.json",
        "Detect breaking JSON API changes and send a webhook alert",
        {"Every hour": "Check every hour",
         "Fetch API": "Fetch API endpoint",
         "Compare shape to baseline": "Compare response shape to baseline",
         "Breaking change?": "Breaking change found?",
         "Send alert webhook": "POST drift alert to your webhook"},
        OV2,
        [("Section: fetch", [720, 120],
          "### 1. Fetch\nHourly trigger fetches your JSON endpoint. Replace the example URL; add credentials here if the API needs auth."),
         ("Section: compare", [720, 430],
          "### 2. Compare\nThe Code node diffs field names and types against your approved baseline. Removed fields and type changes are breaking; added fields are not."),
         ("Section: alert", [1160, 120],
          "### 3. Alert\nOnly breaking changes reach the webhook POST. Point it at Slack, Discord, or your own endpoint.")])

upgrade("03-csv-intake-rejected-rows.json",
        "Validate CSV rows from a webhook and return a rejected-rows report",
        {"CSV webhook": "Receive CSV by webhook",
         "Validate rows": "Validate each row",
         "Respond with report": "Respond with accepted and rejected rows"},
        OV3,
        [("Section: receive", [720, 120],
          "### 1. Receive\nPOST JSON `{\"csv\": \"...\"}` to this webhook (path `csv-intake`). Activate the workflow to get the production URL."),
         ("Section: validate", [720, 430],
          "### 2. Validate\nEvery row is checked for column count, valid email (when an email column exists), and formula-like first cells. Bad rows are reported, never silently dropped."),
         ("Section: respond", [1160, 120],
          "### 3. Respond\nReturns accepted records plus each rejected row number, reason, and raw line, so senders can fix and resubmit only what failed.")])
print("OK")
