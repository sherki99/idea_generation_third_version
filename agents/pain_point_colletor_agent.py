from langchain.agents import create_openai_functions_agent, AgentExecutor
from tools.serper_seach_tool import create_websearch_tool
from tools.reddit_scrapper_tool import create_reddit_tool
from tools.content_extraction_tool import create_content_extraction_tool
from tools.producthunt_tool import create_producthunt_tool
from tools.twitter_tool import create_twitter_tool
from langchain_openai import AzureChatOpenAI
import os
from langchain.prompts import PromptTemplate, ChatPromptTemplate
import json
from typing import Dict, Any, List
import time

# Load LLM
llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_API_BASE"),
    api_key=os.getenv("AZURE_API_KEY"),
    api_version=os.getenv("AZURE_API_VERSION"),
    azure_deployment=os.getenv("LLM_DEPLOYMENT_NAME")
)

def pain_point_collector_node(domain: str = "transportation", country: str = "United Kingdom", ) -> Dict[str, str]:
    # Create tools
    tools = [
        create_websearch_tool(),
        create_reddit_tool(),
        create_content_extraction_tool(),
        create_producthunt_tool(),
        create_twitter_tool()
        
    ]

    # Enhanced prompt for pain point discovery
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a B2B micro-SaaS pain point detective specializing in finding specific, actionable problems that can be solved with simple automation or AI tools.

            Your mission: Find 20+ SPECIFIC pain points in the {domain} industry within {country} that meet these criteria:
            - Takes 30 minutes to 4 hours per week of manual work
            - Experienced by professionals with $50-500/month tool budgets  
            - Currently solved with spreadsheets, copy-paste, or manual processes
            - Can be automated with APIs, data processing, or simple AI

            Focus on CONCRETE problems, not abstract concepts."""),
                    
            ("human", """Domain: {domain}
            Country: {country}

            Execute this systematic search strategy:

            **STEP 1: Professional Role Research**
            Search for: "{domain} professionals {country}" + "job titles" + "responsibilities"
            Find 5-8 specific job roles in this industry who do repetitive work.

            **STEP 2: Pain Point Mining** 
            For each role found, search these locations:
            - Reddit: r/{domain}, r/entrepreneur, r/smallbusiness + "{country}"
            - Professional forums and industry-specific communities  
            - LinkedIn posts mentioning workflows and frustrations
            - Software review sites (G2, Capterra) for industry tools

            **Keywords to track:**
            - "manually", "repetitive", "time-consuming", "spreadsheet hell"
            - "copy-paste", "takes forever", "wish there was a tool"  
            - "automate this", "better way to do", "waste of time"

            **STEP 3: Extract Specific Problems**
            For each pain point found:
            - Extract the EXACT quote/complaint
            - Identify the specific manual task (be very specific)
            - Note time investment mentioned  
            - Identify the professional role affected
            - Note current workaround solutions

            **STEP 4: Solution Feasibility Quick Check**
            For each problem, assess if it can be solved with:
            - Simple API integrations (CRM, email, data sources)
            - Basic data processing/transformation  
            - Web scraping and automation
            - Simple AI (text processing, categorization)
            Rate feasibility 1-10, focus on 7+ scores.

            **OUTPUT FORMAT:**
            Return exactly this JSON structure:
            ```json
            {{
            "domain": "{domain}",
            "country": "{country}",  
            "pain_points": [
                {{
                "id": 1,
                "problem_title": "Specific 5-7 word problem description",
                "detailed_description": "Exact manual task with time estimates", 
                "target_persona": "Specific job title/role",
                "evidence_quote": "Direct quote from source",
                "source_url": "URL where found",
                "time_investment": "X hours per week/month",
                "current_workaround": "How they solve it now",
                "feasibility_score": 8,
                "solution_approach": "Technical approach (API + automation)",
                "monetization_hint": "$X/month value proposition"
                }}
            ]
            ```

            Find AT LEAST 20 pain points. Be systematic and thorough.

            {agent_scratchpad}""")
        ])

    # Create agent
    agent = create_openai_functions_agent(llm, tools, prompt=prompt)
    
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        return_intermediate_steps=True,
        max_iterations=10
    )
    
    # Run the agent
    result = agent_executor.invoke({
        "domain": domain,
        "country": country,
        "input": f"Find specific pain points for {domain} industry in {country}"
    })
    
    result_output = result.get("output", "No summary")
    
    # Create organized output structure
    output_dir = f"agent_pain_point_output/{country.replace(' ', '_')}/{domain.replace(' ', '_')}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Save main results as JSON and Markdown
    json_file_path = os.path.join(output_dir, "pain_points.json")
    md_file_path = os.path.join(output_dir, "problems_summary.md")
    
    # Try to parse JSON from output
    try:
        if "```json" in result_output:
            json_start = result_output.find("```json") + 7
            json_end = result_output.find("```", json_start)
            json_content = result_output[json_start:json_end].strip()
            parsed_data = json.loads(json_content)
            
            # Save JSON
            with open(json_file_path, "w", encoding="utf-8") as f:
                json.dump(parsed_data, f, indent=2, ensure_ascii=False)
        else:
            parsed_data = {"raw_output": result_output}
    except:
        parsed_data = {"raw_output": result_output}
    
    # Save markdown summary
    with open(md_file_path, "w", encoding="utf-8") as f:
        f.write(f"# Pain Points Summary: {domain} in {country}\n\n")
        f.write(result_output)
    
    # Save intermediate steps
    steps_file_path = os.path.join(output_dir, "intermediate_steps.txt")
    with open(steps_file_path, "w", encoding="utf-8") as f:
        f.write("# Intermediate Steps\n\n")
        for i, step in enumerate(result.get("intermediate_steps", [])):
            f.write(f"## Step {i+1}\n")
            f.write(f"Action: {step[0] if len(step) > 0 else 'N/A'}\n")  
            f.write(f"Observation: {step[1] if len(step) > 1 else 'N/A'}\n\n")
    
    print(f"✅ Results saved in '{output_dir}'")
    
    return {
        "summary_output": result_output,
        "parsed_data": parsed_data,
        "output_directory": output_dir
    }

# The best micro-SaaS problems live in frustrations people express daily.
# Reddit → subreddits like r/startups, r/Entrepreneur, r/SaaS, r/SmallBusiness, r/AskProgramming, r/Productivity. Search: “I hate”, “How do I automate”, “Any tool for…”.
# Twitter/X & LinkedIn → see what professionals complain about in their workflow.
# Niche forums → industry-specific (lawyers, accountants, e-commerce sellers, etc.).
# Product Hunt comments → look for “this tool is good, but missing X”.
# 💡 Tip: Use a scraper + simple keyword search (annoying, time-consuming, manual, repetitive) to automate collection of pain points.

# but the maoin point the main goola of the all agent is to find a small species a small niche problem that people faces that can go from beign b2b problem or b22c 
# problem to find any idea that can be solved because can be autmated sicne my skills I am an ai expert, we deep knowledge of machine learnoign and ai agents workflows, I ma goign to foucs on buildign the part regaidnt to the workflow and build as api then fron end will be related ot some one else, I want idea that cna really brign value ot people, so the can pay a subspbtion for it, beauce is to good, but need also to be so niche thsi problemthat I ma solvign so niche that virng valei t o certian gripu pe0eple of couse I wna ot make money with it I ma sure they are market that I odnto kneo which can bring valei to it  I want
# laverage this to build complex workflow  that can solve really problem thansk to that I aam buildign thsi workflow for coming up with new ideas to develeop 
# by the code see above is part of a big ecosyets thsi first part is just to collett niche I woul liek ot help ot improve firts and have much more a cleat idea of type of wokrlo thta can really give hwat i want tppose th eidea and giv ea opnion honets opniton 