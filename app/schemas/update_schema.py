
from pydantic import BaseModel


class UpdateDocumentRequest(BaseModel):
    document_type: str
    extracted_fields: dict[str, str]