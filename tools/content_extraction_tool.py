import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Any
from urllib.parse import urljoin
from dotenv import load_dotenv
from langchain.tools import StructuredTool
import json
import re
import time

load_dotenv(override=True)


def content_extraction_function(
    urls: List[str],
    max_content_length: int = 20000,
    timeout: int = 15,
    extract_metadata: bool = True,
    extract_links: bool = False,
    delay_between_requests: float = 1.0
) -> str:
    """
    Extracts and structures content from a list of URLs.

    Parameters:
    ----------
    urls : List[str]
        List of URLs to extract content from.
    max_content_length : int, default=20000
        Maximum number of characters to extract from each page.
    timeout : int, default=15
        Request timeout in seconds.
    extract_metadata : bool, default=True
        Extract author, published date, keywords, language, etc.
    extract_links : bool, default=False
        Extract all hyperlinks and anchor texts.
    delay_between_requests : float, default=1.0
        Delay between requests to avoid overloading servers.

    Returns:
    -------
    str
        JSON string containing structured content, stats, and extraction info.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    def clean_text(text: str) -> str:
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text.strip())
        text = re.sub(r'^\s*[-•]\s*', '', text, flags=re.MULTILINE)
        text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
        return text

    def extract_page_content(url: str, html: str) -> Dict[str, Any]:
        try:
            soup = BeautifulSoup(html, 'html.parser')
            for el in soup(["script", "style", "nav", "header", "footer", "aside"]):
                el.decompose()

            # Title and description
            title = clean_text(soup.title.string) if soup.title else (clean_text(soup.h1.get_text()) if soup.h1 else "")
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            description = clean_text(meta_desc.get('content', '')) if meta_desc else ""

            # Main content
            content_selectors = ['main', 'article', '[role="main"]', '.content', '#content', '.post-content', '.entry-content', '.article-body', '.story-body']
            main_content = ""
            for selector in content_selectors:
                el = soup.select_one(selector)
                if el:
                    main_content = clean_text(el.get_text())
                    break
            if not main_content and soup.body:
                main_content = clean_text(soup.body.get_text())
            if len(main_content) > max_content_length:
                main_content = main_content[:max_content_length] + "... [truncated]"

            # Headings and paragraphs
            headings = [{'level': h.name, 'text': clean_text(h.get_text())} for h in soup.find_all(['h1','h2','h3','h4','h5','h6'])]
            paragraphs = [clean_text(p.get_text()) for p in soup.find_all('p')[:5] if len(clean_text(p.get_text())) > 50]

            # Links
            links = []
            if extract_links:
                for a in soup.find_all('a', href=True):
                    href = a['href']
                    if href.startswith('/'):
                        href = urljoin(url, href)
                    links.append({'url': href, 'text': clean_text(a.get_text())})

            # Metadata
            metadata = {}
            if extract_metadata:
                author_meta = soup.find('meta', attrs={'name':'author'})
                if author_meta: metadata['author'] = author_meta.get('content','')
                date_selectors = ['meta[name="article:published_time"]','meta[property="article:published_time"]','time[datetime]','.date','.published']
                for sel in date_selectors:
                    el = soup.select_one(sel)
                    if el:
                        metadata['published_date'] = el.get('content') or el.get('datetime') or clean_text(el.get_text())
                        break
                keywords_meta = soup.find('meta', attrs={'name':'keywords'})
                if keywords_meta: metadata['keywords'] = keywords_meta.get('content','')
                lang_el = soup.find('html', attrs={'lang':True})
                if lang_el: metadata['language'] = lang_el.get('lang','')

            word_count = len(main_content.split())
            char_count = len(main_content)

            return {
                'title': title,
                'description': description,
                'content': main_content,
                'headings': headings,
                'paragraphs': paragraphs,
                'links': links,
                'extraction_timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            return {'error': str(e)}

    # Process all URLs
    extracted_content = {}
    for i, url in enumerate(urls):
        try:
            if i > 0: time.sleep(delay_between_requests)
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
            content_data = extract_page_content(url, resp.text)
            extracted_content[url] = content_data
        except Exception as e:
            extracted_content[url] = {'error': str(e)}

    return json.dumps({'extracted_content': extracted_content}, indent=2)


def create_content_extraction_tool() -> StructuredTool:
    """
    Create a LangChain StructuredTool for content extraction.

    Usage in LangChain agent workflow:
        tool = create_content_extraction_tool()
        result = tool.run(urls=["https://example.com"])
    """
    return StructuredTool.from_function(
        name="content_extraction",
        description="Extract content from URLs with rich structure: headings, paragraphs, metadata, and links",
        func=content_extraction_function,
        coroutine=None
    )
