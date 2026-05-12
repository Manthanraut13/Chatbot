# 🎓 Exam Ready: Premium Local RAG Chatbot

![Banner](https://images.unsplash.com/photo-1544377193-33dcf4d68fb5?q=80&w=2000&auto=format&fit=crop)

**Exam Ready** is a high-performance, minimalist Retrieval-Augmented Generation (RAG) assistant designed for students and researchers. It allows you to upload your notes, PDFs, and question banks to chat with them locally, ensuring your data stays private and your study sessions remain distraction-free.

## ✨ Features

- **Sage & Sand Design**: A premium, minimalist UI designed for deep focus.
- **Hybrid Retrieval**: Combines semantic vector search (FAISS) with keyword-based retrieval (BM25) for pin-point accuracy.
- **Multi-Model Support**: Support for local LLMs via **Ollama** and cloud models via **Groq**.
- **Session Management**: Persistent chat history with auto-naming based on your queries.
- **Context-Aware**: Grounds every answer in your specific documents with full source attribution.
- **Internet Fallback**: Automatically searches the web if your notes don't contain the answer.

## 🛠️ Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, Framer Motion.
- **Backend**: FastAPI, LangChain.
- **Vector DB**: FAISS.
- **LLM/Embeddings**: Ollama (Local) or Groq (API).

## 🚀 Quick Start

You can get the entire application running with a **single command**.

### Prerequisites
- [Node.js](https://nodejs.org/) (v18+)
- [Python](https://www.python.org/) (3.10+)
- [Ollama](https://ollama.com/) (Optional, for local models)

### One-Command Launch
Clone the repository and run:
```bash
python run.py
```
*This script will automatically create a virtual environment, install all dependencies (Python & Node.js), and launch both the backend and frontend servers.*

## 📖 Detailed Setup

If you prefer to set up manually:

### 1. Backend Setup
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

### 2. Frontend Setup
```bash
cd web
npm install
npm run dev
```

### 3. Environment Variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_api_key_here
```

## 🎨 Design Philosophy
The application follows the **Antigravity Design Principles**:
- **Spatial Depth**: Using glassmorphism and subtle shadows.
- **Minimalist Aesthetic**: Monochromatic "Sage and Sand" palette to reduce cognitive load.
- **Smooth Motion**: Fluid transitions between chat states and sidebars.

## 🤝 Contributing
Contributions are welcome! Feel free to open an issue or submit a pull request.

## 📄 License
MIT License - see [LICENSE](LICENSE) for details.
