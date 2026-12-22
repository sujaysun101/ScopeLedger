"""The OLAP half of ScopeLedger (stack audit 4.19).

The transactional store (Postgres in production) is the system of
record. Reports never query it. Instead, an export writes a Parquet
snapshot of one organisation's data points, and DuckDB runs the
report SQL over that snapshot. Heavy aggregation stays off the
transactional store, and every report is reproducible from the
snapshot it names.
"""
import os
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from sqlalchemy.orm import Session

from . import models

EXPORT_DIR = Path(os.environ.get("SCOPELEDGER_EXPORT_DIR", "./exports"))
QUERIES = Path(__file__).parent / "queries"


def snapshot_path(organisation_id: int) -> Path:
    return EXPORT_DIR / f"org-{organisation_id}" / "data_points.parquet"


def export_snapshot(db: Session, organisation_id: int) -> Path:
    rows = (
        db.query(models.DataPoint)
        .filter(models.DataPoint.organisation_id == organisation_id)
        .order_by(models.DataPoint.id)
        .all()
    )
    table = pa.table(
        {
            "id": [r.id for r in rows],
            "organisation_id": [r.organisation_id for r in rows],
            "metric": [r.metric for r in rows],
            "value": [r.value for r in rows],
            "unit": [r.unit for r in rows],
            "period": [r.period for r in rows],
            "origin": [r.origin for r in rows],
            "source_document_id": [r.source_document_id for r in rows],
        }
    )
    path = snapshot_path(organisation_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, path)
    return path


def report_totals(organisation_id: int) -> list[dict]:
    path = snapshot_path(organisation_id)
    if not path.exists():
        raise FileNotFoundError(
            f"No snapshot for organisation {organisation_id}. Run an export first."
        )
    sql = (QUERIES / "report_totals.sql").read_text().format(
        snapshot_path=str(path).replace("'", "''"),
        organisation_id=int(organisation_id),
    )
    con = duckdb.connect(":memory:")
    try:
        rows = con.execute(sql).fetchall()
        cols = [d[0] for d in con.description]
    finally:
        con.close()
    return [dict(zip(cols, row)) for row in rows]
