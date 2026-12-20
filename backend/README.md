# ScopeLedger backend

The FastAPI backend for ScopeLedger, built to the stack audit of
Dec 18, 2026 (section 4.19). It sits beside the existing Next.js app,
which stays as it is for now. The Vue 3 frontend follows in a later
slice.

## The shape

An OLTP/OLAP split. Postgres is the system of record in production
(SQLAlchemy models, portable types; tests run on SQLite through
DATABASE_URL). Reports never query the transactional store. An export
writes a Parquet snapshot of one organisation's data points, and
DuckDB runs the report SQL over that snapshot. The SQL lives in
versioned files under app/queries/, so report logic is reviewable
like code.

## The honesty rule

ScopeLedger reports ESG figures, so provenance is enforced, not
encouraged. Every data point either traces to a source document (the
utility bill, the fuel invoice, the audit file behind the number) or
is explicitly labeled user-entered. The API refuses a point that is
neither, refuses one that claims to be both, and refuses a document
from a different organisation. Reports total imported and user-entered
figures separately, so a typed-in number is never presented as a
measured one. No scores are invented anywhere in this codebase.

## Run it

    pip install -r requirements.txt
    DATABASE_URL=postgresql+psycopg://... uvicorn app.main:app

Exports also run as a Celery task (scopeledger.export_snapshot) so
report generation stays off the request path; the HTTP endpoint runs
the same code synchronously for now.

## Tests

    python -m pytest tests/

Four tests: the provenance rules, a golden-dataset report (fixed
inputs, totals computed by hand in the test), and the clean 404 a
report returns before any export exists.
