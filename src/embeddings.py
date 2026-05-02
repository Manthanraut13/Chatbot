from langchain_community.embeddings import OllamaEmbeddings

def get_embeddings(model_name="nomic-embed-text"):
    return OllamaEmbeddings(model=model_name)
