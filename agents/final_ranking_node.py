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



# Load LLM
llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_API_BASE"),
    api_key=os.getenv("AZURE_API_KEY"),
    api_version=os.getenv("AZURE_API_VERSION"),
    azure_deployment=os.getenv("LLM_DEPLOYMENT_NAME")
)


def final_ranking_node(domain: str, country: str, business_models_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Rank all opportunities and provide final recommendations
    """
    tools =[create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool()]    
    
    business_models = business_models_data.get("business_models", [])
    models_summary = "\n".join([f"- {m.get('problem_title', 'Unknown')}: Score {m.get('business_score', 'N/A')}" for m in business_models])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a micro-SaaS investment advisor providing final recommendations on the best opportunities to pursue.

Rank opportunities based on:
- Revenue potential and timeline
- Implementation feasibility  
- Market strength and accessibility
- Risk factors and mitigation"""),
        
        ("human", """Domain: {domain}
Country: {country}

Business Models Developed:
{models_summary}

**FINAL EVALUATION & RANKING:**

**STEP 1: Multi-Factor Scoring**
Evaluate each opportunity on:
- Revenue Potential (30%): Projected MRR and growth rate
- Market Strength (25%): Size, competition, willingness to pay
- Technical Feasibility (20%): Implementation complexity and timeline  
- Market Access (15%): Customer acquisition difficulty
- Risk Factors (10%): Competition, technical, market risks

**STEP 2: Risk Assessment**
Identify key risks for top opportunities:
- Technical implementation challenges
- Competition threats and barriers to entry
- Market adoption risks
- Customer acquisition difficulties

**STEP 3: Resource Requirements**
Calculate total requirements:
- Development time and expertise needed
- Marketing budget for customer acquisition
- Ongoing operational costs
- Team requirements

**STEP 4: Strategic Recommendations**
Provide actionable next steps:
- Priority order for implementation
- Resource allocation suggestions
- Timeline recommendations
- Risk mitigation strategies

**OUTPUT FORMAT:**
```json
{{
  "domain": "{domain}",
  "country": "{country}",
  "final_rankings": [
    {{
      "rank": 1,
      "opportunity_title": "Problem title",
      "overall_score": 9.1,
      "scoring_breakdown": {{
        "revenue_potential": 9.2,
        "market_strength": 8.8,
        "technical_feasibility": 9.5,
        "market_access": 8.5,
        "risk_score": 8.0
      }},
      "projected_outcomes": {{
        "12_month_mrr": 15000,
        "time_to_first_revenue": "2-3 months",
        "break_even_timeline": "6-8 months",
        "investment_required": "$8K"
      }},
      "key_risks": ["Major risks identified"],
      "risk_mitigation": ["How to address risks"],
      "next_steps": ["Immediate actions to take"],
      "recommendation": "Immediate Priority - Start Development"
    }}
  ],
  "executive_summary": {{
    "top_3_recommendations": ["Priority opportunities"],
    "total_opportunities_evaluated": 15,
    "market_potential_assessment": "Strong/Medium/Weak",
    "overall_domain_attractiveness": 8.5,
    "strategic_insights": ["Key findings about this market"]
  }}
}}
```

Provide clear, actionable recommendations with specific next steps.

{agent_scratchpad}""")
    ])
    
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "models_summary": models_summary,
        "input": f"Rank and recommend final opportunities for {domain} in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "final_rankings")
