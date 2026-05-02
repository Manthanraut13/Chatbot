import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from src.chunking import get_text_splitter
from src.retriever import save_retrievers
from src.utils import clean_text

def process_uploaded_files(upload_dir="data/uploads"):
    documents = []
    if not os.path.exists(upload_dir):
        return False
        
    for filename in os.listdir(upload_dir):
        file_path = os.path.join(upload_dir, filename)
        try:
            if filename.lower().endswith(".pdf"):
                loader = PyPDFLoader(file_path)
                docs = loader.load()
            elif filename.lower().endswith((".txt", ".md")):
                loader = TextLoader(file_path, encoding='utf-8')
                docs = loader.load()
            else:
                continue
                
            # Clean text extracted from documents
            for d in docs:
                d.page_content = clean_text(d.page_content)
                d.metadata["source"] = filename
            documents.extend(docs)
            
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            continue
            
    if not documents:
        return False
        
    splitter = get_text_splitter()
    chunks = splitter.split_documents(documents)
    
    # Filter out empty chunks
    chunks = [c for c in chunks if c.page_content.strip()]
    if not chunks:
        return False
        
    save_retrievers(chunks)
    return True
