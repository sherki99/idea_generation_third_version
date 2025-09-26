"""
LinkedIn Scraper Tool for Professional Data
Simple tool to extract job titles and professional information
"""

from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
import time
import random

@tool
def linkedin_search_tool(query: str) -> str:
    """
    Search LinkedIn for professional data about job titles, roles and responsibilities.
    Use for persona research and market sizing.
    
    Args:
        query: Search query like "transportation manager job responsibilities"
    
    Returns:
        String with professional information found
    """
    
    # Since direct LinkedIn scraping is restricted, we'll use Google to search LinkedIn
    google_query = f"site:linkedin.com {query}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        # Search Google for LinkedIn results
        search_url = f"https://www.google.com/search?q={google_query}"
        response = requests.get(search_url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        results = []
        
        # Extract search result snippets
        for result in soup.find_all('div', class_='VwiC3b'):
            text = result.get_text(strip=True)
            if len(text) > 50:  # Only meaningful snippets
                results.append(text)
        
        # Also check for job-related snippets
        for result in soup.find_all('span', class_='aCOpRe'):
            text = result.get_text(strip=True)
            if any(keyword in text.lower() for keyword in ['job', 'role', 'responsibilities', 'manager', 'coordinator']):
                results.append(text)
        
        if results:
            return f"LinkedIn Professional Data for '{query}':\n\n" + "\n\n".join(results[:5])
        else:
            return f"No LinkedIn data found for '{query}'. Try a more specific search."
            
    except Exception as e:
        return f"Error searching LinkedIn data: {str(e)}"

def create_linkedin_tool():
    """Create and return the LinkedIn search tool"""
    return linkedin_search_tool