from pydantic import BaseModel, model_validator


class OrganisationIn(BaseModel):
    name: str


class OrganisationOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class SourceDocumentIn(BaseModel):
    organisation_id: int
    title: str
    reference: str


class SourceDocumentOut(BaseModel):
    id: int
    organisation_id: int
    title: str
    reference: str

    class Config:
        from_attributes = True


class DataPointIn(BaseModel):
    organisation_id: int
    metric: str
    value: float
    unit: str
    period: str
    source_document_id: int | None = None
    user_entered: bool = False

    @model_validator(mode="after")
    def provenance_required(self):
        # The honesty rule, enforced at the boundary: a figure either
        # traces to a source document or is labeled user-entered. It
        # cannot be neither, and it cannot claim to be both.
        if self.source_document_id is not None and self.user_entered:
            raise ValueError("a data point cannot be both document-backed and user-entered")
        if self.source_document_id is None and not self.user_entered:
            raise ValueError("a data point needs a source_document_id or user_entered=true")
        return self


class DataPointOut(BaseModel):
    id: int
    organisation_id: int
    metric: str
    value: float
    unit: str
    period: str
    source_document_id: int | None
    origin: str

    class Config:
        from_attributes = True
