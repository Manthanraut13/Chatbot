from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import os
import shutil
import uuid
import json
from datetime import datetime
from pydantic import BaseModel

# Import local modules
from src.utils import ensure_dirs
from src.ingestion import process_uploaded_files
from src.retriever import get_hybrid_retriever
from src.llm import get_llm
from src.prompts import RAG_SYSTEM_PROMPT, format_rag_prompt, format_web_search_prompt
from src.search import get_web_search_results

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SESSIONS_FILE = "data/sessions.json"

def load_sessions():
    if os.path.exists(SESSIONS_FILE):
        with open(SESSIONS_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except:
                return {}
    return {}

def save_sessions(sessions):
    with open(SESSIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=4)

def get_session_dir(session_id: str):
    path = f"data/sessions/{session_id}"
    os.makedirs(os.path.join(path, "uploads"), exist_ok=True)
    os.makedirs(os.path.join(path, "vectorstore"), exist_ok=True)
    return path

class Message(BaseModel):
    role: str
    content: str
    sources: Optional[List[str]] = None

class ChatRequest(BaseModel):
    session_id: str
    query: str
    provider: str
    model_name: str

@app.on_event("startup")
async def startup_event():
    ensure_dirs()

@app.get("/sessions")
async def get_sessions():
    return load_sessions()

@app.post("/sessions")
async def create_session():
    sessions = load_sessions()
    new_id = str(uuid.uuid4())
    sessions[new_id] = {"name": f"New Chat {datetime.now().strftime('%H:%M')}", "history": []}
    save_sessions(sessions)
    return {"session_id": new_id, "session": sessions[new_id]}

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    sessions = load_sessions()
    if session_id in sessions:
        del sessions[session_id]
        save_sessions(sessions)
        # Cleanup files
        path = f"data/sessions/{session_id}"
        if os.path.exists(path):
            shutil.rmtree(path)
        return {"status": "deleted"}
    raise HTTPException(status_code=404, detail="Session not found")

@app.post("/upload")
async def upload_files(
    session_id: str = Form(...),
    files: List[UploadFile] = File(...)
):
    session_dir = get_session_dir(session_id)
    upload_dir = os.path.join(session_dir, "uploads")
    
    # Clear old uploads for this session
    if os.path.exists(upload_dir):
        shutil.rmtree(upload_dir)
    os.makedirs(upload_dir, exist_ok=True)
    
    for file in files:
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
    # Process files
    success = process_uploaded_files(session_id=session_id)
    if success:
        return {"status": "success", "message": "Documents processed successfully"}
    else:
        return {"status": "warning", "message": "No readable text found in documents"}

@app.post("/chat")
async def chat(request: ChatRequest):
    sessions = load_sessions()
    if request.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
        
    session = sessions[request.session_id]
    current_history = session.get("history", [])
    
    # Auto-name session
    if not current_history:
        session["name"] = request.query[:30] + "..." if len(request.query) > 30 else request.query
    
    current_history.append({"role": "user", "content": request.query})
    
    try:
        retriever = get_hybrid_retriever(session_id=request.session_id)
        llm = get_llm(provider=request.provider, model_name=request.model_name)
        
        # Format Chat History
        chat_history_str = ""
        for m in current_history[-5:]:
            chat_history_str += f"{m['role'].upper()}: {m['content']}\n"

        chunks = retriever.invoke(request.query) if retriever else []
        
        use_web_search = False
        answer_text = ""
        sources = []

        if not chunks:
            use_web_search = True
        else:
            context = "\n\n".join([doc.page_content for doc in chunks])
            prompt = format_rag_prompt(
                chat_history=chat_history_str, 
                context=context, 
                question=request.query
            )
            
            response = llm.invoke(prompt)
            answer_text = response.content if hasattr(response, "content") else response
            
            if "I do not know. The answer is not in the provided documents." in answer_text:
                use_web_search = True
            else:
                sources_raw = [doc.metadata.get("source", "Unknown") for doc in chunks]
                sources = list(dict.fromkeys(sources_raw))

        if use_web_search:
            web_results = get_web_search_results(request.query)
            if web_results:
                prompt = format_web_search_prompt(
                    chat_history=chat_history_str,
                    context=web_results, 
                    question=request.query
                )
                
                response = llm.invoke(prompt)
                answer_text = response.content if hasattr(response, "content") else response
                sources = ["Internet Search Result"]
            else:
                answer_text = "No relevant information found."
                sources = []
        
        current_history.append({
            "role": "assistant", 
            "content": answer_text,
            "sources": sources
        })
        
        session["history"] = current_history
        save_sessions(sessions)
        
        return {
            "answer": answer_text,
            "sources": sources,
            "session_id": request.session_id,
            "session_name": session["name"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
