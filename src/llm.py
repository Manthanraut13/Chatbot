import os
from langchain_community.llms import Ollama
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

def get_llm(provider="ollama", model_name="qwen2.5-coder:1.5b"):
    # Always use temperature=0 for RAG to reduce hallucination
    if provider.lower() == "ollama":
        return Ollama(model=model_name, temperature=0.0)
    elif provider.lower() == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY is missing in .env file")
        return ChatGroq(model=model_name, api_key=api_key, temperature=0.0)
    else:
        raise ValueError(f"Unknown provider: {provider}")
