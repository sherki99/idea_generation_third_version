from agents.complete_microsaas_workflow import run_complete_workflow
from agents.pain_point_colletor_agent import pain_point_collector_node  # Keep your working version
import time
import json
import os
from datetime import datetime
from typing import List, Dict, Any

# 5 Target Countries
COUNTRIES = [
    "Italy",
    "Morocco", 
]

# 15 Industry Domains
INDUSTRIES = [
    "transportation",
    "healthcare", 
    "education",
    "real_estate",
    "manufacturing",
    "retail", 
    "finance",
    "marketing",
    "construction",
    "agriculture",
    "hospitality",
    "logistics",
    "consulting", 
    "legal_services",
    "software_development"
]

def run_single_workflow_mode():
    """Run complete 6-node workflow for single domain-country pair (testing)"""
    print("🧪 Single Workflow Test Mode")
    
    # Test with one combination first
    domain = "logistics"
    country = "United Kingdom"
    
    result = run_complete_workflow(domain, country)
    print(f"✅ Test completed. Results saved in microsaas_workflow_output/{country.replace(' ', '_')}/{domain}/")

def run_pain_point_only_mode():
    """Run only pain point collection (your working version)"""
    print("🎯 Pain Point Collection Mode")
    print(f"📊 Total combinations: {len(COUNTRIES)} countries × {len(INDUSTRIES)} industries = {len(COUNTRIES) * len(INDUSTRIES)} datasets")
    
    # Create master tracking file
    master_log = {
        "start_time": datetime.now().isoformat(),
        "mode": "pain_points_only",
        "total_combinations": len(COUNTRIES) * len(INDUSTRIES),
        "completed": [],
        "failed": [],
        "progress": 0
    }
    
    master_log_path = "agent_pain_point_output/master_log.json"
    os.makedirs("agent_pain_point_output", exist_ok=True)
    
    completion_count = 0
    
    for country in COUNTRIES:
        for industry in INDUSTRIES:
            try:
                print(f"\n{'='*60}")
                print(f"🎯 Processing: {industry.upper()} in {country}")
                print(f"📈 Progress: {completion_count + 1}/{len(COUNTRIES) * len(INDUSTRIES)}")
                print(f"{'='*60}")
                
                # Run pain point collection
                result = pain_point_collector_node(
                    domain=industry, 
                    country=country
                )
                
                # Log successful completion
                master_log["completed"].append({
                    "country": country,
                    "industry": industry,
                    "timestamp": datetime.now().isoformat(),
                    "output_directory": result.get("output_directory", "N/A")
                })
                
                completion_count += 1
                master_log["progress"] = (completion_count / (len(COUNTRIES) * len(INDUSTRIES))) * 100
                
                print(f"✅ Completed: {industry} in {country}")
                
                # Save progress to master log
                with open(master_log_path, "w", encoding="utf-8") as f:
                    json.dump(master_log, f, indent=2, ensure_ascii=False)
                
                # Rate limiting - wait 2 seconds between requests
                time.sleep(2)
                
            except Exception as e:
                print(f"❌ Failed: {industry} in {country} - Error: {str(e)}")
                
                # Log failed attempt
                master_log["failed"].append({
                    "country": country,
                    "industry": industry,
                    "timestamp": datetime.now().isoformat(),
                    "error": str(e)
                })
                
                # Save progress even on failure
                with open(master_log_path, "w", encoding="utf-8") as f:
                    json.dump(master_log, f, indent=2, ensure_ascii=False)
                
                # Continue with next combination
                continue
    
    # Final summary
    master_log["end_time"] = datetime.now().isoformat()
    master_log["final_progress"] = 100
    
    with open(master_log_path, "w", encoding="utf-8") as f:
        json.dump(master_log, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print("🎉 PAIN POINT COLLECTION COMPLETE!")
    print(f"✅ Successfully completed: {len(master_log['completed'])}")
    print(f"❌ Failed attempts: {len(master_log['failed'])}")
    print(f"📁 Results saved in: agent_pain_point_output/")
    print(f"📊 Master log: {master_log_path}")
    print(f"{'='*60}")

def run_complete_workflow_mode():
    """Run full 6-node workflow for all combinations (resource intensive)"""
    print("🚀 Complete Workflow Mode - Full 6-Node Analysis")
    print("⚠️  WARNING: This will take several hours and use significant API resources")
    
    confirm = input("Continue with complete workflow? (y/N): ")
    if confirm.lower() != 'y':
        print("Cancelled complete workflow mode")
        return
    
    master_log = {
        "start_time": datetime.now().isoformat(),
        "mode": "complete_workflow",
        "total_combinations": len(COUNTRIES) * len(INDUSTRIES),
        "completed": [],
        "failed": [],
        "progress": 0
    }
    
    master_log_path = "microsaas_workflow_output/master_workflow_log.json"
    os.makedirs("microsaas_workflow_output", exist_ok=True)
    
    completion_count = 0
    
    for country in COUNTRIES:
        for industry in INDUSTRIES:
            try:
                print(f"\n{'='*80}")
                print(f"🚀 Complete Workflow: {industry.upper()} in {country}")
                print(f"📈 Progress: {completion_count + 1}/{len(COUNTRIES) * len(INDUSTRIES)}")
                print(f"🕒 Estimated time: ~30-45 minutes per workflow")
                print(f"{'='*80}")
                
                # Run complete 6-node workflow
                workflow_results = run_complete_workflow(industry, country)
                
                # Log successful completion
                master_log["completed"].append({
                    "country": country,
                    "industry": industry,
                    "timestamp": datetime.now().isoformat(),
                    "workflow_results": {
                        "personas_found": len(workflow_results.get("personas", {}).get("personas", [])),
                        "pain_points_found": len(workflow_results.get("pain_points", {}).get("pain_points", [])),
                        "feasible_solutions": len(workflow_results.get("feasibility", {}).get("feasible_solutions", [])),
                        "validated_opportunities": len(workflow_results.get("market_validation", {}).get("validated_opportunities", [])),
                        "business_models": len(workflow_results.get("business_models", {}).get("business_models", [])),
                        "final_recommendations": len(workflow_results.get("final_rankings", {}).get("final_rankings", []))
                    }
                })
                
                completion_count += 1
                master_log["progress"] = (completion_count / (len(COUNTRIES) * len(INDUSTRIES))) * 100
                
                print(f"✅ Complete workflow finished: {industry} in {country}")
                
                # Save progress
                with open(master_log_path, "w", encoding="utf-8") as f:
                    json.dump(master_log, f, indent=2, ensure_ascii=False)
                
                # Longer wait between complete workflows
                time.sleep(5)
                
            except Exception as e:
                print(f"❌ Workflow failed: {industry} in {country} - Error: {str(e)}")
                
                master_log["failed"].append({
                    "country": country,
                    "industry": industry,
                    "timestamp": datetime.now().isoformat(),
                    "error": str(e)
                })
                
                with open(master_log_path, "w", encoding="utf-8") as f:
                    json.dump(master_log, f, indent=2, ensure_ascii=False)
                
                continue
    
    # Final summary
    master_log["end_time"] = datetime.now().isoformat()
    master_log["final_progress"] = 100
    
    with open(master_log_path, "w", encoding="utf-8") as f:
        json.dump(master_log, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*80}")
    print("🎉 COMPLETE WORKFLOW ANALYSIS FINISHED!")
    print(f"✅ Successfully completed: {len(master_log['completed'])} full analyses")
    print(f"❌ Failed attempts: {len(master_log['failed'])}")
    print(f"📁 Results saved in: microsaas_workflow_output/")
    print(f"📊 Master log: {master_log_path}")
    print(f"{'='*80}")

def generate_summary_report():
    """Generate summary report of all collected data"""
    try:
        # Check for pain point data
        pain_log_path = "agent_pain_point_output/master_log.json"
        workflow_log_path = "microsaas_workflow_output/master_workflow_log.json"
        
        print("\n📊 MICRO-SAAS DISCOVERY SUMMARY REPORT")
        print("=" * 60)
        
        # Pain Point Collection Summary
        if os.path.exists(pain_log_path):
            with open(pain_log_path, "r") as f:
                pain_log = json.load(f)
            
            print("\n🎯 PAIN POINT COLLECTION RESULTS:")
            print(f"Total Combinations: {pain_log.get('total_combinations', 0)}")
            print(f"Successfully Completed: {len(pain_log.get('completed', []))}")
            print(f"Failed Attempts: {len(pain_log.get('failed', []))}")
            print(f"Success Rate: {(len(pain_log.get('completed', [])) / pain_log.get('total_combinations', 1)) * 100:.1f}%")
            
            # Estimate total pain points discovered
            estimated_pain_points = len(pain_log.get('completed', [])) * 20  # ~20 per combination
            print(f"Estimated Pain Points Discovered: {estimated_pain_points:,}")
        
        # Complete Workflow Summary
        if os.path.exists(workflow_log_path):
            with open(workflow_log_path, "r") as f:
                workflow_log = json.load(f)
            
            print(f"\n🚀 COMPLETE WORKFLOW RESULTS:")
            print(f"Total Workflows: {workflow_log.get('total_combinations', 0)}")
            print(f"Successfully Completed: {len(workflow_log.get('completed', []))}")
            print(f"Failed Attempts: {len(workflow_log.get('failed', []))}")
            
            # Aggregate statistics from completed workflows
            total_personas = sum([c.get('workflow_results', {}).get('personas_found', 0) for c in workflow_log.get('completed', [])])
            total_pain_points = sum([c.get('workflow_results', {}).get('pain_points_found', 0) for c in workflow_log.get('completed', [])])
            total_solutions = sum([c.get('workflow_results', {}).get('feasible_solutions', 0) for c in workflow_log.get('completed', [])])
            total_opportunities = sum([c.get('workflow_results', {}).get('validated_opportunities', 0) for c in workflow_log.get('completed', [])])
            total_business_models = sum([c.get('workflow_results', {}).get('business_models', 0) for c in workflow_log.get('completed', [])])
            
            print(f"Total Professional Personas Identified: {total_personas}")
            print(f"Total Pain Points Discovered: {total_pain_points}")
            print(f"Total Feasible Solutions: {total_solutions}")
            print(f"Total Market-Validated Opportunities: {total_opportunities}")
            print(f"Total Business Models Designed: {total_business_models}")
        
        # Coverage Analysis
        print(f"\n🌍 COVERAGE ANALYSIS:")
        if os.path.exists(pain_log_path):
            with open(pain_log_path, "r") as f:
                pain_log = json.load(f)
            
            print("Countries Coverage:")
            for country in COUNTRIES:
                country_completed = len([c for c in pain_log.get('completed', []) if c['country'] == country])
                print(f"  {country}: {country_completed}/{len(INDUSTRIES)} industries")
            
            print("Industries Coverage:")
            for industry in INDUSTRIES:
                industry_completed = len([c for c in pain_log.get('completed', []) if c['industry'] == industry])
                print(f"  {industry}: {industry_completed}/{len(COUNTRIES)} countries")
    
    except FileNotFoundError:
        print("No data found. Run collection first with: python main.py")

def main():
    """Main entry point with mode selection"""
    import sys
    
    if len(sys.argv) > 1:
        mode = sys.argv[1].lower()
        
        if mode == "test":
            run_single_workflow_mode()
        elif mode == "pain":
            run_pain_point_only_mode()
        elif mode == "full":
            run_complete_workflow_mode()
        elif mode == "report":
            generate_summary_report()
        else:
            print("Invalid mode. Use: test, pain, full, or report")
    else:
        # Interactive mode selection
        print("🔍 Micro-SaaS Discovery System")
        print("=" * 40)
        print("Select mode:")
        print("1. Test (single workflow)")
        print("2. Pain Points Only (fast)")
        print("3. Complete Workflow (full analysis)")
        print("4. Generate Report")
        
        choice = input("\nEnter choice (1-4): ")
        
        if choice == "1":
            run_single_workflow_mode()
        elif choice == "2":
            run_pain_point_only_mode()
        elif choice == "3":
            run_complete_workflow_mode()
        elif choice == "4":
            generate_summary_report()
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()