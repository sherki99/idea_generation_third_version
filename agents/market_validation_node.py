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
from tools.producthunt_tool import create_producthunt_tool
from tools.twitter_tool import create_twitter_tool



# Load LLM
llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_API_BASE"),
    api_key=os.getenv("AZURE_API_KEY"),
    api_version=os.getenv("AZURE_API_VERSION"),
    azure_deployment=os.getenv("LLM_DEPLOYMENT_NAME")
)


# NODE 4: MARKET VALIDATION
def market_validation_node(domain: str, country: str, feasible_solutions_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate market size, competition, and willingness to pay for feasible solutions
    """
    tools =[create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool(),
        create_producthunt_tool(),
        create_twitter_tool()
        ]    
    
    solutions = feasible_solutions_data.get("feasible_solutions", [])
    solutions_summary = "\n".join([f"- {s.get('problem_title', 'Unknown')}: {s.get('technical_approach', '')}" for s in solutions])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a market validation specialist focused on B2B micro-SaaS opportunities. 

Validate each solution for:
- Addressable market size
- Competition analysis  
- Pricing willingness evidence
- Market accessibility"""),
        
        ("human", """Domain: {domain}
Country: {country}

Feasible Solutions to Validate:
{solutions_summary}

**COMPREHENSIVE MARKET VALIDATION:**

**STEP 1: Market Size Research**
For each solution, estimate:
- Total number of professionals with this problem in {country}
- Search: "number of [job title] professionals {country}"
- Industry reports, LinkedIn job counts, government labor statistics
- Market growth trends and projections

**STEP 2: Competition Analysis**  
Research existing solutions:
- Direct competitors (exact problem solvers)
- Indirect competitors (partial solutions/workarounds)
- Pricing models and ranges discovered
- User complaints about existing tools (feature gaps)
- Market positioning opportunities

**STEP 3: Willingness to Pay Evidence**
Find pricing signals:
- Current spending on partial solutions mentioned
- Budget ranges discussed in forums/reviews
- ROI calculations (time saved vs cost)
- Price sensitivity indicators from complaints

**STEP 4: Market Access Assessment**
Evaluate customer acquisition:
- Professional communities and channels identified
- Content marketing opportunities (SEO potential)
- Partnership possibilities
- Sales complexity (self-serve vs sales-assisted)

**SCORING FRAMEWORK:**
- Market Size: 1000+ people = 7+, 5000+ people = 9+
- Competition: Clear gaps = 8+, no good solutions = 9+  
- Budget Evidence: Spending mentioned = 8+, specific amounts = 9+
- Access: Clear channels = 7+, multiple channels = 9+

**OUTPUT FORMAT:**
```json
{{
  "domain": "{domain}",
  "country": "{country}",
  "validated_opportunities": [
    {{
      "pain_id": 1,
      "problem_title": "Original problem title",
      "market_size_estimate": 5000,
      "market_size_score": 9,
      "competition_analysis": {{
        "direct_competitors": ["List of direct competitors"],
        "indirect_competitors": ["Partial solutions"],
        "pricing_ranges": ["$X-Y/month discovered"],
        "feature_gaps": ["What's missing in market"]
      }},
      "willingness_to_pay": {{
        "evidence_found": ["Budget mentions/ROI data"],
        "estimated_price_range": "$50-150/month",
        "budget_score": 8
      }},
      "market_access": {{
        "primary_channels": ["How to reach customers"],
        "content_opportunities": ["SEO/content topics"],
        "accessibility_score": 8
      }},
      "overall_market_score": 8.5,
      "recommendation": "High Priority"
    }}
  ],
  "high_potential_count": 8,
  "total_validated": 12
}}
```

Prioritize opportunities with overall scores 8+ and clear market evidence.

{agent_scratchpad}""")

])
    
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "solutions_summary": solutions_summary,
        "input": f"Validate market potential for {domain} solutions in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "market_validation")

