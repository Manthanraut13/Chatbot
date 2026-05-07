import warnings
# Suppress all deprecation and runtime warnings for a cleaner console
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=RuntimeWarning)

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
from src.prompts import RAG_SYSTEM_PROMPT, format_rag_prompt, format_web_search_prompt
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

from src.styles import apply_custom_styles

# Initialize
ensure_dirs()
st.set_page_config(page_title="RAG AI Assistant", layout="wide")
apply_custom_styles()

sessions = load_sessions()

if "current_session_id" not in st.session_state:
    if sessions:
        st.session_state.current_session_id = list(sessions.keys())[-1]
    else:
        new_id = str(uuid.uuid4())
        sessions[new_id] = {"name": "New Chat", "history": []}
        save_sessions(sessions)
        st.session_state.current_session_id = new_id

def create_new_session():
    new_id = str(uuid.uuid4())
    sessions[new_id] = {"name": f"New Chat {datetime.now().strftime('%H:%M')}", "history": []}
    save_sessions(sessions)
    st.session_state.current_session_id = new_id

def get_session_dir(session_id):
    path = f"data/sessions/{session_id}"
    os.makedirs(os.path.join(path, "uploads"), exist_ok=True)
    os.makedirs(os.path.join(path, "vectorstore"), exist_ok=True)
    return path

def clear_session_data(session_id):
    path = f"data/sessions/{session_id}"
    if os.path.exists(path):
        shutil.rmtree(path)
    get_session_dir(session_id)


# --- SIDEBAR: CLEAN & MINIMAL ---
with st.sidebar:
    st.markdown("## Settings")
    
    # Session Selection
    session_names = {k: v.get("name", "New Chat") for k, v in sessions.items()}
    try:
        session_index = list(sessions.keys()).index(st.session_state.current_session_id)
    except ValueError:
        session_index = 0

    selected_session = st.selectbox(
        "Chat History", 
        options=list(sessions.keys()), 
        format_func=lambda x: session_names[x],
        index=session_index
    )

    if selected_session != st.session_state.current_session_id:
        st.session_state.current_session_id = selected_session
        st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("New Chat"):
            create_new_session()
            st.rerun()
    with col2:
        if st.button("Delete Chat"):
            if len(sessions) > 1:
                del sessions[st.session_state.current_session_id]
                save_sessions(sessions)
                st.session_state.current_session_id = list(sessions.keys())[-1]
                st.rerun()

    st.divider()
    
    # Model Selection
    model_provider = st.radio("Provider", ["Ollama", "Groq"], horizontal=True)
    if model_provider == "Ollama":
        ollama_models = ["qwen2.5-coder:1.5b", "llama3", "mistral", "gemma2"]
        model_name = st.selectbox("Model", ollama_models, index=0)
    else:
        groq_models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "llama-3.1-70b-versatile"]
        model_name = st.selectbox("Model", groq_models, index=0)

    st.divider()
    
    # File Management
    uploaded_files = st.file_uploader("Upload Notes", accept_multiple_files=True)
    if st.button("Process Files"):
        if not uploaded_files:
            st.warning("Upload files first.")
        else:
            session_id = st.session_state.current_session_id
            session_dir = get_session_dir(session_id)
            upload_dir = os.path.join(session_dir, "uploads")
            
            if os.path.exists(upload_dir):
                shutil.rmtree(upload_dir)
            os.makedirs(upload_dir, exist_ok=True)
            
            for f in uploaded_files:
                with open(os.path.join(upload_dir, f.name), "wb") as out_f:
                    out_f.write(f.read())
            
            with st.spinner("Analyzing..."):
                success = process_uploaded_files(session_id=session_id)
                if success:
                    st.success("Documents ready.")
                else:
                    st.warning("No readable text.")

    if st.button("Clear Cache"):
        clear_session_data(st.session_state.current_session_id)
        st.success("Cleared.")

# --- MAIN CHAT INTERFACE ---
st.markdown("<div style='text-align: center; padding: 1rem 0 3rem 0;'><h1 style='font-weight: 600; font-size: 1.5rem; opacity: 0.8;'>RAG Assistant</h1></div>", unsafe_allow_html=True)

# Current Session History
current_history = sessions[st.session_state.current_session_id]["history"]

for msg in current_history:
    with st.chat_message(msg["role"], avatar="assistant" if msg["role"] == "assistant" else "user"):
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
    
    with st.chat_message("user", avatar="user"):
        st.markdown(query)
        
    with st.spinner("Retrieving answers..."):
        try:
            session_id = st.session_state.current_session_id
            retriever = get_hybrid_retriever(session_id=session_id)
            llm = get_llm(provider=model_provider, model_name=model_name)
            
            # Format Chat History
            chat_history_str = ""
            for m in current_history[-5:]: # Last 5 messages for context
                chat_history_str += f"{m['role'].upper()}: {m['content']}\n"

            chunks = retriever.invoke(query) if retriever else []
            
            use_web_search = False
            if not chunks:
                use_web_search = True
            else:
                context = "\n\n".join([doc.page_content for doc in chunks])
                prompt = format_rag_prompt(
                    chat_history=chat_history_str, 
                    context=context, 
                    question=query
                )
                
                response = llm.invoke(prompt)
                answer_text = response.content if hasattr(response, "content") else response
                
                if "I do not know. The answer is not in the provided documents." in answer_text:
                    use_web_search = True
                else:
                    sources_raw = [doc.metadata.get("source", "Unknown") for doc in chunks]
                    sources = list(dict.fromkeys(sources_raw))

            if use_web_search:
                with st.status("Searching...", expanded=False):
                    from src.search import get_web_search_results
                    from src.prompts import WEB_SEARCH_PROMPT
                    
                    web_results = get_web_search_results(query)
                    if web_results:
                        prompt = format_web_search_prompt(
                            chat_history=chat_history_str,
                            context=web_results, 
                            question=query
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
            save_sessions(sessions)
            
            with st.chat_message("assistant", avatar="assistant"):
                st.markdown(answer_text)
                if sources:
                    with st.expander("Sources"):
                        for idx, src in enumerate(sources):
                            st.write(f"**Source {idx+1}:** {src}")
        except Exception as e:
            st.error(f"Error during generation: {str(e)}")

