from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from .db import Base


class Organisation(Base):
    __tablename__ = "organisations"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class SourceDocument(Base):
    """The evidence behind imported figures: a utility bill, a fuel
    invoice, an audit file. A data point either traces to one of these
    or is labeled user-entered. Nothing is presented as measured fact
    without one (stack audit 4.19 honesty rule)."""

    __tablename__ = "source_documents"

    id = Column(Integer, primary_key=True)
    organisation_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    title = Column(String, nullable=False)
    reference = Column(String, nullable=False)  # storage key / URL of the document
    created_at = Column(DateTime, server_default=func.now())

    organisation = relationship("Organisation")


class DataPoint(Base):
    __tablename__ = "data_points"

    id = Column(Integer, primary_key=True)
    organisation_id = Column(Integer, ForeignKey("organisations.id"), nullable=False)
    metric = Column(String, nullable=False)        # e.g. scope1_co2e_tonnes
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False)          # e.g. tCO2e, kWh
    period = Column(String, nullable=False)        # e.g. 2026-Q1
    # Exactly one provenance: a source document, or an explicit
    # user-entered label. Enforced at the API boundary and in the DB.
    source_document_id = Column(Integer, ForeignKey("source_documents.id"), nullable=True)
    origin = Column(String, nullable=False)        # 'imported' or 'user_entered'
    created_at = Column(DateTime, server_default=func.now())

    organisation = relationship("Organisation")
    source_document = relationship("SourceDocument")
