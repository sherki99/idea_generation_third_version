from typing import Dict, Any 
from agents.niche_persona_research_node import niche_persona_research_node
from agents.pain_point_mining_node import pain_point_mining_node
from agents.solution_feasibility_node import solution_feasibility_node
from agents.market_validation_node import market_validation_node
from agents.business_model_design_node import business_model_design_node
from agents.final_ranking_node import final_ranking_node
import time


def run_complete_workflow(domain: str, country: str) -> Dict[str, Any]:
    """
    Execute the complete 6-node micro-SaaS discovery workflow
    """
    print(f"\n🚀 Starting Complete Workflow: {domain} in {country}")
    print("=" * 60)
    
    workflow_results = {}
    
    try:
        # Node 1: Niche Persona Research
        print("📊 Node 1: Researching Professional Personas...")
        personas_data = niche_persona_research_node(domain, country)
        workflow_results["personas"] = personas_data
        time.sleep(2)
        
        # Node 2: Pain Point Mining  
        print("🎯 Node 2: Mining Pain Points...")
        pain_points_data = pain_point_mining_node(domain, country, personas_data)
        workflow_results["pain_points"] = pain_points_data
        time.sleep(2)
        
        # Node 3: Solution Feasibility
        print("⚙️ Node 3: Assessing Technical Feasibility...")
        feasibility_data = solution_feasibility_node(domain, country, pain_points_data)
        workflow_results["feasibility"] = feasibility_data
        time.sleep(2)
        
        # Node 4: Market Validation
        print("💰 Node 4: Validating Market Potential...")
        validation_data = market_validation_node(domain, country, feasibility_data)
        workflow_results["market_validation"] = validation_data
        time.sleep(2)
        
        # Node 5: Business Model Design
        print("📈 Node 5: Designing Business Models...")
        business_models_data = business_model_design_node(domain, country, validation_data)
        workflow_results["business_models"] = business_models_data
        time.sleep(2)
        
        # Node 6: Final Ranking
        print("🏆 Node 6: Final Ranking & Recommendations...")
        final_data = final_ranking_node(domain, country, business_models_data)
        workflow_results["final_rankings"] = final_data
        
        print(f"✅ Complete workflow finished for {domain} in {country}")
        return workflow_results
        
    except Exception as e:
        print(f"❌ Workflow failed at step: {str(e)}")
        return workflow_results