def kpis(plan, tasks):
    T = {t["task_id"]: t for t in tasks}
    late = 0
    ontime = 0
    util = {}
    for p in plan:
        t = T[p["task_id"]]
        L = max(0, p["end"] - t["ddl"])
        late += L
        ontime += 1 if L == 0 else 0
        util[p["res_id"]] = util.get(p["res_id"], 0) + (p["end"] - p["start"])
    return {
        "tasks": len(plan),
        "on_time_pct": round(100 * ontime / len(plan), 1) if plan else 0.0,
        "total_lateness_h": late,
        "utilization_h": util
    }