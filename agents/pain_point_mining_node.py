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


# NODE 2: PAIN POINT MINING (Enhanced version of your existing one)
def pain_point_mining_node(domain: str, country: str, personas_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Hunt for specific pain points for each identified persona
    """
    tools =[create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool()]    
    
    
    personas_list = personas_data.get("personas", [])
    personas_summary = "\n".join([f"- {p.get('job_title', 'Unknown')}: {p.get('key_responsibilities', [])}" for p in personas_list])
    

    prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an AI solution detective hunting for problems that ONLY AI/ML can solve efficiently.

    TARGET PAIN POINTS:
    - Text processing/analysis (NLP tasks)
    - Pattern recognition in data
    - Document classification/extraction  
    - Decision automation based on rules
    - Content generation/optimization
    - Data matching/deduplication
    - Workflow orchestration

    IGNORE: Basic web scraping, simple CRUD apps, reporting dashboards"""),
            
            ("human", """Domain: {domain}
    Country: {country}

    AI-Ready Personas:
    {personas_summary}

    **AI-AUTOMATABLE PAIN HUNTING:**

    **STEP 1: AI-Perfect Problem Patterns**
    Search for complaints about tasks that scream "AI AGENT":

    **Text/Document Processing:**
    - "manually reviewing", "reading through documents", "extracting information"
    - "categorizing content", "checking compliance", "quality reviewing"
    - "summarizing reports", "writing responses", "content moderation"

    **Data Pattern Recognition:**
    - "spotting anomalies", "identifying trends", "matching records"
    - "fraud detection", "risk assessment", "quality scoring"
    - "customer segmentation", "lead qualification"

    **Decision Automation:**
    - "making same decisions repeatedly", "following rules to decide"
    - "prioritizing requests", "routing inquiries", "approval workflows"
    - "scheduling optimization", "resource allocation"

    **Multi-Step Workflows:**
    - "copy data between systems", "multi-step verification"
    - "generate reports from multiple sources", "cross-reference data"

    **STEP 2: AI-Solution Evidence Collection**
    For each problem, validate it's AI-ready:
    - Volume: 50+ repetitive instances per week
    - Rules: Clear decision criteria or patterns
    - Data: Structured/semi-structured input available
    - Output: Standardized results expected

    **STEP 3: Current AI-Gap Analysis**
    Find evidence of AI-solvable problems:
    - "wish AI could do this", "perfect for automation"
    - "takes human judgment but follows patterns"
    - "would pay for AI to handle this"
    - Failed attempts with basic automation tools

    **OUTPUT FOCUS - AI-SPECIFIC PROBLEMS:**
    ```json
    {{
    "domain": "{domain}",
    "country": "{country}",
    "ai_solvable_problems": [
        {{
        "problem_id": 1,
        "problem_title": "AI-automatable task title",
        "ai_solution_type": "NLP/ML Classification/Agent Workflow/Document AI",
        "manual_workflow": "Exact current process described",
        "ai_automation_potential": "90 percent automatable",
        "volume_metrics": "X items processed per day/week",
        "decision_criteria": "Rules/patterns AI can learn",
        "input_data_type": "Text/Images/Structured data",
        "ai_complexity_level": "Basic NLP/Advanced ML/Multi-agent",
        "current_time_cost": "X hours per week",
        "willingness_to_pay_signals": ["Evidence they'd pay for AI"],
        "ai_solution_confidence": 9
        }}
    ]],
    "high_ai_potential_count": 20
    }}
    ```

    Focus ONLY on problems where AI provides 10x improvement over humans.

    {agent_scratchpad}""")
        ])
  
            
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "personas_summary": personas_summary,
        "input": f"Hunt for pain points in {domain} for identified personas in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "pain_points")
