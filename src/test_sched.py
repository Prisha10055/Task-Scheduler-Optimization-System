import src.greedy as greedy
from src.cpsat_solver import read_csvs, solve_cpsat

def assert_feasible(plan, tasks, resources):
    T = {t["task_id"]: t for t in tasks}
    skills = {r["res_id"]: r["skills"] for r in resources}
    windows = {r["res_id"]: (r["start"], r["end"]) for r in resources}
    P = {p["task_id"]: p for p in plan}
    
    for t in tasks:
        for d in t["deps"]:
            assert P[t["task_id"]]["start"] >= P[d]["end"], f"Dependency violated: {d} must finish before {t['task_id']} starts"
            
    for p in plan:
        tid = p["task_id"]
        rid = p["res_id"]
        assert T[tid]["skill"] in skills[rid], f"Skill mismatch: {rid} cannot execute {tid}"
        s, e = windows[rid]
        mod_s = p["start"] % 24
        mod_e = p["end"] % 24 if p["end"] % 24 != 0 else 24
        assert s <= mod_s <= e, f"Task {tid} start outside shift window"
        assert s <= (mod_e if mod_e >= mod_s else e) <= e, f"Task {tid} end outside shift window"

def test_cpsat_feasible():
    tasks, resources = read_csvs()
    status, plan = solve_cpsat(tasks, resources, horizon=72)
    assert_feasible(plan, tasks, resources)

def test_greedy_feasible():
    tasks, resources = read_csvs()
    plan = greedy.greedy_schedule(tasks, resources, horizon=72)
    assert_feasible(plan, tasks, resources)