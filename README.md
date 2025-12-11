# **Intellex – AI Knowledge Base Chatbot (iOS + Backend)**  
A complete Retrieval-Augmented Generation (RAG) system that allows users to upload documents, chat with an AI assistant, and get answers grounded strictly in their uploaded content.

Built for the Hackathon — with ❤️.

---

## 🚀 What is Intellex?

Intellex is a two-part AI knowledge system:

### **1️⃣ iOS App (Frontend)**
- Built using Swift & SwiftUI  
- Clean chat interface  
- Upload PDFs/TXT files from iOS  
- Ask questions and receive cited answers  
- Secure communication with the backend  

### **2️⃣ FastAPI Backend (RAG Engine)**
- Extracts text from uploaded documents  
- Splits text into optimized chunks  
- Generates embeddings  
- Stores vectors using FAISS  
- Retrieves relevant context  
- Generates grounded answers using GPT-4o-mini  

Together, the system behaves like a **private ChatGPT trained on your documents**.

---

## 🌟 Features

### **📱 iOS App**
- Document picker (PDF/TXT)  
- Chat interface  
- Real-time responses (optional streaming)  
- Clean UI with message bubbles  
- Shows sources/citations  
- Strong error handling  

### **🧠 Backend**
- PDF/TXT text extraction  
- Token-based intelligent chunking  
- Local or OpenAI embeddings  
- FAISS vector store for fast search  
- Grounded LLM responses  
- Citations for transparency  
- Logging, validation, and error handling  

---

## 🏗️ Architecture
iOS App (SwiftUI)
│
▼
FastAPI Backend (Upload + Chat APIs)
│
▼
Document Processing → Embeddings → FAISS Vector Store
│
▼
GPT-4o-mini (LLM)
---

## 📁 Project Structure
Intellex/
├── ios-app/               # Swift iOS application
│   ├── Views/
│   ├── Networking/
│   └── Models/
│
└── Backend/
├── app/
│   ├── main.py
│   ├── api/           # Upload & chat endpoints
│   ├── models/        # Request/response schemas
│   ├── services/      # Document & RAG logic
│   └── utils/         # Embeddings, FAISS, logging
├── uploads/
├── vector_store/
├── logs/
├── run.py
└── requirements.txt
---

## 🧩 How Intellex Works

### **1️⃣ Upload Document (via iOS)**  
User selects a PDF/TXT file → app sends it to the backend.

### **2️⃣ Backend Processing**
- Extracts text  
- Splits into chunks (500 tokens, 100 overlap)  
- Generates embeddings  
- Stores them in FAISS  

### **3️⃣ Ask Questions**
- User types a query  
- Backend embeds it → finds relevant chunks  
- Constructs a context-aware prompt  
- GPT-4o-mini generates grounded answers  
- Returns citations from used chunks  

---

## 📡 API Endpoints

### **Health Check**
GET /api/v1/health
### **Upload Document**
POST /api/v1/upload
### **Chat Query**
POST /api/v1/chat
### **Vector Store Stats**
GET /api/v1/stats
### **Clear Vector Store**
DELETE /api/v1/clear
---

## ⚙️ Backend Setup Guide

### **1. Install dependencies**
```bash
cd Backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
2. Environment Variables

Create .env:
OPENAI_API_KEY=your_api_key_here
CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K_CHUNKS=3
LLM_MODEL=gpt-4o-mini
3. Run Server
python3 run.py
## 📱 iOS App Overview

### **Networking**
- Uses `URLSession`
- Uploads files as multipart/form-data  
- Sends chat messages as JSON  
- Handles API errors gracefully  
- Clean separation using service classes  

### **Main Swift Files**
UploadService.swift
ChatService.swift
MessageModel.swift
ChatView.swift
FilePicker.swift
### **UI**
- Document Picker screen  
- Chat View with message bubbles  
- Loading indicators  
- Error popups  
- Smooth transitions and clean layout  

---

## 🔒 Security Highlights
- File type validation  
- File size limits  
- Sanitized LLM prompting  
- Environment-based secrets  
- Strong logging  
- CORS rules  
- Separation of app and backend through clean APIs  

---

## 🚀 Future Enhancements
- User authentication  
- Document-level access control  
- DOCX & Markdown support  
- Chat history persistence  
- Streaming answers on iOS  
- Semantic chunking  
- Multi-user workspace  
- Dark mode for the iOS app  
- Offline mode (local embedding model in future)  

**Built with ❤️ for the Hackathon**
