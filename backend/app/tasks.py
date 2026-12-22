import os
from celery import Celery

from .analytics import export_snapshot
from .db import SessionLocal

celery_app = Celery(
    "scopeledger",
    broker=os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0"),
)


@celery_app.task(name="scopeledger.export_snapshot")
def export_snapshot_task(organisation_id: int) -> str:
    """Exports are jobs, not request work (stack audit 4.19). The task
    is idempotent: re-running it rewrites the same snapshot."""
    db = SessionLocal()
    try:
        path = export_snapshot(db, organisation_id)
        return str(path)
    finally:
        db.close()
