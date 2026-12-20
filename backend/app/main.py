import json
import logging
import time
import uuid

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from . import analytics, models, schemas
from .db import Base, engine, get_db

Base.metadata.create_all(bind=engine)

logger = logging.getLogger("scopeledger")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="ScopeLedger API", version="0.1.0")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = uuid.uuid4().hex[:12]
    start = time.time()
    response = await call_next(request)
    logger.info(json.dumps({
        "request_id": request_id,
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "ms": round((time.time() - start) * 1000),
    }))
    response.headers["X-Request-Id"] = request_id
    return response


def error_body(status: int, code: str, message: str) -> dict:
    # The portfolio-standard error format (stack audit 3.10).
    return {"error": {"code": code, "message": message, "status": status}}


@app.exception_handler(RequestValidationError)
async def validation_errors(request: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    msg = first.get("msg", "Invalid request.")
    return JSONResponse(status_code=422, content=error_body(422, "validation_error", msg))


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status, self.code, self.message = status, code, message


@app.exception_handler(ApiError)
async def api_errors(request: Request, exc: ApiError):
    return JSONResponse(status_code=exc.status, content=error_body(exc.status, exc.code, exc.message))


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/api/v1/organisations", status_code=201, response_model=schemas.OrganisationOut)
def create_organisation(payload: schemas.OrganisationIn, db: Session = Depends(get_db)):
    org = models.Organisation(name=payload.name)
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


@app.post("/api/v1/source-documents", status_code=201, response_model=schemas.SourceDocumentOut)
def create_source_document(payload: schemas.SourceDocumentIn, db: Session = Depends(get_db)):
    if db.get(models.Organisation, payload.organisation_id) is None:
        raise ApiError(404, "organisation_not_found", f"Organisation {payload.organisation_id} does not exist.")
    doc = models.SourceDocument(**payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@app.post("/api/v1/data-points", status_code=201, response_model=schemas.DataPointOut)
def create_data_point(payload: schemas.DataPointIn, db: Session = Depends(get_db)):
    if db.get(models.Organisation, payload.organisation_id) is None:
        raise ApiError(404, "organisation_not_found", f"Organisation {payload.organisation_id} does not exist.")
    if payload.source_document_id is not None:
        doc = db.get(models.SourceDocument, payload.source_document_id)
        if doc is None:
            raise ApiError(404, "source_document_not_found", f"Source document {payload.source_document_id} does not exist.")
        if doc.organisation_id != payload.organisation_id:
            raise ApiError(422, "provenance_mismatch", "The source document belongs to a different organisation.")
    point = models.DataPoint(
        organisation_id=payload.organisation_id,
        metric=payload.metric,
        value=payload.value,
        unit=payload.unit,
        period=payload.period,
        source_document_id=payload.source_document_id,
        origin="imported" if payload.source_document_id is not None else "user_entered",
    )
    db.add(point)
    db.commit()
    db.refresh(point)
    return point


@app.post("/api/v1/organisations/{organisation_id}/exports", status_code=201)
def run_export(organisation_id: int, db: Session = Depends(get_db)):
    if db.get(models.Organisation, organisation_id) is None:
        raise ApiError(404, "organisation_not_found", f"Organisation {organisation_id} does not exist.")
    path = analytics.export_snapshot(db, organisation_id)
    return {"organisation_id": organisation_id, "snapshot": str(path)}


@app.get("/api/v1/organisations/{organisation_id}/reports/totals")
def report_totals(organisation_id: int):
    try:
        rows = analytics.report_totals(organisation_id)
    except FileNotFoundError as exc:
        raise ApiError(404, "snapshot_not_found", str(exc))
    return {"organisation_id": organisation_id, "rows": rows}
