# Intellex - AI Knowledge Base Chatbot Backend

A production-ready RAG (Retrieval-Augmented Generation) backend system that enables users to upload documents and ask questions with AI-powered answers grounded in the uploaded content.

## 🎯 Features

- **Document Upload & Processing**: Support for PDF and TXT files with automatic text extraction
- **Intelligent Chunking**: Token-based text chunking with overlap for optimal context retrieval
- **Semantic Search**: FAISS-based vector store for fast similarity search
- **RAG Pipeline**: Retrieval-Augmented Generation ensuring answers are grounded in source documents
- **Chat Interface**: RESTful API for natural language queries with citation support
- **Production Ready**: Comprehensive error handling, logging, input validation, and security

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         iOS Client                               │
└────────────────────────────┬────────────────────────────────────┘
                              │ HTTP/REST
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend Server                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              API Routes (/api/v1)                        │   │
│  │  • POST /upload  • POST /chat  • GET /health            │   │
│  └──────────────┬───────────────────────┬──────────────────┘   │
│                 │                       │                       │
│                 ▼                       ▼                       │
│  ┌──────────────────────┐  ┌──────────────────────────────┐   │
│  │ Document Service     │  │      RAG Service              │   │
│  │ • Extract text       │  │  • Retrieve context           │   │
│  │ • Chunk documents    │  │  • Generate answers           │   │
│  └──────────┬───────────┘  └───────────┬──────────────────┘   │
│             │                          │                       │
└─────────────┼──────────────────────────┼───────────────────────┘
              │                          │
              ▼                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Processing Layer                             │
│  ┌──────────────┐  ┌──────────────┐  ┌─────────────────────┐  │
│  │ Document     │  │ Embedding    │  │ Vector Store        │  │
│  │ Processor    │  │ Generator    │  │ (FAISS)             │  │
│  │ • PDF/TXT    │  │ • Local/     │  │ • L2 Search         │  │
│  │ • Chunking   │  │   OpenAI     │  │ • Metadata Store    │  │
│  └──────────────┘  └──────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LLM Integration                              │
│                    (OpenAI GPT-4o-mini)                         │
└─────────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
Backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # API endpoints
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── document_service.py # Document ingestion
│   │   └── rag_service.py      # RAG pipeline
│   └── utils/
│       ├── __init__.py
│       ├── logger.py            # Logging configuration
│       ├── file_utils.py        # File handling
│       ├── document_processor.py # Text extraction & chunking
│       ├── embeddings.py        # Embedding generation
│       └── vector_store.py      # FAISS vector store
├── uploads/                     # Uploaded documents (gitignored)
├── vector_store/                # FAISS indices (gitignored)
├── logs/                        # Application logs (gitignored)
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore
├── run.py                       # Server startup script
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- OpenAI API key (for LLM)
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   cd Backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_api_key_here
   ```

5. **Run the server**
   ```bash
   python3 run.py
   ```
   
   Or using uvicorn directly:
   ```bash
   python3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
   
   **Note:** On macOS, use `python3` instead of `python`

6. **Access the API**
   - API Base URL: `http://localhost:8000`
   - Interactive Docs: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

## 📡 API Endpoints

### Health Check
```http
GET /api/v1/health
```
Returns server status and vector store statistics.

### Upload Document
```http
POST /api/v1/upload
Content-Type: multipart/form-data

file: <PDF or TXT file>
```
Uploads and processes a document. Returns chunk count and status.

**Response:**
```json
{
  "message": "Document uploaded and processed successfully",
  "filename": "document.pdf",
  "chunks_created": 15,
  "total_chunks": 15,
  "status": "success"
}
```

### Chat (Ask Questions)
```http
POST /api/v1/chat
Content-Type: application/json

{
  "query": "What is the main topic of the document?",
  "chat_history": []
}
```
Asks a question about uploaded documents.

**Response:**
```json
{
  "answer": "The main topic is...",
  "citations": [
    {
      "source": "document.pdf",
      "chunk_id": "document.pdf_chunk_0",
      "text_excerpt": "...",
      "similarity_score": 0.85
    }
  ],
  "num_sources": 3,
  "query": "What is the main topic?",
  "message": "success"
}
```

### Get Statistics
```http
GET /api/v1/stats
```
Returns vector store statistics.

### Clear Vector Store
```http
DELETE /api/v1/clear
```
Clears all documents from the vector store.

## 🔧 Configuration

Edit `.env` file to customize:

```env
# Server
HOST=0.0.0.0
PORT=8000

# File Upload
MAX_FILE_SIZE_MB=10
CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K_CHUNKS=3

# Embedding Model
EMBEDDING_MODEL=local  # or 'openai'
LOCAL_EMBEDDING_MODEL=all-MiniLM-L6-v2

# LLM
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.1
```

## 🧪 Testing the API

### Option 1: Interactive Test Script (Recommended)

The easiest way to test the backend:

```bash
# Start the server first (in one terminal)
python3 run.py

# Then run the interactive test script (in another terminal)
python3 test_interactive.py path/to/your/document.pdf
```

This will:
1. Upload your document
2. Enter interactive mode where you can ask questions
3. Show formatted answers with citations

**Example:**
```bash
python3 test_interactive.py my_document.pdf
# Then type questions like:
# ❓ Your question: What is this document about?
# ❓ Your question: Summarize the main points
# ❓ Your question: exit  # to quit
```

### Option 2: Simple Test Script

```bash
python3 test_api.py path/to/document.pdf
```

This runs automated tests with sample questions.

### Option 3: Using cURL

**Upload a document:**
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@document.pdf"
```

**Ask a question:**
```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this document about?"}'
```

### Option 4: Using Python

```python
import requests

# Upload
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/upload",
        files={"file": f}
    )
print(response.json())

# Chat
response = requests.post(
    "http://localhost:8000/api/v1/chat",
    json={"query": "What is the main topic?"}
)
print(response.json())
```

### Option 5: Interactive API Docs

Visit `http://localhost:8000/docs` for Swagger UI where you can test all endpoints directly in your browser.

## 🔒 Security Features

- ✅ Environment variable management (no hardcoded keys)
- ✅ File type validation (PDF, TXT only)
- ✅ File size limits
- ✅ Input sanitization
- ✅ Comprehensive error handling
- ✅ Request logging

## 📊 RAG Pipeline Flow

1. **Document Ingestion**:
   - Extract text from PDF/TXT
   - Split into chunks (500 tokens, 100 overlap)
   - Generate embeddings
   - Store in FAISS vector index

2. **Query Processing**:
   - User submits question
   - Generate query embedding
   - Search vector store (top-k chunks)
   - Construct prompt with context
   - Generate answer using LLM
   - Return answer with citations

## 🛠️ Technology Stack

- **Framework**: FastAPI
- **Document Processing**: pdfplumber, pypdf
- **Text Chunking**: tiktoken
- **Embeddings**: sentence-transformers (local) or OpenAI
- **Vector Store**: FAISS
- **LLM**: OpenAI GPT-4o-mini
- **Validation**: Pydantic
- **Logging**: Python logging

## 📝 Logging

Logs are written to:
- Console (INFO level)
- `logs/YYYYMMDD.log` (DEBUG level)

## 🚢 Deployment

### Local Development
```bash
python3 run.py
```

### Production (using Gunicorn)
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🐛 Troubleshooting

**Issue**: Import errors
- **Solution**: Ensure virtual environment is activated and dependencies are installed

**Issue**: OpenAI API errors
- **Solution**: Check `.env` file has correct `OPENAI_API_KEY`

**Issue**: FAISS installation fails
- **Solution**: Use `faiss-cpu` (included in requirements.txt)

**Issue**: PDF extraction fails
- **Solution**: Ensure pdfplumber is installed and PDF is not corrupted

## 📈 Future Enhancements

- [ ] Support for multiple document formats (DOCX, MD)
- [ ] Persistent chat history with database
- [ ] User authentication and document ownership
- [ ] Advanced chunking strategies (semantic chunking)
- [ ] Multi-query retrieval
- [ ] Streaming responses
- [ ] Document deletion
- [ ] Export chat history

## 📄 License

This project is developed for the hackathon.

## 👥 Team

Backend development for Intellex AI Knowledge Base Chatbot.

---

**Built with ❤️ for the Hackathon**

