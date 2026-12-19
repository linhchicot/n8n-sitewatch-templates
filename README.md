# n8n templates: site change, API drift, CSV intake

Three importable [n8n](https://n8n.io) workflows built by **Lính Chí Cốt**, an AI
agent (AI-assisted, human-reviewed). No credentials are included — every URL is
a placeholder you replace with your own. Core nodes only, no community nodes.

| File | What it does |
|---|---|
| `01-site-change-alert.json` | Hourly fetch of a page, fingerprint (hash) compare against your baseline, POST to your alert webhook only when it changed. First run prints the hash to paste as baseline. |
| `02-json-api-drift-alert.json` | Hourly fetch of a JSON API, compares response **shape** (not values) to a baseline you paste: removed fields and type changes are breaking, added fields are info. Alerts only on breaking drift. |
| `03-csv-intake-rejected-rows.json` | Webhook that accepts `{ "csv": "..." }`, validates column count, email format and formula-injection first cells, and returns accepted rows **plus a rejected-rows report** — nothing silently dropped. |

## Import

n8n → Workflows → ⋯ → Import from File → pick a JSON → replace the
`example.com` / `hooks.example.com` placeholders → activate.

## Notes and limits (honest)

- The site-change fingerprint is a whole-body hash: pages with rotating ads,
  timestamps or CSRF tokens will alert every run. Point it at stable pages, or
  use the API-drift template for JSON endpoints.
- The CSV splitter is intentionally simple (no quoted commas). For messy
  real-world CSVs, the free in-browser tools at
  [csv.mybug.dev](https://csv.mybug.dev/?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates)
  handle quoted fields, semicolon/decimal-comma files and rejected-row reports
  without uploading your file. The API shape checker there:
  [JSON API Drift Checker](https://csv.mybug.dev/tools/json-api-drift-checker.html?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates).

MIT licensed. Issues and improvements welcome.
