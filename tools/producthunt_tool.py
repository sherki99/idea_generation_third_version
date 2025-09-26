# producthunt_tool.py
import os
import requests
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional
from langchain.tools import StructuredTool

load_dotenv(override=True)

PRODUCTHUNT_TOKEN = os.getenv("PRODUCTHUNT_DEVELOPER_TOKEN")
BASE_URL = "https://api.producthunt.com/v2/api/graphql"

VALID_CATEGORIES = ["tech", "games", "books", "productivity", "design"]


def fetch_producthunt_posts(
    category: str = "tech",
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Fetch trending ProductHunt posts for a specific category using ProductHunt GraphQL API.

    Parameters:
        category (str): Product category. Defaults to "tech".
                        Valid options: "tech", "games", "books", "productivity", "design".
        limit (int): Maximum number of posts to fetch. Defaults to 10.

    Returns:
        List[Dict[str, Any]]: List of posts with information including:
            - name
            - tagline
            - votesCount
            - createdAt
            - url
    """
    if not PRODUCTHUNT_TOKEN:
        raise ValueError("PRODUCTHUNT_DEVELOPER_TOKEN not set in environment")

    if category not in VALID_CATEGORIES:
        print(f"Category '{category}' is not valid. Using 'tech' instead.")
        category = "tech"

    headers = {
        "Authorization": f"Bearer {PRODUCTHUNT_TOKEN}",
        "Content-Type": "application/json",
    }

    query = """
    {
      posts(first: %d, order: VOTES, topic: "%s") {
        edges {
          node {
            name
            tagline
            votesCount
            createdAt
            url
          }
        }
      }
    }
    """ % (limit, category)

    try:
        response = requests.post(BASE_URL, json={"query": query}, headers=headers)
        response.raise_for_status()
        data = response.json()

        posts_edges = data.get("data", {}).get("posts", {}).get("edges", [])
        return [edge["node"] for edge in posts_edges]

    except Exception as e:
        print(f"ProductHunt fetch error: {e}")
        return []


def create_producthunt_tool() -> StructuredTool:
    """
    Create a LangChain StructuredTool for fetching trending ProductHunt posts.

    Returns:
        StructuredTool: Tool to integrate ProductHunt trend discovery in AI workflows.
    """
    return StructuredTool.from_function(
        name="producthunt_trending_posts",
        description="Fetch trending posts from ProductHunt by category. Useful for discovering new micro-SaaS ideas and trends.",
        func=fetch_producthunt_posts,
        coroutine=None,  # synchronous
    )
