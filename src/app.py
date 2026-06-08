from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
import json
import src.greedy as greedy
from src.cpsat_solver import read_csvs, solve_cpsat
from src.metrics import kpis

app = FastAPI()

def get_db():
    conn = sqlite3.connect("sched.db", check_same_thread=False)
    conn.execute("CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, engine TEXT, plan TEXT, kpis TEXT)")
    return conn

class SolveReq(BaseModel):
    engine: str = "cpsat"   # "greedy" | "cpsat"
    horizon: int = 72
    objective: str = "lateness"

@app.post("/solve")
def solve(req: SolveReq):
    tasks, resources = read_csvs()
    if req.engine == "greedy":
        plan = greedy.greedy_schedule(tasks, resources, horizon=req.horizon)
    else:
        _, plan = solve_cpsat(tasks, resources, horizon=req.horizon, objective=req.objective)
    summary = kpis(plan, tasks)
    
    db = get_db()
    db.execute("INSERT INTO runs(engine,plan,kpis) VALUES(?,?,?)", (req.engine, json.dumps(plan), json.dumps(summary)))
    db.commit()
    return {"plan": plan, "kpis": summary}

class WhatIfReq(BaseModel):
    add_task: dict | None = None
    change_capacity: dict | None = None

@app.post("/whatif")
def whatif(req: WhatIfReq):
    tasks, resources = read_csvs()
    if req.add_task:
        t = req.add_task
        t["deps"] = [d for d in (t.get("depends_on") or "").split("|") if d]
        tasks.append({
            "task_id": t["task_id"],
            "dur": int(t["duration_h"]),
            "ddl": int(t["deadline_h"]), 
            "prio": int(t["priority"]), 
            "skill": t["skill"], 
            "deps": t["deps"]
        })
    if req.change_capacity:
        for r in resources:
            if r["res_id"] == req.change_capacity["res_id"]:
                r["end"] = int(req.change_capacity["shift_end_h"])
                
    _, plan = solve_cpsat(tasks, resources)
    return {"plan": plan, "kpis": kpis(plan, tasks)}