import os
from dotenv import load_dotenv
from typing import List, Optional, Union
from langchain.tools import StructuredTool
from langchain_community.document_loaders import RedditPostsLoader
from langchain_community.tools.reddit_search.tool import (
    RedditSearchRun,
    RedditSearchAPIWrapper,
    RedditSearchSchema,
)

load_dotenv(override=True)

# Reddit API credentials
client_id = os.getenv("REDDIT_CLIENT_ID")
client_secret = os.getenv("REDDIT_CLIENT_SECRET")
user_agent = "agent_problem_hunter/0.1 by Consistent-Paint-650"

# Initialize Reddit search tool
reddit_search_tool = RedditSearchRun(
    api_wrapper=RedditSearchAPIWrapper(
        reddit_client_id=client_id,
        reddit_client_secret=client_secret,
        reddit_user_agent=user_agent,
    )
)


def reddit_search_and_extract(
    query: str,
    operation_mode: str = "search_only",
    subreddit: str = "all",
    time_filter: str = "month",
    sort: str = "new",
    limit: int = 10,
    max_posts: int = 20,
) -> str:
    """
    Multi-purpose Reddit tool that can search and optionally load full post content.
    
    Args:
        query: Search term or topic
        operation_mode: 'search_only', 'load_posts', or 'subreddit_posts'
        subreddit: Target subreddit (default: 'all')
        time_filter: Time range - 'hour', 'day', 'week', 'month', 'year', 'all'
        sort: Sort method - 'new', 'hot', 'top', 'relevant'
        limit: Number of search results (for search_only)
        max_posts: Max posts to load (for load_posts/subreddit_posts)
    
    Returns:
        String containing search results or post content
    """
    try:
        if operation_mode == "search_only":
            # Just search and return results
            search_params = RedditSearchSchema(
                query=query,
                time_filter=time_filter,
                subreddit=subreddit,
                limit=str(limit),
                sort=sort,
                language="en"
            )
            
            result = reddit_search_tool.run(tool_input=search_params.dict())
            return str(result) if result else f"No search results found for: {query}"
            
        elif operation_mode == "load_posts":
            # Search first, then load full posts
            search_results = reddit_search_tool.invoke({
                "query": query,
                "sort": sort,
                "time_filter": time_filter,
                "limit": limit,
                "subreddit": subreddit,
            })
            
            if search_results:
                loader = RedditPostsLoader(
                    client_id=client_id,
                    client_secret=client_secret,
                    user_agent=user_agent,
                    categories=["new", "hot"],
                    mode="url_list",
                    search_queries=search_results,
                    number_posts=max_posts,
                )
                
                docs = loader.load()
                posts = [doc.page_content for doc in docs if doc.page_content.strip()]
                
                if posts:
                    return f"Found {len(posts)} posts:\n\n" + "\n---\n".join(posts[:5])  # Limit output
                else:
                    return f"Search found results but no post content available for: {query}"
            else:
                return f"No search results to load posts for: {query}"
                
        elif operation_mode == "subreddit_posts":
            # Load posts directly from subreddit and filter by query
            target_subreddits = [subreddit] if subreddit != "all" else ["AskReddit"]
            
            loader = RedditPostsLoader(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent,
                categories=["new", "hot"],
                mode="subreddit",
                search_queries=target_subreddits,
                number_posts=max_posts,
            )
            
            docs = loader.load()
            # Filter by query
            filtered_posts = [
                doc.page_content for doc in docs 
                if doc.page_content.strip() and query.lower() in doc.page_content.lower()
            ]
            
            if filtered_posts:
                return f"Found {len(filtered_posts)} relevant posts:\n\n" + "\n---\n".join(filtered_posts[:3])
            else:
                return f"No posts found containing '{query}' in r/{subreddit}"
        
        else:
            return "Invalid operation_mode. Use: 'search_only', 'load_posts', or 'subreddit_posts'"
            
    except Exception as e:
        return f"Reddit operation failed for query '{query}': {str(e)}"


def create_reddit_tool() -> StructuredTool:
    """
    Create a LangChain StructuredTool for Reddit operations.
    
    Returns:
        StructuredTool that can search Reddit and load post content
    """
    return StructuredTool.from_function(
        name="reddit_search",
        description="""Search Reddit for posts and discussions. Can operate in 3 modes:
        - 'search_only': Quick search returning post titles/summaries 
        - 'load_posts': Search then load full post content
        - 'subreddit_posts': Load posts from specific subreddit filtered by query
        Use this to find user problems, frustrations, and discussions about specific topics.""",
        func=reddit_search_and_extract,
    )