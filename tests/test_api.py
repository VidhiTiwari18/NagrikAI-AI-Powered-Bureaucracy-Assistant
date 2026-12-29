
from io import BytesIO

from PIL import Image

from app.database.models import Document
from app.main import MAX_FILE_SIZE

# ---------------------------------------------------------
# UPLOAD TEST HELPERS
# ---------------------------------------------------------

def create_test_image(image_format="JPEG"):
    image_buffer = BytesIO()

    image = Image.new(
        "RGB",
        (100, 100),
        color="white",
    )

    image.save(
        image_buffer,
        format=image_format,
    )

    image_buffer.seek(0)

    return image_buffer.getvalue()


# ---------------------------------------------------------
# HOME ENDPOINT
# ---------------------------------------------------------

def test_home_endpoint(api_client):
    response = api_client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "NagrikAI is running",
        "status": "success",
    }


# ---------------------------------------------------------
# PASSPORT CHECKLIST ENDPOINT
# ---------------------------------------------------------

def test_passport_checklist_default(api_client):
    response = api_client.post(
        "/passport/checklist",
        json={},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["required_documents"]) == 2

    required_names = [
        doc["name"]
        for doc in data["required_documents"]
    ]

    assert "Proof of Present Address" in required_names
    assert "Proof of Date of Birth" in required_names

    assert len(data["conditional_documents"]) == 1
    assert data["manual_review_required"] is True


def test_passport_checklist_non_ecr_eligible(api_client):
    response = api_client.post(
        "/passport/checklist",
        json={
            "is_non_ecr_eligible": True,
            "claims_non_ecr": True,
            "post_police_verification_required": False,
        },
    )

    assert response.status_code == 200

    data = response.json()

    required_names = [
        doc["name"]
        for doc in data["required_documents"]
    ]

    assert "Proof of Non-ECR Eligibility" in required_names
    assert len(data["required_documents"]) == 3

    assert data["conditional_documents"] == []
    assert data["warnings"] == []
    assert data["manual_review_required"] is False


def test_passport_checklist_non_ecr_ineligible(api_client):
    response = api_client.post(
        "/passport/checklist",
        json={
            "is_non_ecr_eligible": False,
            "claims_non_ecr": True,
            "post_police_verification_required": False,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["required_documents"]) == 2
    assert data["conditional_documents"] == []

    assert len(data["warnings"]) == 1
    assert data["manual_review_required"] is True


def test_passport_checklist_invalid_request(api_client):
    response = api_client.post(
        "/passport/checklist",
        json={
            "is_non_ecr_eligible": "not-a-boolean",
        },
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# APPLICATION TEST DATA
# ---------------------------------------------------------

VALID_APPLICATION = {
    "applicant_name": "Vidhi Tiwari",
    "date_of_birth": "1995-05-10",
}


# ---------------------------------------------------------
# CREATE APPLICATION
# ---------------------------------------------------------

def test_create_application_success(api_client):
    response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["applicant_name"] == "Vidhi Tiwari"
    assert data["date_of_birth"] == "1995-05-10"

    assert data["service_type"] == "fresh"
    assert data["processing_type"] == "normal"
    assert data["citizenship_basis"] == "birth"

    assert data["application_status"] == "draft"

    assert data["id"] is not None
    assert data["created_at"] is not None
    assert data["updated_at"] is not None


def test_create_application_trims_applicant_name(api_client):
    payload = {
        **VALID_APPLICATION,
        "applicant_name": "  Vidhi Tiwari  ",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 201
    assert response.json()["applicant_name"] == "Vidhi Tiwari"


def test_create_application_invalid_name(api_client):
    payload = {
        **VALID_APPLICATION,
        "applicant_name": "A",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 422


def test_create_application_blank_name(api_client):
    payload = {
        **VALID_APPLICATION,
        "applicant_name": "   ",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 422


def test_create_application_underage_applicant(api_client):
    payload = {
        **VALID_APPLICATION,
        "date_of_birth": "2015-05-10",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 422


def test_create_application_future_date_of_birth(api_client):
    payload = {
        **VALID_APPLICATION,
        "date_of_birth": "2030-01-01",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 422


def test_create_application_invalid_service_type(api_client):
    payload = {
        **VALID_APPLICATION,
        "service_type": "reissue",
    }

    response = api_client.post(
        "/applications",
        json=payload,
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# GET APPLICATIONS
# ---------------------------------------------------------

def test_get_all_applications_empty(api_client):
    response = api_client.get("/applications")

    assert response.status_code == 200
    assert response.json() == []


def test_get_all_applications(api_client):
    first_application = {
        **VALID_APPLICATION,
        "applicant_name": "Applicant One",
    }

    second_application = {
        **VALID_APPLICATION,
        "applicant_name": "Applicant Two",
    }

    api_client.post(
        "/applications",
        json=first_application,
    )

    api_client.post(
        "/applications",
        json=second_application,
    )

    response = api_client.get("/applications")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 2

    applicant_names = [
        application["applicant_name"]
        for application in data
    ]

    assert "Applicant One" in applicant_names
    assert "Applicant Two" in applicant_names


def test_get_application_by_id(api_client):
    create_response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    application_id = create_response.json()["id"]

    response = api_client.get(
        f"/applications/{application_id}",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == application_id
    assert data["applicant_name"] == "Vidhi Tiwari"


def test_get_application_not_found(api_client):
    response = api_client.get("/applications/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found."


# ---------------------------------------------------------
# UPDATE APPLICATION
# ---------------------------------------------------------

def test_update_application_success(api_client):
    create_response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    application_id = create_response.json()["id"]

    update_response = api_client.put(
        f"/applications/{application_id}",
        json={
            "applicant_name": "Updated Applicant",
            "application_status": "submitted",
        },
    )

    assert update_response.status_code == 200

    data = update_response.json()

    assert data["id"] == application_id
    assert data["applicant_name"] == "Updated Applicant"
    assert data["application_status"] == "submitted"

    assert data["date_of_birth"] == "1995-05-10"


def test_update_application_not_found(api_client):
    response = api_client.put(
        "/applications/99999",
        json={
            "applicant_name": "Updated Applicant",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found."


def test_update_application_invalid_status(api_client):
    create_response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    application_id = create_response.json()["id"]

    response = api_client.put(
        f"/applications/{application_id}",
        json={
            "application_status": "invalid_status",
        },
    )

    assert response.status_code == 422


def test_update_application_blank_name(api_client):
    create_response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    application_id = create_response.json()["id"]

    response = api_client.put(
        f"/applications/{application_id}",
        json={
            "applicant_name": "   ",
        },
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# DELETE APPLICATION
# ---------------------------------------------------------

def test_delete_application_success(api_client):
    create_response = api_client.post(
        "/applications",
        json=VALID_APPLICATION,
    )

    application_id = create_response.json()["id"]

    delete_response = api_client.delete(
        f"/applications/{application_id}",
    )

    assert delete_response.status_code == 200

    assert delete_response.json() == {
        "message": "Application deleted successfully.",
        "application_id": application_id,
    }

    get_response = api_client.get(
        f"/applications/{application_id}",
    )

    assert get_response.status_code == 404


def test_delete_application_not_found(api_client):
    response = api_client.delete("/applications/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Application not found."


# ---------------------------------------------------------
# DOCUMENT TEST FIXTURE
# ---------------------------------------------------------

def create_test_document(api_client):
    from app.database.database import get_db

    db_generator = api_client.app.dependency_overrides[get_db]()
    db = next(db_generator)

    document = Document(
        filename="test_passport.pdf",
        document_type="Passport",
        confidence=95,
        extracted_fields={
            "name": "Test Applicant",
            "date_of_birth": "1995-05-10",
        },
        validation={
            "is_complete": True,
            "missing_fields": [],
            "warnings": [],
        },
        ocr_text="Sample passport OCR text.",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    document_id = document.id

    try:
        db_generator.close()
    finally:
        db.close()

    return document_id


# ---------------------------------------------------------
# GET ALL DOCUMENTS
# ---------------------------------------------------------

def test_get_all_documents_empty(api_client):
    response = api_client.get("/documents")

    assert response.status_code == 200
    assert response.json() == []


def test_get_all_documents(api_client):
    document_id = create_test_document(api_client)

    response = api_client.get("/documents")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["id"] == document_id
    assert data[0]["filename"] == "test_passport.pdf"
    assert data[0]["document_type"] == "Passport"


# ---------------------------------------------------------
# GET DOCUMENT BY ID
# ---------------------------------------------------------

def test_get_document_by_id(api_client):
    document_id = create_test_document(api_client)

    response = api_client.get(
        f"/documents/{document_id}",
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == document_id
    assert data["filename"] == "test_passport.pdf"
    assert data["document_type"] == "Passport"
    assert data["confidence"] == 95

    assert data["fields"]["name"] == "Test Applicant"
    assert data["fields"]["date_of_birth"] == "1995-05-10"

    assert data["validation"]["is_complete"] is True
    assert data["validation"]["missing_fields"] == []
    assert data["validation"]["warnings"] == []

    assert data["extracted_text"] == "Sample passport OCR text."


def test_get_document_not_found(api_client):
    response = api_client.get("/documents/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


# ---------------------------------------------------------
# UPDATE DOCUMENT
# ---------------------------------------------------------

def test_update_document_success(api_client):
    document_id = create_test_document(api_client)

    response = api_client.put(
        f"/documents/{document_id}",
        json={
            "document_type": "Address Proof",
            "extracted_fields": {
                "name": "Updated Applicant",
                "address": "New Delhi",
            },
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == document_id
    assert data["document_type"] == "Address Proof"
    assert data["fields"]["name"] == "Updated Applicant"
    assert data["fields"]["address"] == "New Delhi"


def test_update_document_not_found(api_client):
    response = api_client.put(
        "/documents/99999",
        json={
            "document_type": "Address Proof",
            "extracted_fields": {
                "name": "Test Applicant",
            },
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


def test_update_document_invalid_request(api_client):
    document_id = create_test_document(api_client)

    response = api_client.put(
        f"/documents/{document_id}",
        json={
            "document_type": "Address Proof",
            "extracted_fields": {
                "name": 123,
            },
        },
    )

    assert response.status_code == 422


# ---------------------------------------------------------
# DELETE DOCUMENT
# ---------------------------------------------------------

def test_delete_document_success(api_client):
    document_id = create_test_document(api_client)

    response = api_client.delete(
        f"/documents/{document_id}",
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": "Document deleted successfully.",
    }

    get_response = api_client.get(
        f"/documents/{document_id}",
    )

    assert get_response.status_code == 404


def test_delete_document_not_found(api_client):
    response = api_client.delete("/documents/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


# ---------------------------------------------------------
# DOCUMENT UPLOAD VALIDATION TESTS
# ---------------------------------------------------------

def test_upload_rejects_invalid_extension(api_client):
    response = api_client.post(
        "/upload",
        files={
            "file": (
                "document.pdf",
                b"sample content",
                "application/pdf",
            ),
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Only JPG, JPEG and PNG files are allowed."
    )


def test_upload_rejects_empty_file(api_client):
    response = api_client.post(
        "/upload",
        files={
            "file": (
                "empty.jpg",
                b"",
                "image/jpeg",
            ),
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Uploaded file is empty."
    )


def test_upload_rejects_oversized_file(api_client):
    oversized_content = b"x" * (MAX_FILE_SIZE + 1)

    response = api_client.post(
        "/upload",
        files={
            "file": (
                "large.jpg",
                oversized_content,
                "image/jpeg",
            ),
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "File size must not exceed 5 MB."
    )


def test_upload_rejects_invalid_image_content(api_client):
    response = api_client.post(
        "/upload",
        files={
            "file": (
                "fake.jpg",
                b"This is not a real image.",
                "image/jpeg",
            ),
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Uploaded file is not a valid image."
    )


def test_upload_rejects_extension_format_mismatch(api_client):
    png_content = create_test_image("PNG")

    response = api_client.post(
        "/upload",
        files={
            "file": (
                "document.jpg",
                png_content,
                "image/jpeg",
            ),
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "File extension does not match the actual image format."
    )


# ---------------------------------------------------------
# DOCUMENT UPLOAD SUCCESS TEST
# ---------------------------------------------------------

def test_upload_success(api_client, monkeypatch):
    import app.main as main_module

    def mock_extract_text(image_path):
        return (
            "Name: Test Applicant\n"
            "Date of Birth: 1995-05-10"
        )

    def mock_extract_document_information(
        image_path,
        extracted_text,
    ):
        return {
            "document_type": "Passport",
            "confidence": 95,
            "fields": {
                "name": "Test Applicant",
                "date_of_birth": "1995-05-10",
            },
            "validation": {
                "is_complete": True,
                "missing_fields": [],
                "warnings": [],
            },
        }

    monkeypatch.setattr(
        main_module,
        "extract_text",
        mock_extract_text,
    )

    monkeypatch.setattr(
        main_module,
        "extract_document_information",
        mock_extract_document_information,
    )

    response = api_client.post(
        "/upload",
        files={
            "file": (
                "test_passport.jpg",
                create_test_image("JPEG"),
                "image/jpeg",
            ),
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] > 0
    assert data["filename"] == "test_passport.jpg"
    assert data["document_type"] == "Passport"
    assert data["confidence"] == 95

    assert data["fields"]["name"] == "Test Applicant"
    assert data["fields"]["date_of_birth"] == "1995-05-10"

    assert data["validation"]["is_complete"] is True
    assert data["validation"]["missing_fields"] == []
    assert data["validation"]["warnings"] == []

    assert "Test Applicant" in data["extracted_text"]
    assert "upload_time" in data
