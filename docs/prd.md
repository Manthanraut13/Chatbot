# Product Requirements Document (PRD)
# Simple Local RAG Chatbot for Notes and Question Banks

## 1. Overview

### 1.1 Project Name
Simple Local RAG Chatbot

### 1.2 Purpose
Build a beginner-friendly Retrieval-Augmented Generation (RAG) chatbot that runs locally and answers questions from uploaded study materials such as notes, PDFs, and question banks. The project should be simple, open-source friendly, and easy for other users to set up on their own systems.

### 1.3 Target Users
- Students preparing for exams
- Learners who want to chat with their notes
- Open-source contributors
- Beginners who want to understand RAG systems

### 1.4 Primary Goal
The chatbot should answer user questions by retrieving relevant chunks from uploaded documents and using an LLM to generate grounded responses based on those retrieved chunks.

---

## 2. Problem Statement

Students usually have scattered notes, solved question banks, and exam material in multiple files. Searching through all of them manually takes time. This project solves that by letting users upload documents and ask natural language questions to get answers quickly from their own content.

---

## 3. Product Vision

A simple local web app where:
1. A user uploads multiple documents.
2. The system ingests and processes the documents.
3. The user asks a question.
4. The chatbot retrieves the most relevant content using hybrid search.
5. The chatbot generates an answer grounded in the uploaded content.
6. The answer is shown in a clean Streamlit interface.

The project should be simple enough to understand, modify, and run locally without a heavy tech stack.

---

## 4. Scope

### 4.1 In Scope
- Upload multiple documents
- Support local file-based ingestion
- Extract text from uploaded files
- Chunk documents into smaller pieces
- Create embeddings using Ollama `nomic-embed-text`
- Store embeddings in FAISS
- Use hybrid retrieval
- Provide local LLM support using Ollama `qwen2.5-coder:1.5b`
- Optional model selection dropdown with Groq support
- Streamlit-based user interface
- Chat interface for asking questions
- Source-based answer generation
- Simple document reset / clear session option
- Open-source documentation for local setup

### 4.2 Out of Scope
- User authentication
- Cloud deployment
- Multi-user database
- Advanced agent workflows
- Fine-tuning
- Complex reranking services
- Enterprise permissions
- Voice input/output
- Mobile app version

---

## 5. Core Features

### 5.1 Document Upload
Users can upload one or more documents containing notes or question banks.

Supported file types initially:
- PDF
- TXT
- Markdown
- DOCX if needed later

### 5.2 Text Extraction
The application should extract text from uploaded files and convert them into a consistent internal format for processing.

### 5.3 Chunking
Documents should be split into smaller chunks for retrieval.

Recommended chunking behavior:
- Chunk size: 500 to 1000 characters or token equivalent
- Overlap: 100 to 150 characters or token equivalent
- Preserve metadata such as filename and page number if available

### 5.4 Embedding Generation
Use Ollama embeddings:
- Model: `nomic-embed-text`
- Purpose: Convert text chunks into vector representations

### 5.5 Vector Store
Use FAISS as the vector database for fast similarity search.

### 5.6 Hybrid Search
The chatbot must use hybrid search, meaning it should combine:
- Vector similarity search
- Keyword-based retrieval

Recommended beginner-friendly implementation:
- FAISS retriever for semantic search
- BM25 retriever for lexical search
- Combine results using an ensemble retriever or weighted scoring

### 5.7 Answer Generation
The chatbot should call the selected LLM and generate an answer using:
- User question
- Retrieved chunks
- Prompt instructions to stay grounded in source content

### 5.8 Model Options
The UI should allow selecting the model provider:
- Local Ollama model: `qwen2.5-coder:1.5b`
- Optional Groq model dropdown

### 5.9 Chat Interface
A simple Streamlit chatbot interface should support:
- Asking questions
- Showing retrieved sources
- Showing generated answers
- Clearing chat history

### 5.10 Basic Document Management
Users should be able to:
- Upload documents
- Rebuild the knowledge base
- Clear uploaded data from the current session

---

## 6. User Stories

### 6.1 Upload and Search
As a user, I want to upload my study notes so that I can ask questions about them later.

### 6.2 Ask Questions
As a user, I want to ask questions in natural language so that I do not need to manually search through all documents.

### 6.3 View Sources
As a user, I want to see which document chunks were used so that I can trust the answer.

### 6.4 Choose Model
As a user, I want to select between local Ollama and Groq models so that I can use the system based on my system availability.

### 6.5 Run Locally
As a user, I want the project to run on my own machine so that I do not depend on external hosted services.

---

## 7. Functional Requirements

### 7.1 Upload Flow
- The system must allow multiple file uploads.
- The system must validate file types before ingestion.
- The system must store uploaded file metadata during the current session.

### 7.2 Ingestion Flow
- The system must extract readable text from each uploaded file.
- The system must clean and normalize the text.
- The system must split the text into chunks.
- The system must generate embeddings for each chunk.
- The system must add vectors to FAISS.

### 7.3 Retrieval Flow
- The system must accept user queries.
- The system must run hybrid retrieval.
- The system must return top relevant chunks from both semantic and keyword search.
- The system must merge and rank results before generation.

### 7.4 Generation Flow
- The system must send retrieved context and question to the LLM.
- The system must generate concise, accurate, and grounded responses.
- The system must avoid hallucinating when the answer is not present in the documents.

### 7.5 UI Flow
- The app must display upload controls.
- The app must display model selection options.
- The app must display the chat interface.
- The app must show answer output and optionally source snippets.

### 7.6 Error Handling
- If no documents are uploaded, the app must show a friendly error.
- If a file cannot be parsed, the app must continue processing other files.
- If the model is unavailable, the app must show a clear error message.
- If retrieval returns nothing relevant, the app must explain that the answer is not found in the uploaded content.

---

## 8. Non-Functional Requirements

### 8.1 Simplicity
The system must remain beginner-friendly and easy to understand.

### 8.2 Local First
The project should work offline or with minimal external dependencies when using Ollama locally.

### 8.3 Performance
The app should answer queries quickly for small to medium document sets.

### 8.4 Maintainability
The codebase should be modular and easy to extend.

### 8.5 Transparency
The system should show retrieved sources or relevant chunks so users can inspect answers.

### 8.6 Portability
The app should be simple to run on Windows, Linux, and macOS with minimal setup differences.

---

## 9. Recommended Tech Stack

### 9.1 Backend / Core
- Python
- LangChain

### 9.2 Vector Database
- FAISS

### 9.3 Embeddings
- Ollama `nomic-embed-text`

### 9.4 Local LLM
- Ollama `qwen2.5-coder:1.5b`

### 9.5 Optional Cloud LLM
- Groq API with model dropdown

### 9.6 Frontend
- Streamlit

### 9.7 Supporting Libraries
- `langchain`
- `langchain-community`
- `faiss-cpu`
- `streamlit`
- `pypdf`
- `python-docx` if DOCX support is added
- `rank-bm25` or LangChain BM25 retriever support
- `python-dotenv`
- `tiktoken` or token-aware chunking utility if needed

---

## 10. Hybrid Search Design

### 10.1 Why Hybrid Search
Hybrid search improves answer quality by combining:
- Semantic understanding from embeddings
- Exact term matching from keyword search

This is especially useful for exam notes and question banks where exact terminology matters.

### 10.2 Retrieval Strategy
1. Convert query into embedding
2. Retrieve semantically similar chunks from FAISS
3. Retrieve keyword-matching chunks using BM25
4. Merge results
5. Deduplicate
6. Rank by combined relevance score
7. Pass top chunks to the LLM

### 10.3 Expected Benefit
- Better recall for exact question wording
- Better semantic matching for paraphrased questions
- More reliable answers on study materials

---

## 11. Prompting Requirements

### 11.1 System Prompt Behavior
The model should:
- Use provided context as the primary source of truth.
- **Elaboration Strategy**: If the context is brief, the model must use its internal knowledge to expand the topic into a full, detailed explanation (at least 2-3 paragraphs).
- **Exam-Ready Focus**: Structure answers with bold headings, bullet points, and clear definitions to make them "study-ready."
- Say “I do not know. The answer is not in the provided documents.” ONLY if the topic is completely absent from context and history.
- Maintain a formal academic tone.

### 11.2 Answer Style
- **Structured**: Uses Markdown headings and lists.
- **Detailed**: Moves beyond simple one-sentence answers to provide deep context.
- **Grounded**: Clearly attributes information to source documents or previous chat history.

---

## 12. Data Flow Requirements

### 12.1 Ingestion Data Flow
Uploaded file → text extraction → cleanup → chunking → embeddings → FAISS storage

### 12.2 Query Data Flow
User question → hybrid retrieval → context assembly → LLM generation → answer display

---

## 13. UI Requirements

### 13.1 Layout
A basic Streamlit page with:
- Title
- File uploader
- Model selector
- Ingest button
- Question input box
- Answer display panel
- Source display area

### 13.2 UX Behavior
- Show upload success messages
- Show ingestion progress
- Disable question answering until documents are indexed
- Clear status when documents are reset

---

## 14. Suggested Project Structure

```bash
rag-chatbot/
│
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   ├── uploads/
│   └── vectorstore/
│
├── src/
│   ├── ingestion.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── retriever.py
│   ├── llm.py
│   ├── prompts.py
│   └── utils.py
│
└── docs/
    ├── PRD.md
    └── WORKFLOW.md