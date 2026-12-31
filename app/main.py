import asyncio
import logging
import os
import uuid
from io import BytesIO
from pathlib import Path

from fastapi import (
    Depends,
    FastAPI,
    File,
    HTTPException,
    UploadFile,
)
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from app.crud.application_crud import (
    create_application,
    delete_application,
    get_all_applications,
    get_application_by_id,
    update_application,
)
from app.crud.document_crud import (
    delete_document,
    get_all_documents,
    get_document_by_id,
    update_document,
)
from app.database.database import Base, engine, get_db
from app.database.models import Document
from app.schemas.application_schema import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
)
from app.schemas.passport_schema import (
    PassportChecklistRequest,
    PassportQuestionRequest,
)
from app.schemas.response_schema import DocumentResponse
from app.schemas.update_schema import UpdateDocumentRequest
from app.services.extraction_service import extract_document_information
from app.services.ocr_service import extract_text
from app.services.passport_rules import build_passport_document_checklist
from app.services.rag_service import ask_passport_question


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="NagrikAI",
    description="AI-powered Indian Government Document Assistance System",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://nagrik-ai-ai-powered-bureaucracy-as.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)

if os.getenv("NAGRIKAI_TESTING") != "1":
    Base.metadata.create_all(bind=engine)

MAX_FILE_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
}


# --------------------------------------------------
# HOME API
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "NagrikAI is running",
        "status": "success",
    }


# --------------------------------------------------
# APPLICATION APIs
# --------------------------------------------------

@app.post(
    "/applications",
    response_model=ApplicationResponse,
    status_code=201,
    tags=["Applications"],
)
def create_application_api(
    request: ApplicationCreate,
    db: Session = Depends(get_db),
):
    return create_application(
        db=db,
        application_data=request,
    )


@app.get(
    "/applications",
    response_model=list[ApplicationResponse],
    tags=["Applications"],
)
def read_applications(
    db: Session = Depends(get_db),
):
    return get_all_applications(db)


@app.get(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    tags=["Applications"],
)
def read_application(
    application_id: int,
    db: Session = Depends(get_db),
):
    application = get_application_by_id(
        db=db,
        application_id=application_id,
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return application


@app.put(
    "/applications/{application_id}",
    response_model=ApplicationResponse,
    tags=["Applications"],
)
def update_application_api(
    application_id: int,
    request: ApplicationUpdate,
    db: Session = Depends(get_db),
):
    application = get_application_by_id(
        db=db,
        application_id=application_id,
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    return update_application(
        db=db,
        application=application,
        application_data=request,
    )


@app.delete(
    "/applications/{application_id}",
    tags=["Applications"],
)
def delete_application_api(
    application_id: int,
    db: Session = Depends(get_db),
):
    application = get_application_by_id(
        db=db,
        application_id=application_id,
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Application not found.",
        )

    delete_application(
        db=db,
        application=application,
    )

    return {
        "message": "Application deleted successfully.",
        "application_id": application_id,
    }


# --------------------------------------------------
# PASSPORT CHECKLIST API
# --------------------------------------------------

@app.post(
    "/passport/checklist",
    tags=["Passport"],
)
def get_passport_checklist(
    request: PassportChecklistRequest,
):
    """
    Generate a document checklist for an adult,
    fresh ordinary passport application under the
    initial Normal processing workflow.

    This is guidance, not an official eligibility decision.
    """

    checklist = build_passport_document_checklist(
        is_non_ecr_eligible=request.is_non_ecr_eligible,
        claims_non_ecr=request.claims_non_ecr,
        post_police_verification_required=(
            request.post_police_verification_required
        ),
    )

    return checklist


# --------------------------------------------------
# PASSPORT RAG QUESTION-ANSWERING API
# --------------------------------------------------

@app.post(
    "/passport/ask",
    tags=["Passport"],
)
def passport_question_api(
    request: PassportQuestionRequest,
    db: Session = Depends(get_db),
):
    """
    Answer passport-related questions using verified
    government knowledge retrieved through RAG.
    """

    try:
        result = ask_passport_question(
            db=db,
            question=request.question,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        logger.exception(
            "Passport question answering failed."
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Passport assistance is temporarily unavailable. "
                "Please try again."
            ),
        )


# --------------------------------------------------
# DOCUMENT APIs
# --------------------------------------------------

@app.get(
    "/documents",
    response_model=list[DocumentResponse],
    tags=["Documents"],
)
def read_documents(
    db: Session = Depends(get_db),
):
    return get_all_documents(db)


@app.get(
    "/documents/{document_id}",
    response_model=DocumentResponse,
    tags=["Documents"],
)
def read_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = get_document_by_id(
        db,
        document_id,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return document


@app.put(
    "/documents/{document_id}",
    response_model=DocumentResponse,
    tags=["Documents"],
)
def update_document_api(
    document_id: int,
    request: UpdateDocumentRequest,
    db: Session = Depends(get_db),
):
    document = update_document(
        db=db,
        document_id=document_id,
        document_type=request.document_type,
        extracted_fields=request.extracted_fields,
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return document


@app.delete(
    "/documents/{document_id}",
    tags=["Documents"],
)
def delete_document_api(
    document_id: int,
    db: Session = Depends(get_db),
):
    deleted = delete_document(
        db,
        document_id,
    )

    if deleted is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return {
        "message": "Document deleted successfully."
    }


# --------------------------------------------------
# DOCUMENT UPLOAD API
# --------------------------------------------------

@app.post(
    "/upload",
    response_model=DocumentResponse,
    tags=["Documents"],
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    saved_file_path = None

    try:
        # 1. Validate filename and extension.

        original_filename = os.path.basename(
            (file.filename or "").replace("\\", "/")
        )

        extension = Path(original_filename).suffix.lower()

        if (
            not original_filename
            or extension not in ALLOWED_EXTENSIONS
        ):
            raise HTTPException(
                status_code=400,
                detail="Only JPG, JPEG and PNG files are allowed.",
            )

        # 2. Read file and enforce size limit.

        content = await file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB.",
            )

        # 3. Validate actual image content.

        try:
            with Image.open(BytesIO(content)) as image:
                actual_format = image.format
                image.verify()

        except (
            UnidentifiedImageError,
            OSError,
            Image.DecompressionBombError,
        ):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid image.",
            )

        expected_format = ALLOWED_EXTENSIONS[extension]

        if actual_format != expected_format:
            raise HTTPException(
                status_code=400,
                detail="File extension does not match the actual image format.",
            )

        # 4. Generate a unique filename.

        os.makedirs("uploads", exist_ok=True)

        unique_filename = f"{uuid.uuid4().hex}{extension}"

        saved_file_path = os.path.join(
            "uploads",
            unique_filename,
        )

        await asyncio.to_thread(
            Path(saved_file_path).write_bytes,
            content,
        )

        # 5. Extract text using OCR.

        extracted_text = extract_text(saved_file_path)

        # 6. Extract information using Gemini.

        document_information = extract_document_information(
            image_path=saved_file_path,
            extracted_text=extracted_text,
        )

        # 7. Prepare extracted information.

        validation_data = document_information.get(
            "validation",
            {
                "is_complete": False,
                "missing_fields": [],
                "warnings": [
                    "Validation information unavailable."
                ],
            },
        )

        fields_data = document_information.get(
            "fields",
            {},
        )

        # 8. Save document in database.

        document = Document(
            filename=original_filename,
            document_type=document_information.get(
                "document_type",
                "Unknown",
            ),
            confidence=document_information.get(
                "confidence",
                0,
            ),
            extracted_fields=fields_data,
            validation=validation_data,
            ocr_text=extracted_text,
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        # 9. Return structured response with database ID.

        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            document_type=document.document_type,
            confidence=document.confidence,
            fields=document.extracted_fields,
            validation=document.validation,
            extracted_text=document.ocr_text,
            upload_time=document.upload_time,
        )

    except HTTPException:
        raise

    except Exception:
        db.rollback()

        if (
            saved_file_path
            and os.path.exists(saved_file_path)
        ):
            os.remove(saved_file_path)

        logger.exception(
            "Document upload or processing failed."
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to process the uploaded document. "
                "Please try again."
            ),
        )

    finally:
        await file.close()