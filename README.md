
# NagrikAI — AI-Powered Bureaucracy Assistant

### Intelligent Document Processing | Generative AI | RAG | Workflow Automation

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?logo=react)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql)
![Gemini](https://img.shields.io/badge/Google-Gemini_AI-4285F4?logo=google)
![RAG](https://img.shields.io/badge/AI-RAG-purple)
![OCR](https://img.shields.io/badge/OCR-EasyOCR-orange)
![Tests](https://img.shields.io/badge/Local_Tests-81_Passed-brightgreen)
![Deployment](https://img.shields.io/badge/Deployment-Live-success)

## Project Overview

NagrikAI is an end-to-end AI-powered bureaucracy assistance platform designed to simplify government documentation, information retrieval and application management through intelligent automation.

The platform combines Optical Character Recognition (OCR), Large Language Models (LLMs), Retrieval-Augmented Generation (RAG), semantic search, rule-based validation and full-stack software engineering to provide structured, context-aware citizen assistance.

The current implementation focuses on Indian passport services, with a modular architecture designed to support additional government services in the future.

---

## Live Deployment

| Component | Platform | Link |
|---|---|---|
| Frontend | Vercel | [Launch NagrikAI](https://nagrik-ai-ai-powered-bureaucracy-as.vercel.app) |
| Backend | SkyHost | [Backend API](https://nagrikai-ai-powered-bureaucracy-assistan.skyhost.tech) |
| API Documentation | Swagger UI | [Explore REST APIs](https://nagrikai-ai-powered-bureaucracy-assistan.skyhost.tech/docs) |
| Database | Neon PostgreSQL | Cloud-hosted relational database |

> NagrikAI is a deployed academic prototype. Please use synthetic or demonstration data only. Do not upload real passports, identity documents or confidential personal information.

---

## 🎥 Live Project Demonstration

Watch NagrikAI in action, showcasing its deployed interface,
AI-powered citizen assistance, RAG-based information retrieval,
and application management workflows.

[▶ Watch the Full Demo Video on LinkedIn](https://lnkd.in/p/dNkcS35U)

[🌐 Explore the Live Application](https://nagrik-ai-ai-powered-bureaucracy-as.vercel.app)

---

## Problem Statement

Government documentation processes frequently involve:

- Complex eligibility criteria and documentation requirements.
- Fragmented information across government portals.
- Manual document verification and information extraction.
- Difficulty identifying missing or incomplete documents.
- Limited centralized application management.
- Potential misinformation from unverified information sources.

NagrikAI addresses these challenges by integrating document intelligence, verified knowledge retrieval and structured workflow management into a unified digital platform.

---

## Key Features

### 1. Retrieval-Augmented Generation (RAG)

- Knowledge-grounded passport question answering.
- Semantic retrieval using vector embeddings.
- Cosine similarity-based relevance scoring.
- Category-specific retrieval thresholds.
- Verified government knowledge sources.
- Source attribution and similarity scores.
- Context-constrained LLM response generation.
- Rejection of unsupported and out-of-scope queries.

### 2. Optical Character Recognition (OCR)

- Text extraction from uploaded document images.
- EasyOCR integration.
- CPU-based OCR processing.
- JPG, JPEG and PNG support.
- Image content and file extension validation.
- Maximum upload size of 5 MB.
- Lazy OCR model initialization.

### 3. AI-Powered Document Intelligence

- Gemini-powered document classification.
- Structured information extraction.
- OCR-assisted multimodal document understanding.
- Document completeness assessment.
- Missing-field identification.
- Validation warnings.
- Confidence-based extraction output.

### 4. Smart Passport Document Checklist

- Rule-based document requirement generation.
- Present address proof guidance.
- Date of birth proof guidance.
- Non-ECR eligibility-related requirements.
- Conditional documentation requirements.
- Structured application assistance.

### 5. Application Management

- Create, retrieve, update and delete applications.
- Application status tracking.
- Search and filtering.
- Centralized application dashboard.
- Persistent relational database storage.

### 6. Document Management

- Document upload and processing.
- Structured extracted-field storage.
- Document classification and validation records.
- Document retrieval, editing and deletion.

### 7. Trust-Aware AI

- Verified knowledge source integration.
- Semantic relevance thresholds.
- Source-grounded answer generation.
- Unsupported query rejection.
- Explicit fallback responses when sufficient information is unavailable.
- Hallucination mitigation through retrieval and prompt constraints.

---

## System Architecture

```mermaid
flowchart TD
    U[Citizen / User] --> F[React Frontend - Vercel]
    F --> A[FastAPI REST API - SkyHost]

    A --> R[RAG Question Answering]
    A --> O[Document Processing]
    A --> W[Application Management]
    A --> C[Passport Checklist Engine]

    R --> E[Gemini Embeddings]
    E --> S[Semantic Retrieval]
    S --> K[Verified Knowledge Base]
    K --> G[Gemini LLM]
    G --> Q[Source-Grounded Response]

    O --> V[Image Validation]
    V --> OCR[EasyOCR]
    OCR --> D[Gemini Document Intelligence]
    D --> X[Structured Extraction and Validation]

    X --> DB[(Neon PostgreSQL)]
    W --> DB
    K <--> DB

    Q --> A
    C --> A
    A --> F
```

---

## RAG Pipeline

The Retrieval-Augmented Generation pipeline is designed to provide passport-related assistance grounded in verified government knowledge.

```mermaid
flowchart TD
    A[User Question] --> B[Query Normalization]
    B --> C{Supported Domain?}

    C -->|No| D[Safe Fallback Response]
    C -->|Yes| E[Category Detection]

    E --> F[Generate Query Embedding]
    F --> G[Cosine Similarity Search]
    G --> H{Relevant Context Found?}

    H -->|No| D
    H -->|Yes| I[Retrieve Verified Knowledge Chunks]

    I --> J[Construct Context-Grounded Prompt]
    J --> K[Gemini LLM]
    K --> L[Answer with Source Attribution]
```

### RAG Configuration

| Parameter | Implementation |
|---|---|
| Embedding model | Gemini Embedding 001 |
| Embedding dimensions | 768 |
| Retrieval method | Semantic similarity search |
| Similarity metric | Cosine similarity |
| Knowledge storage | PostgreSQL |
| Standard relevance threshold | 0.62 |
| Document checklist threshold | 0.70 |
| Response generation | Google Gemini |
| Knowledge sources | 5 |
| Total knowledge chunks | 26 |

---

## Verified Knowledge Base

The knowledge base contains curated passport-related information from official Passport Seva resources.

| Knowledge Category | Chunks |
|---|---:|
| Proof of Present Address | 2 |
| Proof of Date of Birth | 3 |
| Non-ECR Eligibility and Documents | 9 |
| Fresh Application and Reissue Process | 5 |
| Fresh Passport Documents for Adults | 7 |
| **Total** | **26** |

**Source Authority:** Ministry of External Affairs, Government of India.

**Official Reference:** [Passport Seva](https://www.passportindia.gov.in/)

---

## Intelligent Document Processing Pipeline

```mermaid
flowchart LR
    A[Document Upload] --> B[File Validation]
    B --> C[EasyOCR]
    C --> D[Gemini AI]
    D --> E[Document Classification]
    E --> F[Structured Extraction]
    F --> G[Validation]
    G --> H[PostgreSQL Storage]
    H --> I[Frontend Response]
```

The document processing pipeline combines OCR-based text extraction with LLM-assisted document understanding.

Extracted information is returned in a structured format containing:

- Document type.
- Extracted fields.
- Model-reported confidence.
- Missing fields.
- Validation warnings.
- Extracted OCR text.
- Document metadata.

Model-reported confidence should not be interpreted as independently measured extraction accuracy.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Generative AI | Google Gemini |
| AI Architecture | Retrieval-Augmented Generation |
| OCR | EasyOCR, PyTorch, TorchVision |
| Information Retrieval | Vector Embeddings, Cosine Similarity |
| Image Processing | Pillow, OpenCV |
| Backend | FastAPI, Uvicorn |
| API Validation | Pydantic |
| ORM | SQLAlchemy |
| Production Database | PostgreSQL, Neon |
| Development Database | SQLite |
| Frontend | React.js, Vite |
| Styling | Tailwind CSS |
| Testing | Pytest |
| Code Quality | Ruff |
| Version Control | Git, GitHub |
| Frontend Hosting | Vercel |
| Backend Hosting | SkyHost |

---

## Database Architecture

NagrikAI uses a relational database architecture with SQLAlchemy ORM and PostgreSQL for cloud-hosted data persistence.

### Core Database Tables

| Table | Purpose |
|---|---|
| documents | Document metadata, extracted fields and validation records |
| applications | Passport application records and status |
| application_documents | Application-document relationships |
| knowledge_sources | Verified government knowledge source metadata |
| knowledge_chunks | Knowledge text and semantic embeddings |

SQLite is supported for local development, while PostgreSQL is used in the deployed environment.

---

## API Documentation

The backend provides RESTful APIs through FastAPI with interactive Swagger documentation.

### Application Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Backend health response |
| POST | /applications | Create application |
| GET | /applications | Retrieve all applications |
| GET | /applications/{id} | Retrieve application |
| PUT | /applications/{id} | Update application |
| DELETE | /applications/{id} | Delete application |

### Document Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /upload | Upload and process document |
| GET | /documents | Retrieve all documents |
| GET | /documents/{id} | Retrieve document |
| PUT | /documents/{id} | Update document |
| DELETE | /documents/{id} | Delete document |

### AI and Passport Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /passport/ask | RAG-powered question answering |
| POST | /passport/checklist | Generate passport document checklist |

### Example RAG Request

```json
{
  "question": "What documents are accepted as proof of present address for an Indian passport?"
}
```

The response includes the generated answer, retrieved source information, source authority, similarity score and retrieved chunk count.

Explore the complete API:

[Interactive Swagger Documentation](https://nagrikai-ai-powered-bureaucracy-assistan.skyhost.tech/docs)

---

## Testing and Evaluation

The application has undergone local automated testing, API validation, retrieval evaluation and deployment verification.

### Automated Testing

| Component | Status |
|---|---|
| Local automated test suite | 81 tests passed |
| API endpoint testing | Passed locally |
| Document upload validation | Passed locally |
| Retrieval integration testing | Passed locally |
| Embedding and similarity testing | Passed locally |
| Unsupported query handling | Passed locally |
| Ruff code quality checks | Passed before final CORS change |
| Frontend production build | Successful |
| PostgreSQL cloud connectivity | Verified |
| Live RAG response | Verified |
| Frontend-backend connectivity | Verified |
| Cloud OCR performance | Pending validation |

### Sample Live Retrieval Evaluation

| Metric | Observed Result |
|---|---|
| Query category | Proof of Present Address |
| HTTP response | 200 OK |
| Source similarity score | 0.8884 |
| Retrieved chunks | 2 |
| Address proof documents returned | 12 |
| Source attribution | Present |

These results represent observed test cases and are not a comprehensive benchmark of overall model accuracy.

---

## Project Structure

```text
NagrikAI/
│
├── app/
│   ├── core/
│   ├── crud/
│   ├── database/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── tests/
├── requirements.txt
├── requirements-production.txt
├── pyproject.toml
├── pytest.ini
├── .gitignore
└── README.md
```

---

## Local Installation

### Prerequisites

- Python 3.10 or compatible environment.
- Node.js and npm compatible with the frontend dependencies.
- Git.
- Google Gemini API key.

### 1. Clone the Repository

```bash
git clone https://github.com/VidhiTiwari18/NagrikAI-AI-Powered-Bureaucracy-Assistant.git
cd NagrikAI-AI-Powered-Bureaucracy-Assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install Backend Dependencies

```bash
python -m pip install -r requirements.txt
```

A CPU-specific production dependency file is also available for compatible deployment environments.

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
GEMINI_API_KEY=your_gemini_api_key
```

For PostgreSQL deployment, configure `DATABASE_URL` in the backend environment.

```env
DATABASE_URL=postgresql://username:password@hostname/database
```

When `DATABASE_URL` is not configured, the application defaults to SQLite for local development.

Never commit API keys, database passwords or `.env` files to GitHub.

### 5. Initialize the Knowledge Base

Run the ingestion scripts:

```bash
python -m app.services.ingest_passport_knowledge
python -m app.services.ingest_passport_dob
python -m app.services.ingest_passport_nonecr
python -m app.services.ingest_passport_application
python -m app.services.ingest_passport_fresh_documents
```

### 6. Start the Backend

```bash
uvicorn app.main:app --reload
```

Backend:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

### 7. Start the Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

http://localhost:5173

---

## Running Tests

```bash
python -m pytest -v
```

Run code quality checks:

```bash
python -m ruff check .
```

Generate the frontend production build:

```bash
cd frontend
npm run build
```

---

## Cloud Deployment Architecture

```mermaid
flowchart LR
    U[User Browser] --> V[Vercel - React Frontend]
    V -->|HTTPS REST API| S[SkyHost - FastAPI Backend]
    S -->|SQLAlchemy| N[(Neon PostgreSQL)]
    S -->|AI Requests| G[Google Gemini API]
    S --> O[EasyOCR Processing]
```

### Deployment Highlights

- Independently hosted frontend and backend.
- Persistent cloud PostgreSQL database.
- Environment-based API configuration.
- Backend-only API credentials.
- Explicit CORS origin configuration.
- CPU-oriented backend dependencies.
- Lazy OCR initialization.
- Interactive API documentation.
- Git-based deployment workflow.

---

## Security and Responsible AI Considerations

The current implementation includes:

- Environment-based secret management.
- File size and image format validation.
- Explicit CORS origin configuration.
- Verified knowledge retrieval.
- Unsupported query handling.
- Structured validation warnings.
- Context-constrained AI generation.

### Current Limitations

NagrikAI is an academic prototype and is not intended for processing sensitive production data.

- Authentication and role-based access control require further implementation.
- Public API endpoints should not be used for real identity documents.
- Document retention and privacy controls require further development.
- OCR performance depends on image quality and available computing resources.
- Cloud OCR performance has not been fully validated.
- AI-generated responses may contain inaccuracies.
- Free hosting resources may impose availability and performance limitations.
- The current knowledge base is limited to selected Indian passport services.

---

## Future Scope

- Secure user authentication and authorization.
- Role-based access control.
- Privacy-preserving document storage.
- Multilingual OCR and citizen assistance.
- Expansion to additional government services.
- Automated knowledge base updates.
- Advanced retrieval and reranking techniques.
- Larger-scale RAG and OCR evaluation.
- Application deadline reminders.
- Monitoring, logging and operational analytics.
- Scalability and performance optimization.

---

## Developer

### Vidhi Tiwari

B.Tech — Computer Science and Information Technology  
Symbiosis University of Applied Sciences, Indore  
Batch 2023–2027

Interests: Generative AI, Intelligent Automation, AI Engineering, Software Engineering and Digital Transformation.

- [LinkedIn](https://www.linkedin.com/in/vidhitiwari1/)
- [GitHub](https://github.com/VidhiTiwari18)
- [Portfolio](https://meek-cassata-11cd2b.netlify.app)

---

## Acknowledgements

- Ministry of External Affairs, Government of India.
- Passport Seva — official passport information resources.
- Google Gemini.
- EasyOCR and the open-source developer community.

---

## Disclaimer

NagrikAI is an independent academic project and is not affiliated with or endorsed by the Government of India or Passport Seva.

The platform provides informational assistance and does not approve, reject or officially verify government applications or identity documents.

Users should consult official government authorities for final requirements and eligibility decisions.

---

**NagrikAI — Simplifying Bureaucracy Through Artificial Intelligence.**
