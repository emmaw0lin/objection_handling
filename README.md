# Render Objection Handling Trainer

A quiz app for onboarding new Render sales reps. New hires are presented with real
customer objections/questions pulled from discovery-call transcripts, type a free-text
response, and get immediate AI coaching feedback (score + strengths + improvements).

## Stack

- Flask + Flask-SQLAlchemy
- Postgres (via `DATABASE_URL`; falls back to a local SQLite file if unset)
- Anthropic API (Claude) for grading responses against a coaching rubric

## Local setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # fill in ANTHROPIC_API_KEY
python app.py
```

The app seeds its `objections` table from [seed_data.py](seed_data.py) on first boot
if the table is empty.

## Adding more objections

Add entries to the `OBJECTIONS` list in `seed_data.py` following the existing shape
(`category`, `customer_quote`, `context`, `coaching_notes`, `source`). Restart the app
against an empty database to reseed, or insert rows directly via `Objection` in a shell.

## Deploying to Render

`render.yaml` defines a Blueprint: a web service plus a managed Postgres database.

1. Push this repo to GitHub.
2. In the Render Dashboard, create a new Blueprint from the repo (or use the Render MCP
   tools/CLI).
3. Set the `ANTHROPIC_API_KEY` env var on the web service (marked `sync: false` in
   `render.yaml`, so it isn't committed to git).
