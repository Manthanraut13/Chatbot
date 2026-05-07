try:
    from langchain.retrievers import EnsembleRetriever
    print("Found in langchain.retrievers")
except ImportError:
    try:
        from langchain_community.retrievers import EnsembleRetriever
        print("Found in langchain_community.retrievers")
    except ImportError:
        print("Not found in either")
