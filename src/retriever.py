from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from src.embeddings import get_embeddings
import pickle
import os

VECTORSTORE_PATH = "data/vectorstore/faiss_index"
BM25_PATH = "data/vectorstore/bm25.pkl"

def save_retrievers(docs):
    if not docs:
        return
        
    embeddings = get_embeddings()
    faiss_vectorstore = FAISS.from_documents(docs, embeddings)
    faiss_vectorstore.save_local(VECTORSTORE_PATH)
    
    bm25_retriever = BM25Retriever.from_documents(docs)
    with open(BM25_PATH, "wb") as f:
        pickle.dump(bm25_retriever, f)

def get_hybrid_retriever():
    if not os.path.exists(VECTORSTORE_PATH) or not os.path.exists(BM25_PATH):
        return None
    
    embeddings = get_embeddings()
    faiss_vectorstore = FAISS.load_local(VECTORSTORE_PATH, embeddings, allow_dangerous_deserialization=True)
    # Fetch top 5 semantic matches
    faiss_retriever = faiss_vectorstore.as_retriever(search_kwargs={"k": 5})
    
    with open(BM25_PATH, "rb") as f:
        bm25_retriever = pickle.load(f)
    # Fetch top 5 keyword matches
    bm25_retriever.k = 5
    
    # Merge with Reciprocal Rank Fusion via EnsembleRetriever
    ensemble_retriever = EnsembleRetriever(
        retrievers=[bm25_retriever, faiss_retriever], 
        weights=[0.4, 0.6] # Slight preference for semantic match
    )
    return ensemble_retriever
