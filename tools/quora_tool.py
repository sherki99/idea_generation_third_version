import os
import requests
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional
from langchain.tools import StructuredTool
from bs4 import BeautifulSoup
import time
import random

load_dotenv(override=True)

def quora_problem_search(
    topic: str,
    search_type: str = "problems",
    max_results: int = 8
) -> str:
    """
    Search Quora for problem-related questions and discussions.
    Great for finding specific pain points and unmet needs.
    
    Args:
        topic: Topic or industry (e.g., "project management", "logistics")
        search_type: "problems", "tools", "alternatives", "workflows"
        max_results: Maximum results to return
    
    Returns:
        String with Quora questions and discussions found
    """
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    results = []
    
    try:
        if search_type == "problems":
            # Search for problem and pain point questions
            queries = [
                f'site:quora.com "What are the biggest problems with {topic}"',
                f'site:quora.com "What\'s wrong with {topic} software"',
                f'site:quora.com "Why is {topic} so difficult"',
                f'site:quora.com "{topic} challenges" problems',
                f'site:quora.com "frustrating about {topic}"'
            ]
            
        elif search_type == "tools":
            # Search for tool-related questions and gaps
            queries = [
                f'site:quora.com "best {topic} tools" missing',
                f'site:quora.com "What tool for {topic}"',
                f'site:quora.com "{topic} software recommendation"',
                f'site:quora.com "alternative to {topic} software"',
                f'site:quora.com "Is there a tool for {topic}"'
            ]
            
        elif search_type == "alternatives":
            # Search for alternative solution requests
            queries = [
                f'site:quora.com "alternative to" {topic}',
                f'site:quora.com "better than" {topic} software',
                f'site:quora.com "replacement for" {topic}',
                f'site:quora.com "{topic} vs" alternatives'
            ]
            
        elif search_type == "workflows":
            # Search for workflow and process questions
            queries = [
                f'site:quora.com "How to {topic}" process workflow',
                f'site:quora.com "{topic} best practices" manual',
                f'site:quora.com "automate {topic}" process',
                f'site:quora.com "{topic} workflow" inefficient'
            ]
        
        for query in queries:
            search_url = f"https://www.google.com/search?q={query}"
            
            response = requests.get(search_url, headers=headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract Quora question snippets
            for result in soup.find_all('div', class_='VwiC3b'):
                text = result.get_text(strip=True)
                
                # Look for question-style content and problem indicators
                problem_indicators = [
                    'what', 'why', 'how', 'best', 'better', 'alternative',
                    'problem', 'issue', 'challenge', 'difficult', 'frustrating',
                    'missing', 'lacks', 'needs', 'should', 'wish', 'tool'
                ]
                
                if (len(text) > 30 and 
                    any(indicator in text.lower() for indicator in problem_indicators)):
                    results.append(text)
            
            # Also check for question titles in search results
            for title in soup.find_all('h3'):
                title_text = title.get_text(strip=True)
                if (len(title_text) > 20 and 
                    topic.lower() in title_text.lower() and
                    any(indicator in title_text.lower() for indicator in ['what', 'why', 'how', 'best'])):
                    results.append(f"Question: {title_text}")
            
            time.sleep(random.uniform(1, 2))  # Rate limiting
        
        if results:
            unique_results = list(set(results))[:max_results]
            return f"Quora Insights for {topic} ({search_type}):\n\n" + "\n\n".join(unique_results)
        else:
            return f"No Quora discussions found for {topic} related to {search_type}"
            
    except Exception as e:
        return f"Error searching Quora: {str(e)}"


def create_quora_search_tool() -> StructuredTool:
    """Create Quora search tool for problem discovery"""
    return StructuredTool.from_function(
        name="quora_problem_search",
        description="Search Quora for problem-related questions, tool requests, and workflow challenges. Great for discovering specific pain points and unmet needs.",
        func=quora_problem_search,
    )