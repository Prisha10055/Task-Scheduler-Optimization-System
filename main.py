import uvicorn
import json
from src.cpsat_solver import read_csvs, solve_cpsat
from src.metrics import kpis

if __name__ == "__main__":
    print("--- TASK SCHEDULER OPTIMIZATION SYSTEM INTERFACE ---")
    tasks, resources = read_csvs()
    print(f"Loaded {len(tasks)} tasks and {len(resources)} resources successfully.")
    
    print("\nExecuting CP-SAT Optimizer Core Engine...")
    status, plan = solve_cpsat(tasks, resources, horizon=72)
    
    summary = kpis(plan, tasks)
    print("\n--- OPTIMIZATION REPORT SUMMARY ---")
    print(json.dumps(summary, indent=2))
    
    with open("outputs/schedule_report.json", "w") as f:
        json.dump({"plan": plan, "kpis": summary}, f, indent=2)
    print("\nSaved execution report to outputs/schedule_report.json.")
    
    print("\nInitializing API Interface Tier at http://127.0.0.1:8000")
    uvicorn.run("src.app:app", host="127.0.0.1", port=8000, reload=False)