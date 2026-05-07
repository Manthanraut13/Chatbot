from ddgs import DDGS

def get_web_search_results(query: str):
    try:
        with DDGS() as ddgs:
            # results is a list of dicts, we combine them into a string
            search_results = [r['body'] for r in ddgs.text(query, max_results=5)]
            return "\n\n".join(search_results)
    except Exception as e:
        print(f"Web search error: {e}")
        return None

