import os
from typing import Dict, Any
import json

def parse_and_save_result(result: Dict[str, Any], domain: str, country: str, node_name: str) -> Dict[str, Any]:
    """Parse agent result and save to organized file structure"""
    result_output = result.get("output", "No output")
    
    # Create directory structure
    output_dir = f"microsaas_workflow_output/{country.replace(' ', '_')}/{domain.replace(' ', '_')}"
    os.makedirs(output_dir, exist_ok=True)
    
    # Try to parse JSON from output
    parsed_data = {"raw_output": result_output}
    try:
        if "```json" in result_output:
            json_start = result_output.find("```json") + 7
            json_end = result_output.find("```", json_start)
            json_content = result_output[json_start:json_end].strip()
            parsed_data = json.loads(json_content)
    except:
        pass
    
    # Save files
    json_file = os.path.join(output_dir, f"{node_name}.json")
    md_file = os.path.join(output_dir, f"{node_name}_summary.md")
    
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
    
    with open(md_file, "w", encoding="utf-8") as f:
        f.write(f"# {node_name.title().replace('_', ' ')} - {domain} in {country}\n\n")
        f.write(result_output)
    
    print(f"✅ {node_name.title()} completed for {domain} in {country}")
    return parsed_data