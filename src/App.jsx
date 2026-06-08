import { useEffect, useState } from "react";

export default function App() {
  const [data, setData] = useState(null);
  const [engine, setEngine] = useState("cpsat");

  async function load() {
    const r = await fetch("http://127.0.0.1:8000/solve", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ engine }),
    });
    setData(await r.json());
  }

  useEffect(() => { load(); }, [engine]);

  return (
    <div style={{ maxWidth: 1100, margin: "2rem auto", fontFamily: "ui-sans-serif", padding: "0 1rem" }}>
      <h1 style={{ color: "#1a1a1a" }}>Task Scheduler Optimization Dashboard</h1>
      <div style={{ marginBottom: "1.5rem" }}>
        <label style={{ fontWeight: "bold", marginRight: "0.5rem" }}>Engine Selection: </label>
        <select value={engine} onChange={e => setEngine(e.target.value)} style={{ padding: "0.4rem", borderRadius: "4px", border: "1px solid #ccc" }}>
          <option value="cpsat">CP-SAT Solver (Optimal)</option>
          <option value="greedy">Greedy Heuristic (Fast)</option>
        </select>
      </div>
      
      {data && (
        <>
          <div style={{ background: "#f4f4f5", padding: "1rem", borderRadius: "8px", marginBottom: "1.5rem" }}>
            <p style={{ margin: "0 0 0.5rem 0" }}><b>On-Time Delivery Rate:</b> {data.kpis.on_time_pct}%</p>
            <p style={{ margin: "0 0 0.5rem 0" }}><b>Total Operational Lateness:</b> {data.kpis.total_lateness_h} hours</p>
            <div>
              <b>Resource Capacity Utilization:</b>
              <div style={{ marginTop: "0.25rem" }}>
                {Object.entries(data.kpis.utilization_h).map(([rid, h]) => (
                  <span key={rid} style={{ marginRight: 16, background: "#e4e4e7", padding: "2px 8px", borderRadius: "4px", fontSize: 14 }}>
                    {rid}: {h}h
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div style={{ marginTop: 24 }}>
            <h3>Timeline Gantt Visualizer (Hours from $t_0$)</h3>
            <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
              {Array.from(new Set(data.plan.map(p => p.res_id))).map(rid => {
                const rows = data.plan.filter(p => p.res_id === rid);
                return (
                  <div key={rid} style={{ display: "flex", alignItems: "center" }}>
                    <div style={{ width: 60, fontWeight: "bold" }}>{rid}</div>
                    <div style={{ flex: 1, position: "relative", height: 32, background: "#fafafa", border: "1px solid #e4e4e7", borderRadius: "4px" }}>
                      {rows.map((p, i) => (
                        <div key={i} title={`Task: ${p.task_id} | Window: ${p.start}h - ${p.end}h`}
                          style={{
                            position: "absolute",
                            left: `${p.start * 12}px`,
                            width: `${(p.end - p.start) * 12}px`,
                            height: "100%",
                            background: "#3b82f6",
                            color: "#fff",
                            fontSize: 11,
                            fontWeight: "bold",
                            textAlign: "center",
                            lineHeight: "32px",
                            borderRadius: "2px",
                            boxShadow: "inset 0 0 4px rgba(0,0,0,0.15)"
                          }}>
                          {p.task_id}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </>
      )}
    </div>
  );
}