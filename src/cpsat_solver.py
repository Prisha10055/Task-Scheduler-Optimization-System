from ortools.sat.python import cp_model
import src.greedy as greedy

def read_csvs(tasks_csv="data/tasks.csv", resources_csv="data/resources.csv"):
    return greedy.load_tasks(tasks_csv), greedy.load_resources(resources_csv)

def solve_cpsat(tasks, resources, horizon=72, objective="lateness"):
    m = cp_model.CpModel()
    H = horizon
    
    T = {t["task_id"]: t for t in tasks}
    R = {r["res_id"]: r for r in resources}
    skills = {rid: R[rid]["skills"] for rid in R}
    
    start = {tid: m.NewIntVar(0, H, f"start_{tid}") for tid in T}
    end = {tid: m.NewIntVar(0, H, f"end_{tid}") for tid in T}
    dur = {tid: T[tid]["dur"] for tid in T}
    itv = {tid: m.NewIntervalVar(start[tid], dur[tid], end[tid], f"itv_{tid}") for tid in T}
    
    x = {(tid, rid): m.NewBoolVar(f"x_{tid}_{rid}") for tid in T for rid in R if T[tid]["skill"] in skills[rid]}
    
    for tid in T:
        m.Add(sum(x.get((tid, rid), 0) for rid in R) == 1)
        
    for rid in R:
        itvs = []
        for tid in T:
            if (tid, rid) in x:
                itvs.append(m.NewOptionalIntervalVar(start[tid], dur[tid], end[tid], x[(tid, rid)], f"itv_{tid}_{rid}"))
        m.AddNoOverlap(itvs)
        
    for tid in T:
        for dep in T[tid]["deps"]:
            m.Add(start[tid] >= end[dep])
            
    for (tid, rid), var in x.items():
        st = start[tid]
        s = R[rid]["start"]
        e = R[rid]["end"]
        k = m.NewIntVar(0, H // 24 + 3, f"k_{tid}_{rid}")
        m.Add(st >= s + 24 * k).OnlyEnforceIf(var)
        m.Add(end[tid] <= e + 24 * k).OnlyEnforceIf(var)
        
    laten = {}
    for tid in T:
        ddl = T[tid]["ddl"]
        laten[tid] = m.NewIntVar(0, H, f"late_{tid}")
        m.Add(laten[tid] >= end[tid] - ddl)
        m.Add(laten[tid] >= 0)
        
    if objective == "lateness":
        m.Minimize(sum((10 * (6 - T[tid]["prio"])) * laten[tid] for tid in T))
    elif objective == "makespan":
        Cmax = m.NewIntVar(0, H, "Cmax")
        m.AddMaxEquality(Cmax, [end[tid] for tid in T])
        m.Minimize(Cmax)
    else:
        Cmax = m.NewIntVar(0, H, "Cmax")
        m.AddMaxEquality(Cmax, [end[tid] for tid in T])
        m.Minimize(1 * sum(laten.values()) + 0.1 * Cmax)
        
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0
    solver.parameters.num_search_workers = 8
    
    status = solver.Solve(m)
    res = []
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        for tid in T:
            rid = next((r for (t, r), var in x.items() if t == tid and solver.Value(var) == 1), None)
            res.append({"task_id": tid, "res_id": rid, "start": solver.Value(start[tid]), "end": solver.Value(end[tid])})
    return status, res