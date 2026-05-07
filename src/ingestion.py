import os
import pickle
import json
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from src.chunking import get_text_splitter
from src.retriever import save_retrievers, add_to_retrievers
from src.utils import clean_text, get_file_hash

def process_uploaded_files(session_id="default"):
    upload_dir = f"data/sessions/{session_id}/uploads"
    session_dir = f"data/sessions/{session_id}"
    cache_dir = "data/cache"
    manifest_path = os.path.join(session_dir, "processed_hashes.json")
    
    os.makedirs(cache_dir, exist_ok=True)
    
    if not os.path.exists(upload_dir):
        return False
        
    # Load already processed hashes for this session
    processed_hashes = []
    if os.path.exists(manifest_path):
        with open(manifest_path, "r") as f:
            processed_hashes = json.load(f)
            
    new_chunks = []
    session_updated = False
    
    for filename in os.listdir(upload_dir):
        file_path = os.path.join(upload_dir, filename)
        if not os.path.isfile(file_path):
            continue
            
        file_hash = get_file_hash(file_path)
        
        # Skip if already in this session
        if file_hash in processed_hashes:
            continue
            
        cache_path = os.path.join(cache_dir, f"{file_hash}.pkl")
        
        chunks = []
        if os.path.exists(cache_path):
            # Load from cache
            with open(cache_path, "rb") as f:
                chunks = pickle.load(f)
        else:
            # Process and chunk
            try:
                documents = []
                if filename.lower().endswith(".pdf"):
                    loader = PyPDFLoader(file_path)
                    docs = loader.load()
                elif filename.lower().endswith((".txt", ".md")):
                    loader = TextLoader(file_path, encoding='utf-8')
                    docs = loader.load()
                else:
                    continue
                    
                for d in docs:
                    d.page_content = clean_text(d.page_content)
                    d.metadata["source"] = filename
                    d.metadata["hash"] = file_hash
                
                if not docs:
                    continue
                    
                splitter = get_text_splitter()
                chunks = splitter.split_documents(docs)
                chunks = [c for c in chunks if c.page_content.strip()]
                
                # Save to cache
                with open(cache_path, "wb") as f:
                    pickle.dump(chunks, f)
                    
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                continue
        
        if chunks:
            new_chunks.extend(chunks)
            processed_hashes.append(file_hash)
            session_updated = True
            
    if not session_updated:
        return False
        
    # Save updated manifest
    with open(manifest_path, "w") as f:
        json.dump(processed_hashes, f)
        
    # Update retrievers incrementally
    add_to_retrievers(new_chunks, session_id=session_id)
    return True

