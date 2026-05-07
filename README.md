# Simple Local RAG Chatbot

A beginner-friendly Retrieval-Augmented Generation (RAG) chatbot using Python, LangChain, FAISS, and Streamlit.
Supports Ollama for local LLM & embeddings, and Groq for cloud LLM.

## Key Features
- **Hybrid Search**: Combines semantic (FAISS) and keyword (BM25) search for high accuracy.
- **Exam-Ready Answers**: Automatically elaborates on brief notes to provide detailed, structured study material.
- **Session-Aware Cache**: Smart document hashing avoids redundant processing of the same files.
- **Web Search Fallback**: Automatically searches the internet if local documents don't have the answer.

## Setup
1. `pip install -r requirements.txt`
2. Configure `.env` (optional for Groq).
3. Ensure Ollama is running with `qwen2.5-coder:1.5b` and `nomic-embed-text`.
4. Run `streamlit run app.py`.
