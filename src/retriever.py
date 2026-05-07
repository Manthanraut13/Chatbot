import warnings
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from src.embeddings import get_embeddings
import pickle
import os

# Suppress SwigPy warnings from faiss
warnings.filterwarnings("ignore", message="builtin type SwigPyPacked has no __module__ attribute")
warnings.filterwarnings("ignore", message="builtin type SwigPyObject has no __module__ attribute")
warnings.filterwarnings("ignore", message="builtin type swigvarlink has no __module__ attribute")

def get_paths(session_id="default"):
    base_dir = f"data/sessions/{session_id}"
    os.makedirs(base_dir, exist_ok=True)
    return {
        "vectorstore": os.path.join(base_dir, "faiss_index"),
        "bm25": os.path.join(base_dir, "bm25.pkl")
    }


def save_retrievers(docs, session_id="default"):
    if not docs:
        return
        
    paths = get_paths(session_id)
    embeddings = get_embeddings()
    
    # Save chunks for BM25 rebuilds
    chunks_path = os.path.join(f"data/sessions/{session_id}", "chunks.pkl")
    with open(chunks_path, "wb") as f:
        pickle.dump(docs, f)
        
    faiss_vectorstore = FAISS.from_documents(docs, embeddings)
    faiss_vectorstore.save_local(paths["vectorstore"])
    
    bm25_retriever = BM25Retriever.from_documents(docs)
    with open(paths["bm25"], "wb") as f:
        pickle.dump(bm25_retriever, f)

def add_to_retrievers(new_docs, session_id="default"):
    if not new_docs:
        return
        
    paths = get_paths(session_id)
    embeddings = get_embeddings()
    chunks_path = os.path.join(f"data/sessions/{session_id}", "chunks.pkl")
    
    # Update Chunks list
    all_chunks = []
    if os.path.exists(chunks_path):
        with open(chunks_path, "rb") as f:
            all_chunks = pickle.load(f)
    all_chunks.extend(new_docs)
    
    with open(chunks_path, "wb") as f:
        pickle.dump(all_chunks, f)
        
    # Update FAISS
    if os.path.exists(paths["vectorstore"]):
        faiss_vectorstore = FAISS.load_local(paths["vectorstore"], embeddings, allow_dangerous_deserialization=True)
        faiss_vectorstore.add_documents(new_docs)
    else:
        faiss_vectorstore = FAISS.from_documents(new_docs, embeddings)
    faiss_vectorstore.save_local(paths["vectorstore"])
    
    # Rebuild BM25 (BM25 doesn't support easy incremental updates)
    bm25_retriever = BM25Retriever.from_documents(all_chunks)
    with open(paths["bm25"], "wb") as f:
        pickle.dump(bm25_retriever, f)

def get_hybrid_retriever(session_id="default"):
    paths = get_paths(session_id)
    if not os.path.exists(paths["vectorstore"]) or not os.path.exists(paths["bm25"]):
        return None
    
    embeddings = get_embeddings()
    faiss_vectorstore = FAISS.load_local(paths["vectorstore"], embeddings, allow_dangerous_deserialization=True)

    # Fetch top 5 semantic matches
    faiss_retriever = faiss_vectorstore.as_retriever(search_kwargs={"k": 5})
    
    with open(paths["bm25"], "rb") as f:
        bm25_retriever = pickle.load(f)

    # Fetch top 5 keyword matches
    bm25_retriever.k = 5
    
    # Merge with Reciprocal Rank Fusion via EnsembleRetriever
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever], 
        weights=[0.4, 0.6] # Slight preference for semantic match
    )
    return ensemble_retriever
