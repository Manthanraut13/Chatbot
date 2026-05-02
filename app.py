import streamlit as st
import os
import shutil
import json
import uuid
from datetime import datetime
from src.utils import ensure_dirs
from src.ingestion import process_uploaded_files
from src.retriever import get_hybrid_retriever
from src.llm import get_llm
from src.prompts import RAG_SYSTEM_PROMPT
from langchain_core.prompts import PromptTemplate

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

# Initialize
ensure_dirs()

st.set_page_config(page_title="Simple Local RAG Chatbot", layout="wide")

sessions = load_sessions()

if "current_session_id" not in st.session_state:
    if sessions:
        st.session_state.current_session_id = list(sessions.keys())[-1]
    else:
        new_id = str(uuid.uuid4())
        sessions[new_id] = {"name": "New Session", "history": []}
        save_sessions(sessions)
        st.session_state.current_session_id = new_id

def create_new_session():
    new_id = str(uuid.uuid4())
    sessions[new_id] = {"name": f"Session {datetime.now().strftime('%Y-%m-%d %H:%M')}", "history": []}
    save_sessions(sessions)
    st.session_state.current_session_id = new_id

def clear_data():
    for d in ["data/uploads", "data/vectorstore"]:
        if os.path.exists(d):
            shutil.rmtree(d)
    ensure_dirs()

st.sidebar.title("Configuration")

# Session Management
st.sidebar.subheader("Chat Sessions")
session_names = {k: v.get("name", "Unnamed Session") for k, v in sessions.items()}

# Ensure the selected index matches the current session ID
try:
    session_index = list(sessions.keys()).index(st.session_state.current_session_id)
except ValueError:
    session_index = 0
    if sessions:
        st.session_state.current_session_id = list(sessions.keys())[0]

selected_session = st.sidebar.selectbox(
    "Select Session", 
    options=list(sessions.keys()), 
    format_func=lambda x: session_names[x],
    index=session_index
)

if selected_session != st.session_state.current_session_id:
    st.session_state.current_session_id = selected_session
    st.rerun()

if st.sidebar.button("➕ New Chat Session"):
    create_new_session()
    st.rerun()

if st.sidebar.button("🗑️ Delete Current Session"):
    if len(sessions) > 1:
        del sessions[st.session_state.current_session_id]
        save_sessions(sessions)
        st.session_state.current_session_id = list(sessions.keys())[-1]
        st.rerun()
    else:
        sessions[st.session_state.current_session_id] = {"name": "New Session", "history": []}
        save_sessions(sessions)
        st.rerun()

st.sidebar.divider()

model_provider = st.sidebar.radio("Select Model Provider", ["Ollama", "Groq"])
if model_provider == "Ollama":
    model_name = "qwen2.5-coder:1.5b"
else:
    model_name = "llama-3.1-8b-instant"

uploaded_files = st.sidebar.file_uploader("Upload Notes (PDF, TXT, MD)", accept_multiple_files=True)
if st.sidebar.button("Ingest Documents"):
    if not uploaded_files:
        st.sidebar.warning("Please upload files first.")
    else:
        clear_data()  # Clear old data before processing new uploads
        for f in uploaded_files:
            with open(os.path.join("data/uploads", f.name), "wb") as out_f:
                out_f.write(f.read())
        with st.spinner("Ingesting and processing..."):
            success = process_uploaded_files()
            if success:
                st.sidebar.success("Documents successfully ingested!")
            else:
                st.sidebar.warning("⚠️ No text could be extracted. The file might be a scanned PDF or empty. Please use a machine-readable PDF.")

if st.sidebar.button("Clear Vector Data"):
    clear_data()
    st.sidebar.success("Vector data cleared.")

st.title("Simple Local RAG Chatbot")

# Current Session History
current_history = sessions[st.session_state.current_session_id]["history"]

for msg in current_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg and msg["sources"]:
            with st.expander("Sources"):
                for idx, src in enumerate(msg["sources"]):
                    st.write(f"**Source {idx+1}:** {src}")

query = st.chat_input("Ask a question about your notes...")
if query:
    # Auto-name session based on first query
    if not current_history:
        sessions[st.session_state.current_session_id]["name"] = query[:30] + "..." if len(query) > 30 else query
    
    current_history.append({"role": "user", "content": query})
    save_sessions(sessions)
    
    with st.chat_message("user"):
        st.markdown(query)
        
    retriever = get_hybrid_retriever()
    if not retriever:
        with st.chat_message("assistant"):
            st.warning("Please upload and ingest documents first.")
        current_history.append({"role": "assistant", "content": "Please upload and ingest documents first."})
        save_sessions(sessions)
    else:
        with st.spinner("Retrieving answers..."):
            try:
                chunks = retriever.invoke(query)
                if not chunks:
                    answer_text = "I do not know. The answer is not in the provided documents."
                    sources = []
                else:
                    context = "\n\n".join([doc.page_content for doc in chunks])
                    prompt_template = PromptTemplate.from_template(RAG_SYSTEM_PROMPT)
                    prompt = prompt_template.format(context=context, question=query)
                    
                    llm = get_llm(provider=model_provider, model_name=model_name)
                    response = llm.invoke(prompt)
                    answer_text = response.content if hasattr(response, "content") else response
                    
                    sources_raw = [doc.metadata.get("source", "Unknown") for doc in chunks]
                    sources = list(dict.fromkeys(sources_raw))
                
                current_history.append({
                    "role": "assistant", 
                    "content": answer_text,
                    "sources": sources
                })
                save_sessions(sessions)
                
                with st.chat_message("assistant"):
                    st.markdown(answer_text)
                    if sources:
                        with st.expander("Sources"):
                            for idx, src in enumerate(sources):
                                st.write(f"**Source {idx+1}:** {src}")
            except Exception as e:
                st.error(f"Error during generation: {str(e)}")
