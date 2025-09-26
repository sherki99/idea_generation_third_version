import os
import requests
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional
from langchain.tools import StructuredTool

load_dotenv(override=True)

# Twitter credentials
TWITTER_API_KEY = os.getenv("TWITTER_API_KEY")
TWITTER_API_SECRET = os.getenv("TWITTER_API_SECRET")
TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")

BASE_URL = "https://api.twitter.com/2/tweets/search/recent"


def twitter_search(
    query: str,
    max_results: int = 20,
    lang: Optional[str] = "en",
    tweet_fields: Optional[str] = "created_at,author_id,public_metrics,lang",
    expansions: Optional[str] = "author_id",
) -> List[Dict[str, Any]]:
    """
    Search recent tweets for a given query using Twitter API v2.

    Parameters:
        query (str): Search keyword, hashtag, or phrase.
        max_results (int, optional): Maximum number of tweets to return (default 20, max 100 per request).
        lang (str, optional): Language filter (ISO 639-1 code, default 'en').
        tweet_fields (str, optional): Comma-separated tweet fields to include (default includes metadata fields).
        expansions (str, optional): Comma-separated expansions (default 'author_id').

    Returns:
        List[Dict[str, Any]]: List of tweet objects with text and metadata. Each item contains fields like:
            - text
            - author_id
            - created_at
            - public_metrics
            - lang
    """
    if not TWITTER_BEARER_TOKEN:
        raise ValueError("TWITTER_BEARER_TOKEN not set in environment")

    headers = {"Authorization": f"Bearer {TWITTER_BEARER_TOKEN}"}
    params = {
        "query": query,
        "max_results": max_results,
        "tweet.fields": tweet_fields,
        "expansions": expansions,
    }
    if lang:
        params["query"] += f" lang:{lang}"

    try:
        response = requests.get(BASE_URL, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("data", [])
    except Exception as e:
        print(f"Twitter fetch error: {e}")
        return []


def create_twitter_tool() -> StructuredTool:
    """
    Create a LangChain StructuredTool for Twitter search.

    Returns:
        StructuredTool: Tool that can be used in multi-agent workflows to discover trends, niche problems, or sentiment.
    """
    return StructuredTool.from_function(
        name="twitter_search",
        description="Search recent tweets for a given query and return structured tweet data (text, author, metadata).",
        func=twitter_search,
        coroutine=None,  # synchronous
    )
