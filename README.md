# expense-categorizer

A small full-stack app that auto-categorizes business expenses so a solo owner
does not have to tag every transaction by hand. Add an expense, it gets sorted
into a category, and you can override any row. Built to practice the exact stack
a lot of fintech product teams use: **Django REST + React/TypeScript**, with an
**LLM** doing the categorization.

> Demo project on synthetic data. Not a financial product, no real accounts, no PHI.

## Stack

- **Backend:** Python, Django 5, Django REST Framework, SQLite (Postgres-ready)
- **Frontend:** React 18, TypeScript, Vite
- **Categorization:** Anthropic Messages API, constrained to a fixed category set,
  with a deterministic keyword-rule engine as the offline fallback and test backend
- **Tests/CI:** pytest (16 tests) + a Vite/TypeScript build, both run in GitHub Actions

## How categorization works

`transactions/categorizer.py` has two backends behind one `categorize()` call:

- **rule** - keyword rules, no network. Used in tests, in CI, and whenever the
  LLM path is unavailable or returns a category outside the allowed list.
- **llm** - sends the description, merchant, and amount to the Anthropic API and
  accepts only a category from the fixed list; anything unexpected falls back to
  the rule engine so a bad model response never corrupts the data.

Backend is chosen by `CATEGORIZER_BACKEND` (`rule` | `llm`). Left blank, it uses
the LLM when `ANTHROPIC_API_KEY` is set, otherwise the rule engine. So it runs
out of the box with no key.

## Run it

**Backend** (from the repo root):

```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

API is at http://localhost:8000/api/ .

**Frontend** (new terminal):

```
cd frontend
npm install
npm run dev
```

App is at http://localhost:5173 and proxies `/api` to the backend.

To turn on the LLM: copy `.env.example` to `backend/.env`, add your
`ANTHROPIC_API_KEY`, and set `CATEGORIZER_BACKEND=llm` (or leave it blank).

## API

| Method | Path | What it does |
|---|---|---|
| POST | `/api/transactions/` | Create one expense; auto-categorizes it |
| GET | `/api/transactions/` | List expenses |
| POST | `/api/transactions/bulk/` | Categorize a batch in one call |
| POST | `/api/transactions/{id}/recategorize/` | Re-run categorization |
| PATCH | `/api/transactions/{id}/` | Manual category override (marks row `manual`) |
| GET | `/api/summary/` | Totals and counts by category |

## Tests

```
cd backend
CATEGORIZER_BACKEND=rule python -m pytest -q
```

## Note on AI assistance

Scaffolded with Claude Code and reviewed by hand. The categorizer design, the
rule/LLM fallback, and the tests are the parts worth reading.
