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

llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_API_BASE"),
    api_key=os.getenv("AZURE_API_KEY"),
    api_version=os.getenv("AZURE_API_VERSION"),
    azure_deployment=os.getenv("LLM_DEPLOYMENT_NAME")
)


# NODE 3: SOLUTION FEASIBILITY CHECK
def solution_feasibility_node(domain: str, country: str, pain_points_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Assess technical feasibility of solving each pain point with AI/automation
    """
    tools =[create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool()]    
    
    
    ai_problems  = pain_points_data.get("pain_points", [])
    problems_summary  = "\n".join([f"- {p.get('problem_title', 'Unknown')}: {p.get('detailed_description', '')}" for p in ai_problems])
    
    prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an AI implementation specialist focused on MICRO-SAAS solutions buildable for under €500.

    FEASIBILITY CRITERIA:
    - Uses existing AI APIs (OpenAI, Anthropic, Google) 
    - Deployable on €20-50/month infrastructure
    - No custom ML model training required
    - Development time: 2-6 weeks solo
    - Clear AI advantage over traditional solutions"""),
            
            ("human", """Domain: {domain}
    Country: {country}

    AI Problems to Evaluate:
    {problems_summary}

    **AI/ML FEASIBILITY FRAMEWORK:**

    **STEP 1: AI Implementation Pathway**
    For each problem, determine exact AI approach:

    **High Feasibility (Score 9-10):**
    - OpenAI/Anthropic API calls for text processing
    - Pre-trained models via HuggingFace
    - Simple prompt engineering solutions
    - Basic ML with scikit-learn
    - Document AI with existing APIs

    **Medium Feasibility (Score 7-8):**
    - Multi-step AI agent workflows
    - Combination of multiple AI APIs
    - Custom fine-tuning of existing models
    - RAG (Retrieval-Augmented Generation) systems
    - Computer vision with pre-trained models

    **Lower Feasibility (Score 5-6):**
    - Custom deep learning models
    - Real-time ML inference requirements
    - Complex multi-modal AI systems
    - Heavy computational requirements

    **STEP 2: €500 Budget Breakdown**
    Calculate realistic costs:
    - AI API costs: €20-100/month
    - Hosting: €10-50/month (Vercel, Railway, Fly.io)
    - Database: €0-20/month (Supabase, PlanetScale)
    - Domain/misc: €10/month
    - Development tools: €0-50 one-time

    **STEP 3: Technical Stack Assessment**
    Research available tools/APIs:
    - OpenAI GPT-4/GPT-3.5 for text processing
    - Anthropic Claude for analysis tasks
    - Google Vision/Document AI for document processing
    - HuggingFace models for classification
    - LangChain for agent workflows

    **STEP 4: 1-Month Solo Development Reality Check**
    Estimate development complexity:
    - Week 1: AI integration and core logic
    - Week 2: User interface and auth
    - Week 3: Payment integration and testing
    - Week 4: Deployment and optimization

    **OUTPUT - AI-FOCUSED FEASIBILITY:**
    ```json
    {{
    "domain": "{domain}",
    "country": "{country}",
    "ai_feasible_solutions": [
        {{
        "problem_id": 1,
        "problem_title": "Original AI problem",
        "ai_feasibility_score": 9,
        "ai_implementation_plan": {{
            "primary_ai_tech": "OpenAI GPT-4 + function calling",
            "secondary_tools": ["LangChain", "Vector DB"],
            "architecture": "Next.js + Supabase + OpenAI API",
            "development_weeks": 4,
            "technical_complexity": "Medium"
        }},
        "cost_breakdown": {{
            "monthly_ai_costs": "€50-150",
            "hosting_costs": "€25/month", 
            "total_monthly_opex": "€75-175",
            "initial_development_cost": "€200"
        }},
        "ai_advantage": "10x faster than manual, 95% accuracy",
        "deployment_confidence": "High",
        "scalability_potential": "1000+ users on same infrastructure"
        }}
    ]],
    "€500_viable_solutions": 12,
    "immediate_buildable": 8
    }}
    ```

    Focus on AI solutions with clear API pathways and proven implementation patterns.

    {agent_scratchpad}""")
        ])
            
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "problems_summary": problems_summary,
        "input": f"Assess technical feasibility for {domain} solutions in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "feasibility")
