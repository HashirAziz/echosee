# tools/utility_tools.py
from langchain_core.tools import tool
import datetime, os, json

@tool
def web_search(query: str) -> str:
    """
    Search the web for current real-time information.
    Use for news, recent events, current prices, anything after 2023.
    """
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=6))
        if not results:
            return "No search results found."
        output = []
        for r in results:
            output.append(
                f"Title: {r.get('title','')}\n"
                f"Summary: {r.get('body','')}\n"
                f"URL: {r.get('href','')}"
            )
        return "\n\n---\n\n".join(output)
    except Exception as e:
        return f"Search error: {e}"

@tool
def get_current_datetime() -> str:
    """Get current date and time. Use for any date or time questions."""
    now = datetime.datetime.now()
    return now.strftime("Date: %A, %B %d %Y | Time: %H:%M:%S")

@tool
def read_text_file(file_path: str) -> str:
    """Read contents of a text file. Provide the full file path."""
    try:
        if not os.path.exists(file_path):
            return f"File not found: {file_path}"
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:3000]
    except Exception as e:
        return f"File read error: {e}"

@tool
def list_directory(path: str = ".") -> str:
    """List files in a directory."""
    try:
        items = os.listdir(path)
        return json.dumps({"path": path, "files": items})
    except Exception as e:
        return f"Directory error: {e}"