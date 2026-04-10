import requests
from bs4 import BeautifulSoup
from fastmcp import FastMCP
import urllib.parse

# Initialize FastMCP
mcp = FastMCP("LocalSearch")

# Browser-like headers to avoid being blocked immediately
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}


@mcp.tool()
def search_duckduckgo(query: str) -> str:
    """
    Search DuckDuckGo and return the top results.
    :param query: The topic to search for.
    """
    # DuckDuckGo HTML-only search URL
    encoded_query = urllib.parse.quote(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded_query}"

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        results = []

        # DuckDuckGo HTML results are usually in divs with class 'result'
        for result in soup.find_all('div', class_='result')[:5]:
            title_tag = result.find('a', class_='result__a')
            snippet_tag = result.find('a', class_='result__snippet')

            if title_tag:
                title = title_tag.get_text()
                link = title_tag['href']
                snippet = snippet_tag.get_text() if snippet_tag else "No description available."

                results.append(
                    f"Title: {title}\nURL: {link}\nSnippet: {snippet}\n")

        if not results:
            return "No results found. DuckDuckGo might be blocking the request or the structure changed."

        return "\n---\n".join(results)

    except Exception as e:
        return f"Error during search: {str(e)}"


@mcp.tool()
def fetch_page_text(url: str) -> str:
    """
    Fetch a specific URL and extract all paragraph text.
    :param url: The website URL to read.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get all paragraph text
        paragraphs = [p.get_text() for p in soup.find_all('p')]
        text = "\n".join(paragraphs)

        # Return first 2000 characters to keep it concise for the LLM
        return text[:2000] + "..." if len(text) > 2000 else text

    except Exception as e:
        return f"Error fetching page: {str(e)}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
