
from pydantic import BaseModel, Field


class PassportChecklistRequest(BaseModel):
    is_non_ecr_eligible: bool | None = None
    claims_non_ecr: bool | None = None
    post_police_verification_required: bool | None = None


class PassportQuestionRequest(BaseModel):
    question: str = Field(
        min_length=3,
        max_length=1000,
        description="Question about Indian passport documents or procedures."
    )
