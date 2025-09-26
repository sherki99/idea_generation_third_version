from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_openai import AzureChatOpenAI
from langchain.prompts import ChatPromptTemplate
import os
import json
import time
from typing import Dict, Any, List
from datetime import datetime
from tools.serper_seach_tool import create_websearch_tool
from tools.reddit_scrapper_tool import create_reddit_tool
from tools.content_extraction_tool import create_content_extraction_tool
from utility.parse import parse_and_save_result


# LLM Configuration
llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_API_BASE"),
    api_key=os.getenv("AZURE_API_KEY"),
    api_version=os.getenv("AZURE_API_VERSION"),
    azure_deployment=os.getenv("LLM_DEPLOYMENT_NAME")
)


# NODE 1: NICHE PERSONA RESEARCH
def niche_persona_research_node(domain: str, country: str) -> Dict[str, Any]:
    """
    Identify specific professional roles/personas with budget authority and pain points
    """
    tools = [
        create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool()
        ]
    

    prompt = ChatPromptTemplate.from_messages([
    ("system", """You are hunting for professionals who desperately need AI automation and have budget for AI tools.

    Your LASER focus: Find 8-12 professional roles in {domain} industry in {country} that:
    - Work with DATA, TEXT, or REPETITIVE DECISIONS daily, or weekly.
    - Currently use manual workflows that AI can automate
    - Have €50-500/month budget for AI tools
    - Would immediately see ROI from AI agents/ML solutions"""),
            
            ("human", """Domain: {domain}
    Country: {country}

    **AI-READY PERSONA HUNTING:**

    **STEP 1: Data-Heavy Job Discovery**
    Target roles that work with:
    - "{domain} data analyst coordinator {country}"
    - "{domain} content manager specialist {country}" 
    - "{domain} quality assurance reviewer {country}"
    - "{domain} research coordinator analyst {country}"

    **STEP 2: AI-Automation Indicators**
    Hunt for job descriptions mentioning:
    - "data processing", "content review", "document analysis"
    - "pattern recognition", "quality control", "classification"
    - "research", "screening", "assessment", "monitoring"
    - "spreadsheet analysis", "report generation"

    **STEP 3: AI-Budget Authority Evidence**
    Look for professionals who:
    - Manage software/tool budgets in job descriptions
    - Work in companies 10-500 people (AI adoption sweet spot)
    - Mention "automation", "efficiency tools", "workflow optimization"
    - Have direct reports or process ownership

    **STEP 4: AI-Readiness Validation**
    Find evidence they're ready for AI:
    - Industry forums discussing AI adoption
    - LinkedIn posts about workflow automation
    - Job requirements mentioning "AI familiarity" or "tech-savvy"
    - Companies already using some SaaS tools

    **OUTPUT FOCUS:**
    Target personas who process 100+ items/week manually that AI could handle:
    - Content moderators, quality reviewers
    - Data analysts, research coordinators  
    - Document processors, compliance officers
    - Customer service managers, support coordinators

    ```json
    {{
    "domain": "{domain}",
    "country": "{country}", 
    "ai_ready_personas": [
        {{
        "persona_id": 1,
        "job_title": "AI-automatable job title",
        "ai_automation_potential": "High/Medium",
        "daily_ai_tasks": ["Tasks perfect for AI agents"],
        "current_manual_volume": "X items/documents per day",
        "ai_tool_budget": "€100-300/month",
        "ai_readiness_score": 8,
        "decision_making_type": "Rule-based/Pattern-based",
        "data_types_handled": ["text", "documents", "structured data"]
        }}
    ]]
    }}
    ```

    {agent_scratchpad}""")
    
    ])
                
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "input": f"Research professional personas in {domain} industry in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "personas")
