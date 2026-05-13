# tools/utility_tools.py — General purpose LangChain tools
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
import datetime, os, json

search = DuckDuckGoSearchRun()

@tool
def web_search(query: str) -> str:
    """Search the web for current information. Use for recent events or facts."""
    try:
        return search.run(query)
    except Exception as e:
        return f"Search error: {e}"

@tool
def get_current_datetime() -> str:
    """Get current date and time."""
    now = datetime.datetime.now()
    return now.strftime("Date: %A, %B %d %Y | Time: %H:%M:%S")

@tool
def read_text_file(file_path: str) -> str:
    """Read contents of a text file. Provide full file path."""
    try:
        if not os.path.exists(file_path):
            return f"File not found: {file_path}"
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return content[:3000]   # limit output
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