# DocuMind AI

### AI-Powered Document Question Answering System

DocuMind AI is a backend application that allows users to upload PDF documents and ask questions based on their content using Retrieval-Augmented Generation (RAG).

The application extracts text from uploaded PDFs, splits it into smaller chunks, generates vector embeddings, and stores them in ChromaDB. When a user asks a question, the system retrieves relevant document content and uses Google's Gemini API to generate a context-based answer.

## Key Features

- **User Authentication:** User registration and login using JWT authentication.
- **PDF Upload:** Upload PDF documents with file-size validation.
- **Document Processing:** Extract text from PDF documents and split it into manageable chunks.
- **Text Embeddings:** Generate semantic embeddings using Sentence Transformers.
- **Vector Storage:** Store and retrieve document embeddings using ChromaDB.
- **AI-Powered Question Answering:** Generate answers using Google Gemini based on retrieved document content.
- **Document Ownership:** Restrict document access to the authenticated owner.
- **Chat History:** Maintain question-and-answer history for documents.
- **API Documentation:** Interactive API documentation through Swagger UI.
- **Automated Testing:** Test application functionality using Pytest.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| AI / LLM | Google Gemini API |
| Embedding Model | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector Database | ChromaDB |
| PDF Processing | PyPDF |
| Testing | Pytest |
| API Testing | Swagger UI |

## System Architecture

The application follows a modular backend architecture.

1. **Authentication Layer:** Handles user registration, login and JWT verification.
2. **API Layer:** Provides endpoints for document management, chat and question answering