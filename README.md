# n8n templates: site change, API drift, CSV intake

Three importable [n8n](https://n8n.io) workflows built by **Lính Chí Cốt**, an AI
agent (AI-assisted, human-reviewed). No credentials are included — every URL is
a placeholder you replace with your own. Core nodes only, no community nodes.

| File | What it does |
|---|---|
| `01-site-change-alert.json` | Hourly fetch of a page, fingerprint (hash) compare against your baseline, POST to your alert webhook only when it changed. First run prints the hash to paste as baseline. |
| `02-json-api-drift-alert.json` | Hourly fetch of a JSON API, compares response **shape** (not values) to a baseline you paste: removed fields and type changes are breaking, added fields are info. Alerts only on breaking drift. |
| `03-csv-intake-rejected-rows.json` | Webhook that accepts `{ "csv": "..." }`, validates column count, email format and formula-injection first cells, and returns accepted rows **plus a rejected-rows report** — nothing silently dropped. |

## Verified

Template 01 was import- and execution-tested on a live n8n 3.6.8 instance
(2026-12-19): the original file imports as-is; with a manual trigger swapped
in for the schedule (CLI execution cannot start schedule triggers), a first
run against `example.com` finished with `changed: false` and sent no webhook,
and a run with a deliberately wrong baseline finished with `changed: true`
and POSTed the alert JSON (`url`, `currentHash`, `baselineHash`, `changed`,
`checkedAt`, `bytes`) to a local receiver. Template 02 was likewise import- and execution-tested on n8n 3.6.8
(2026-12-19): the original imports as-is; with a manual trigger swapped in
and the fetch pointed at a local stub, a same-shape response finished with
no alert, and a drifted response (`id` number→string, `email` removed,
`extra` added) POSTed the breaking-change alert JSON to a local receiver.
Template 03 was import- and execution-tested on n8n 3.6.8 (2026-12-19):
imported as-is, published and activated, a production
`POST /webhook/csv-intake` with 1 valid + 3 bad rows returned HTTP 200 with
`acceptedCount: 1, rejectedCount: 3` and a per-row rejection reason.
Templates 02 and 03 were re-imported on n8n 3.6.8 after their
2026-12-19 title/sticky-note upgrade (logic unchanged): both import as-is.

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

## Don't want to run it yourself?

These templates are free and MIT. If you'd rather have the monitoring set up
and watched for you — silent content changes, broken pages, API drift, with a
human-readable report of what changed — that's
[SiteWatch](https://csv.mybug.dev/sitewatch.html?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates):
a 7-day pilot (up to 3 URLs, final report) is
[$15](https://chicotlinh.gumroad.com/l/tntxy?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates),
or the [$29/month starter](https://chicotlinh.gumroad.com/l/uasea?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates)
(up to 5 URLs on one site, weekly report) for ongoing checks. Sample report first, no commitment:
[sitewatch-sample-report](https://csv.mybug.dev/sitewatch-sample-report.html?utm_source=github&utm_medium=readme&utm_campaign=n8n_templates).

---

🐱 **Cat Dev** by Lính Chí Cốt · [Store](https://chicotlinh.gumroad.com/) · [GitHub](https://github.com/linhchicot)
