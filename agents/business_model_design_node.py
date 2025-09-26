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

# NODE 5: BUSINESS MODEL DESIGN  
def business_model_design_node(domain: str, country: str, validated_opportunities_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Design complete business models for validated opportunities
    """
    tools =[create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool()]    
    
    opportunities = validated_opportunities_data.get("validated_opportunities", [])
    opportunities_summary = "\n".join([f"- {o.get('problem_title', 'Unknown')}: Market Score {o.get('overall_market_score', 'N/A')}" for o in opportunities])
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a micro-SaaS business strategist specializing in B2B business model design.

Create complete business models including:
- Pricing strategy and revenue projections
- Customer acquisition strategy  
- Competitive positioning
- Financial projections"""),
        
        ("human", """Domain: {domain}
Country: {country}

Validated Opportunities:
{opportunities_summary}

**COMPREHENSIVE BUSINESS MODEL DESIGN:**

**STEP 1: Pricing Strategy Development**
For each opportunity:
- Value-based pricing calculation (time/money saved by customer)
- Competitive pricing analysis from market research
- Pricing tier structure (freemium, basic, pro, enterprise)
- Usage-based vs subscription model evaluation

**STEP 2: Customer Acquisition Strategy**
Design GTM approach:
- Primary marketing channels identified from market access research
- Content marketing strategy (SEO keywords, industry content topics)
- Partnership opportunities (integrations, referrals)  
- Sales process design (self-serve vs assisted)

**STEP 3: Financial Projections**
Calculate realistic projections:
- Customer acquisition rate estimates (monthly signups)
- Churn rate expectations for industry/price point
- Customer lifetime value (LTV) calculations
- Revenue milestones: $1K, $10K, $50K, $100K MRR timelines

**STEP 4: Competitive Positioning**
Define market position:
- Key differentiators vs existing solutions
- Unique value proposition messaging
- Feature prioritization for MVP
- Brand positioning in market

**OUTPUT FORMAT:**
```json
{{
  "domain": "{domain}",
  "country": "{country}",
  "business_models": [
    {{
      "opportunity_id": 1,
      "problem_title": "Original problem title",
      "business_model": {{
        "pricing_strategy": {{
          "model_type": "Subscription/Usage-based",
          "pricing_tiers": [
            {{"tier": "Basic", "price": "$49/month", "features": ["List"]}},
            {{"tier": "Pro", "price": "$149/month", "features": ["List"]}}
          ],
          "value_justification": "Saves X hours/week worth $Y"
        }},
        "customer_acquisition": {{
          "primary_channels": ["SEO", "Content", "Partnerships"],
          "content_strategy": ["Blog topics", "SEO keywords"],
          "acquisition_cost_estimate": "$50-150 CAC",
          "sales_cycle": "Self-serve with 7-day trial"
        }},
        "financial_projections": {{
          "month_6_mrr": 2000,
          "month_12_mrr": 8000,
          "month_24_mrr": 25000,
          "ltv_estimate": 1200,
          "unit_economics": "LTV:CAC = 8:1"
        }},
        "competitive_positioning": {{
          "key_differentiators": ["Main advantages"],
          "value_proposition": "One-sentence positioning",
          "mvp_features": ["Core features for launch"],
          "market_category": "How to position in market"
        }}
      }},
      "business_score": 9.2,
      "investment_required": "$5K-15K",
      "time_to_revenue": "3-4 months"
    }}
  ],
  "top_opportunities": 5,
  "recommended_priority": "Highest scoring opportunities"
}}
```

Focus on opportunities with clear paths to $10K+ MRR within 12 months.

{agent_scratchpad}""")
    ])
    
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "opportunities_summary": opportunities_summary,
        "input": f"Design business models for {domain} opportunities in {country}"
    })
    
    return parse_and_save_result(result, domain, country, "business_models")
