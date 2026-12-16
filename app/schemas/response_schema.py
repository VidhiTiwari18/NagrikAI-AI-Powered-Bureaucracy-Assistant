
from datetime import datetime
from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field


class ValidationModel(BaseModel):
    is_complete: bool
    missing_fields: List[str]
    warnings: List[str]


class DocumentResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: int
    filename: str
    document_type: str
    confidence: int

    fields: Dict[str, str] = Field(
        validation_alias="extracted_fields"
    )

    validation: ValidationModel

    extracted_text: str = Field(
        validation_alias="ocr_text"
    )

    upload_time: datetime
