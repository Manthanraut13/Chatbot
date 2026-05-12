
---

```md
# Application Workflow Document
# Simple Local RAG Chatbot

## 1. Purpose

This document explains how the RAG chatbot works internally, step by step, from document upload to final answer generation.

---

## 2. High-Level Workflow

1. User opens the Streamlit app.
2. User uploads notes or question bank files.
3. The app extracts text from the files.
4. The text is cleaned and split into chunks.
5. Chunks are converted into embeddings.
6. Embeddings are stored in FAISS.
7. User asks a question.
8. The system performs hybrid retrieval.
9. Retrieved chunks are sent to the selected LLM.
10. The model generates an answer.
11. The answer is displayed in the UI along with sources.

---

## 3. Detailed Sequence

### Step 1: Launch the App
- User runs the app locally using Streamlit.
- The homepage loads with upload controls and model selection.

### Step 2: Upload Documents
- User uploads one or more files.
- The app checks file type validity.
- Uploaded files are stored temporarily for processing.

### Step 3: Extract Text
- The system reads each file.
- Text is extracted from supported formats.
- If a file has multiple pages, page-level text is collected when possible.

### Step 4: Clean the Text
- Extra spaces are removed.
- Empty lines are normalized.
- Basic formatting noise is reduced.

### Step 5: Chunk the Text
- The document text is split into smaller overlapping chunks.
- Each chunk keeps metadata such as:
  - file name
  - page number if available
  - chunk index

### Step 6: Create Embeddings
- Each chunk is sent to the embedding model.
- Ollama `nomic-embed-text` converts the chunk into a vector.

### Step 7: Build the Vector Store
- All vectors are stored in FAISS.
- FAISS becomes the semantic search layer.

### Step 8: Prepare Keyword Retrieval
- In parallel, the system also prepares a keyword-based retriever.
- BM25 or similar lexical retrieval is used for exact term matching.

### Step 9: User Enters a Question
- The user types a question in the chat box.
- The query is passed to the retrieval layer.

### Step 10: Run Hybrid Search
The system performs two searches:
- Semantic search against FAISS
- Lexical search against BM25

Then it:
- combines results
- removes duplicates
- ranks the chunks
- selects the best context

### Step 11: Build the Prompt
The selected chunks are inserted into a prompt template along with:
- the user question
- instructions to answer only from context
- instructions to avoid hallucination

### Step 12: Call the LLM
- The prompt is sent to the selected model.
- Default local model: `qwen2.5-coder:1.5b`
- Optional alternative: Groq model from dropdown

### Step 13: Generate the Final Answer
- The model reads the retrieved context.
- The model produces a final response.
- If the answer is not in the provided content, the model should say so.

### Step 14: Show Result in UI
- The answer is shown in Streamlit.
- Retrieved chunks or sources are displayed below the answer.
- The user can ask another question or clear the session.

---

## 4. Component-Level Workflow

### 4.1 UI Layer
Responsibilities:
- Accept file uploads
- Accept user queries
- Show model options
- Display answer and sources

### 4.2 Ingestion Layer
Responsibilities:
- Read documents
- Extract text
- Chunk text
- Prepare embeddings
- Save vector index

### 4.3 Retrieval Layer
Responsibilities:
- Run semantic search
- Run keyword search
- Merge results
- Return top relevant chunks

### 4.4 Generation Layer
Responsibilities:
- Build context prompt
- Call the LLM
- Format the final answer

---

## 5. Hybrid Search Flow

### 5.1 Semantic Search
- Convert query into an embedding.
- Compare it with stored chunk embeddings in FAISS.
- Retrieve semantically similar content.

### 5.2 Keyword Search
- Use query words directly.
- Retrieve chunks containing exact terms or close matches.

### 5.3 Merge and Rank
- Combine both result sets.
- Remove duplicate chunks.
- Rank by relevance.
- Use the top chunks for generation.

### 5.4 Why This Matters
For study notes and question banks, some queries depend on exact wording, while others depend on meaning. Hybrid search handles both.

---

## 6. Answer Generation Rules

The model must:
- Use only the retrieved context
- Stay concise unless more detail is needed
- Avoid inventing facts
- Mention uncertainty when context is insufficient
- Prefer study-friendly language

---

## 7. State Management

The app should maintain:
- Uploaded files list
- In-memory chat history
- Current selected model
- Index build status
- Retrieval state

For a beginner version, session state in Streamlit is enough.

---

## 8. Error Handling Workflow

### 8.1 No Files Uploaded
- Show a warning
- Do not allow querying the chatbot

### 8.2 File Parsing Failure
- Skip the problematic file
- Show a helpful error message
- Continue processing other files

### 8.3 Empty Retrieval
- Tell the user the answer was not found in the uploaded content
- Suggest uploading better notes or asking a more specific question

### 8.4 Model Unavailable
- Show a clear model connection error
- Ask the user to check Ollama or Groq configuration

---

## 9. Example End-to-End Flow

### Scenario
A student uploads lecture notes and asks:
“What is the difference between supervised and unsupervised learning?”

### Flow
1. Notes are uploaded.
2. Text is extracted.
3. Documents are chunked.
4. Embeddings are created.
5. FAISS stores vectors.
6. BM25 stores keyword index.
7. The question is asked.
8. Hybrid search finds relevant chunks.
9. The model receives the chunks.
10. The model generates a grounded answer.
11. The answer is shown in the UI.

---

## 10. Local Setup Flow

1. Install Python dependencies.
2. Install and run Ollama.
3. Pull `nomic-embed-text`.
4. Pull `qwen2.5-coder:1.5b`.
5. Start the Streamlit app.
6. Upload notes.
7. Ask questions.

Optional:
- Add Groq API key in `.env`
- Select Groq model from the dropdown

---

## 11. Suggested Internal Modules

### `app.py`
Main Streamlit interface.

### `ingestion.py`
File reading and text extraction.

### `chunking.py`
Text splitting logic.

### `embeddings.py`
Embedding generation.

### `retriever.py`
Hybrid search logic.

### `llm.py`
LLM selection and response generation.

### `prompts.py`
Prompt templates.

### `utils.py`
Helper functions and cleaning logic.

---

## 12. Final Output Behavior

The chatbot should return:
- Final answer
- Optional source snippets
- Optional file names/pages
- A warning when the context is insufficient

---

## 13. Design Principle

Keep the first version simple, understandable, and stable. The main goal is not to build the most advanced chatbot, but to build a clean open-source RAG project that demonstrates:
- document ingestion
- hybrid retrieval
- local LLM usage
- practical study assistance

---

## 14. End State

When the workflow is complete, the user should be able to:
- upload notes
- ask exam-related questions
- get grounded answers
- run everything locally
- understand the codebase easily
- reuse the project as a portfolio piece