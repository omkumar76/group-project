import { useEffect, useMemo, useState } from "react";
import ProducerConsumer from "./components/ProducerConsumer";
import ReadersWriters from "./components/ReadersWriters";
import MiniFileSystem from "./components/MiniFileSystem";

const API = "http://127.0.0.1:5000/api";
const modules = [
  { id: 1, title: "Process & Thread Simulator", shortTitle: "Process & Thread", icon: "⚙️", description: "Create processes and threads, manage states and context switching." },
  { id: 2, title: "CPU Scheduling Laboratory", shortTitle: "CPU Scheduling", icon: "📊", description: "Compare FCFS, SJF, Round Robin and Priority scheduling." },
  { id: 3, title: "Synchronization Playground", shortTitle: "Synchronization", icon: "🔒", description: "Producer-consumer, readers-writers, dining philosophers and sleeping barber." },
  { id: 4, title: "Deadlock Analyzer", shortTitle: "Deadlock Analyzer", icon: "💀", description: "Use the Banker's algorithm to detect safe and unsafe states." },
  { id: 5, title: "Memory Management", shortTitle: "Memory Mgmt", icon: "🧠", description: "Allocate memory using First Fit, Best Fit and Worst Fit." },
  { id: 6, title: "Virtual Memory", shortTitle: "Virtual Memory", icon: "📄", description: "Page tables and FIFO, LRU and Optimal page replacement." },
  { id: 7, title: "Mini File System", shortTitle: "File System", icon: "📁", description: "Manage files and directories on a FAT-based virtual disk using the explorer, editor and shell." }
];
const syncItems = [
  { id: "producer", title: "Producer–Consumer", icon: "📦", description: "Shared buffer, semaphores and mutex." },
  { id: "readers", title: "Readers–Writers", icon: "📖", description: "Concurrent readers and exclusive writers." },
  { id: "dining", title: "Dining Philosophers", icon: "🍽️", description: "Competing philosophers and shared forks." },
  { id: "barber", title: "Sleeping Barber", icon: "💈", description: "Waiting room, barber and arriving customers." }
];
function Panel({ title, children, className="" }) { return <section className={`rounded-xl border border-slate-700 bg-slate-800/80 p-5 ${className}`}><h3 className="mb-4 text-base font-semibold text-slate-100">{title}</h3>{children}</section>; }
function Field({ label, ...props }) { return <label className="block text-xs text-slate-400">{label}<input {...props} className="mt-1 w-full rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white outline-none focus:border-blue-500" /></label>; }
function Select({ label, value, onChange, options }) { return <label className="block text-xs text-slate-400">{label}<select value={value} onChange={e=>onChange(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white">{options.map(x=><option key={x.value} value={x.value}>{x.label}</option>)}</select></label>; }
function Btn({ children, onClick, tone="blue", disabled=false }) { return <button disabled={disabled} onClick={onClick} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-40">{children}</button>; }
function Stat({ label, value }) { return <div className="rounded-lg bg-slate-900 p-3"><p className="text-xs text-slate-400">{label}</p><p className="mt-1 text-xl font-bold text-blue-300">{value}</p></div>; }
function ErrorLine({ children }) { return children ? <p className="mt-3 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{children}</p> : null; }

const STATE_STYLE = {
  New: "border-slate-500 bg-slate-600/40 text-slate-200",
  Ready: "border-amber-500/50 bg-amber-500/20 text-amber-300",
  Running: "border-green-500/50 bg-green-600/20 text-green-300",
  Waiting: "border-purple-500/50 bg-purple-500/20 text-purple-300",
  Terminated: "border-red-500/50 bg-red-600/20 text-red-300",
};
const STATE_HELP = {
  New: "Just created. The PCB exists but it is not in the ready queue yet.",
  Ready: "In the ready queue, waiting for the CPU.",
  Running: "Using the CPU right now (one process at a time here).",
  Waiting: "Blocked until an I/O or event finishes.",
  Terminated: "Finished or killed. Its resources are freed.",
};
const LIFE_CYCLE = ["New", "Ready", "Running", "Waiting", "Terminated"];

function StateBadge({ state }) {
  return <span className={`rounded border px-2 py-0.5 text-xs font-semibold ${STATE_STYLE[state]}`}>{state}</span>;
}

const fmtTime = t => new Date(t * 1000).toLocaleTimeString();

// Turns "from -> to" into a button the student understands.
function moveFor(from, to) {
  if (to === "Running") return { label: "Dispatch", tip: "Give it the CPU. A process that is running now gets preempted." };
  if (to === "Ready") {
    if (from === "New") return { label: "Admit", tip: "New → Ready: put it in the ready queue." };
    if (from === "Waiting") return { label: "I/O done", tip: "Waiting → Ready: the I/O or event it waited for finished." };
    return { label: "Preempt", tip: "Running → Ready: take the CPU away; it can run again later." };
  }
  if (to === "Waiting") return { label: "Wait for I/O", tip: "Running → Waiting: it blocks until an I/O or event completes." };
  return { label: "Terminate", tip: "End it and free its resources.", danger: true };
}

function MoveButtons({ item, onMove }) {
  return <>{item.allowed_next.map(to => {
    const m = moveFor(item.state, to);
    return <button key={to} title={m.tip} onClick={() => onMove(item, to)}
      className={`rounded px-2 py-1 text-xs ${m.danger ? "bg-red-900 hover:bg-red-800" : "bg-slate-700 hover:bg-slate-600"}`}>{m.label}</button>;
  })}</>;
}

function ProcessSimulator() {
  const [processes, setProcesses] = useState([]), [threads, setThreads] = useState([]);
  const [name, setName] = useState(""), [priority, setPriority] = useState("1"), [memory, setMemory] = useState("128");
  const [pid, setPid] = useState(""), [threadName, setThreadName] = useState("Worker"), [burst, setBurst] = useState("5");
  const [error, setError] = useState(""), [current, setCurrent] = useState(null);
  const [events, setEvents] = useState([]), [switches, setSwitches] = useState(0);
  const [sel, setSel] = useState(null);

  async function request(path, opts = {}) {
    const r = await fetch(API + path, { headers: { "Content-Type": "application/json" }, ...opts });
    const d = await r.json();
    if (!r.ok) throw Error(d.error || "Request failed");
    return d;
  }
  async function refresh() {
    try {
      const [p, t, log] = await Promise.all([request("/processes"), request("/threads"), request("/process-log")]);
      setProcesses(p.processes); setThreads(t.threads);
      setEvents(log.events); setSwitches(log.context_switches);
      const c = await fetch(API + "/processes/current");
      setCurrent(c.ok ? await c.json() : null);
      setError("");
    } catch (e) { setError("Backend unavailable. Start Flask with: python app.py"); }
  }
  useEffect(() => { refresh(); }, []);
  async function act(fn) { try { await fn(); await refresh(); } catch (e) { setError(e.message); } }

  const moveProcess = (p, to) => act(() =>
    to === "Running" ? request(`/processes/${p.pid}/context-switch`, { method: "POST" })
    : to === "Terminated" ? request(`/processes/${p.pid}`, { method: "DELETE" })
    : request(`/processes/${p.pid}/state`, { method: "PATCH", body: JSON.stringify({ state: to }) }));
  const moveThread = (t, to) => act(() =>
    to === "Terminated" ? request(`/threads/${t.tid}`, { method: "DELETE" })
    : request(`/threads/${t.tid}/state`, { method: "PATCH", body: JSON.stringify({ state: to }) }));

  const byPid = Object.fromEntries(processes.map(p => [p.pid, p]));
  const lastChange = p => p.history[p.history.length - 1].time;
  const readyQueue = processes.filter(p => p.state === "Ready").sort((a, b) => lastChange(a) - lastChange(b));
  const blocked = processes.filter(p => p.state === "Waiting");
  const shown = sel ?? (processes.length ? { type: "p", id: processes[processes.length - 1].pid } : null);
  const inspected = shown ? (shown.type === "p" ? byPid[shown.id] : threads.find(t => t.tid === shown.id)) : null;

  return <div className="space-y-5">
    <div className="sticky top-2 z-20 rounded-lg bg-slate-900"><ErrorLine>{error}</ErrorLine></div>
    <Panel title="Process life cycle (live)">
      <div className="grid gap-2 sm:grid-cols-5">
        {LIFE_CYCLE.map(s => {
          const here = processes.filter(p => p.state === s);
          return <div key={s} className="rounded-lg bg-slate-900 p-3">
            <div className="flex items-center justify-between"><StateBadge state={s} /><span className="text-lg font-bold">{here.length}</span></div>
            <p className="mt-2 text-xs text-slate-400">{STATE_HELP[s]}</p>
            <div className="mt-2 flex flex-wrap gap-1">{here.map(p => <span key={p.pid} className="rounded bg-slate-700 px-2 py-0.5 text-xs">P{p.pid} {p.name}</span>)}</div>
          </div>;
        })}
      </div>
      <p className="mt-3 text-xs text-slate-400">Allowed moves: New → Ready (admit) · Ready → Running (dispatch) · Running → Ready (preempt) · Running → Waiting (wait for I/O) · Waiting → Ready (I/O done) · any live state → Terminated. Anything else is rejected, just like in a real OS.</p>
    </Panel>

    <Panel title="CPU and queues">
      <div className="mb-4 grid gap-3 sm:grid-cols-4">
        <Stat label="Total processes" value={processes.length} />
        <Stat label="Total threads" value={threads.length} />
        <Stat label="CPU is running" value={current ? `P${current.pid} ${current.name}` : "Idle"} />
        <Stat label="Context switches" value={switches} />
      </div>
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-lg bg-slate-900 p-3"><p className="text-xs text-slate-400">Ready queue (next to run is on the left)</p>
          <div className="mt-2 flex flex-wrap gap-1">{readyQueue.length ? readyQueue.map((p, i) => <span key={p.pid} className="rounded bg-amber-500/20 px-2 py-1 text-xs text-amber-200">{i > 0 && "→ "}P{p.pid}</span>) : <span className="text-xs text-slate-500">empty</span>}</div></div>
        <div className="rounded-lg bg-slate-900 p-3"><p className="text-xs text-slate-400">CPU</p>
          <div className="mt-2">{current ? <span className="rounded bg-green-600/20 px-2 py-1 text-xs text-green-200">P{current.pid} {current.name}</span> : <span className="text-xs text-slate-500">idle</span>}</div></div>
        <div className="rounded-lg bg-slate-900 p-3"><p className="text-xs text-slate-400">Blocked (waiting for I/O)</p>
          <div className="mt-2 flex flex-wrap gap-1">{blocked.length ? blocked.map(p => <span key={p.pid} className="rounded bg-purple-500/20 px-2 py-1 text-xs text-purple-200">P{p.pid}</span>) : <span className="text-xs text-slate-500">none</span>}</div></div>
      </div>
    </Panel>

    <Panel title="Create Process">
      <div className="grid gap-3 sm:grid-cols-4">
        <Field label="Process name" value={name} onChange={e => setName(e.target.value)} placeholder="e.g. Browser" />
        <Field label="Priority" type="number" min="1" value={priority} onChange={e => setPriority(e.target.value)} />
        <Field label="Memory (KB)" type="number" min="0" value={memory} onChange={e => setMemory(e.target.value)} />
        <div className="flex items-end"><Btn onClick={() => act(async () => {
          if (!name.trim()) throw Error("Enter a process name");
          await request("/processes", { method: "POST", body: JSON.stringify({ name, priority: Number(priority), memory: Number(memory) }) });
          setName("");
        })}>Create Process</Btn></div>
      </div>
      <p className="mt-3 text-xs text-slate-400">A new process starts in the <b>New</b> state. Use <b>Admit</b>, then <b>Dispatch</b>, to move it forward.</p>
    </Panel>

    <Panel title="Process Control">
      <div className="overflow-x-auto"><table className="w-full text-left text-xs">
        <thead className="text-slate-400"><tr>{["PID", "Name", "State", "Priority", "Memory", "Threads", "Possible moves"].map(x => <th className="p-2" key={x}>{x}</th>)}</tr></thead>
        <tbody>{processes.map(p => <tr key={p.pid} onClick={() => setSel({ type: "p", id: p.pid })}
          className={`cursor-pointer border-t border-slate-700 ${shown?.type === "p" && shown.id === p.pid ? "bg-slate-700/40" : ""}`}>
          <td className="p-2">P{p.pid}</td><td className="p-2">{p.name}</td><td className="p-2"><StateBadge state={p.state} /></td>
          <td className="p-2">{p.priority}</td><td className="p-2">{p.memory} KB</td><td className="p-2">{p.thread_ids.length}</td>
          <td className="p-2" onClick={e => e.stopPropagation()}><div className="flex flex-wrap gap-1">
            <MoveButtons item={p} onMove={moveProcess} />{!p.allowed_next.length && <span className="text-slate-500">none (terminated)</span>}</div></td>
        </tr>)}</tbody></table>
        {!processes.length && <p className="p-3 text-sm text-slate-500">No processes created yet.</p>}</div>
      <p className="mt-2 text-xs text-slate-400">Hover a button to see what it does. Click a row to inspect its PCB below.</p>
    </Panel>

    <Panel title="Create Thread">
      <div className="grid gap-3 sm:grid-cols-4">
        <Select label="Parent process" value={pid} onChange={setPid} options={[{ value: "", label: "Select process" }, ...processes.filter(p => p.state !== "Terminated").map(p => ({ value: String(p.pid), label: `P${p.pid} — ${p.name}` }))]} />
        <Field label="Thread name" value={threadName} onChange={e => setThreadName(e.target.value)} />
        <Field label="Burst time" type="number" min="0" value={burst} onChange={e => setBurst(e.target.value)} />
        <div className="flex items-end"><Btn disabled={!pid} onClick={() => act(async () => {
          await request(`/processes/${pid}/threads`, { method: "POST", body: JSON.stringify({ name: threadName, burst_time: Number(burst) }) });
        })}>Add Thread</Btn></div>
      </div>
      <p className="mt-3 text-xs text-slate-400">Threads live inside a process and <b>share its memory</b>. A thread can only run while its parent process is Running, and only one thread per process runs at a time here.</p>
      <div className="mt-4 space-y-2">{threads.map(t => <div key={t.tid} onClick={() => setSel({ type: "t", id: t.tid })}
        className={`flex cursor-pointer flex-wrap items-center justify-between gap-2 rounded-lg bg-slate-900 p-3 text-sm ${shown?.type === "t" && shown.id === t.tid ? "ring-1 ring-blue-500" : ""}`}>
        <span className="flex flex-wrap items-center gap-2">T{t.tid} · {t.name} · in P{t.pid} · burst {t.burst_time} · <StateBadge state={t.state} />
          <span className="text-xs text-slate-400">shares P{t.pid}'s {byPid[t.pid]?.memory ?? 0} KB</span></span>
        <span className="flex flex-wrap gap-1" onClick={e => e.stopPropagation()}><MoveButtons item={t} onMove={moveThread} /></span>
      </div>)}{!threads.length && <p className="text-sm text-slate-500">No threads yet.</p>}</div>
    </Panel>

    <Panel title={inspected ? (shown.type === "p" ? `PCB (Process Control Block) of P${inspected.pid} ${inspected.name}` : `TCB (Thread Control Block) of T${inspected.tid} ${inspected.name}`) : "Control block inspector"}>
      {!inspected ? <p className="text-sm text-slate-500">Create a process, then click it to see the record the OS keeps for it.</p> : <>
        <div className="grid gap-2 text-sm sm:grid-cols-4">
          {(shown.type === "p"
            ? [["PID", inspected.pid], ["Name", inspected.name], ["State", inspected.state], ["Priority", inspected.priority], ["Memory", `${inspected.memory} KB`], ["Created", fmtTime(inspected.creation_time)], ["Thread IDs", inspected.thread_ids.length ? inspected.thread_ids.map(i => `T${i}`).join(", ") : "none"]]
            : [["Thread ID", inspected.tid], ["Parent process", `P${inspected.pid}`], ["Name", inspected.name], ["State", inspected.state], ["Burst time", inspected.burst_time], ["Created", fmtTime(inspected.creation_time)], ["Memory", `shared with P${inspected.pid}`]]
          ).map(([k, v]) => <div key={k} className="rounded-lg bg-slate-900 p-3"><p className="text-xs text-slate-400">{k}</p><p className="mt-1 font-semibold">{v}</p></div>)}
        </div>
        <h4 className="mt-4 text-sm font-semibold">State history</h4>
        <ol className="mt-2 space-y-1 text-xs text-slate-300">{inspected.history.map((h, i) => <li key={i} className="rounded bg-slate-900 px-3 py-2">
          <span className="font-mono text-slate-400">{fmtTime(h.time)}</span> · {h.from ? `${h.from} → ${h.to}` : `created as ${h.to}`} <span className="text-slate-400">({h.reason})</span></li>)}</ol>
      </>}
    </Panel>

    <Panel title="What the OS just did (event log)">
      <ul className="max-h-80 space-y-2 overflow-auto text-xs">{events.map(e => <li key={e.seq} className="rounded-lg bg-slate-900 p-3">
        <span className="font-mono text-slate-500">#{e.seq} {fmtTime(e.time)}</span> <span className="text-slate-200">{e.text}</span>
        {e.detail?.length > 0 && <ol className="mt-1 list-decimal pl-5 text-slate-400">{e.detail.map((d, i) => <li key={i}>{d}</li>)}</ol>}
      </li>)}{!events.length && <li className="text-sm text-slate-500">Nothing has happened yet. Create a process to start.</li>}</ul>
    </Panel>
  </div>;
}

async function postJson(path, body) {
  const r = await fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  let d; try { d = await r.json(); } catch { throw Error("Invalid response from server"); }
  if (!r.ok) throw Error(d.error || "Request failed");
  return d;
}
const errText = e => e instanceof TypeError ? "Cannot connect to Flask backend. Start it with: python app.py" : e.message;

function CpuScheduling() {
 const [algo,setAlgo]=useState("FCFS"), [quantum,setQuantum]=useState("2"), [rows,setRows]=useState([{id:1,arrival:0,burst:5,priority:2},{id:2,arrival:1,burst:3,priority:1},{id:3,arrival:2,burst:4,priority:3}]), [result,setResult]=useState(null), [error,setError]=useState("");
async function run(){
  setError("");
  try{
    const payload={algorithm:algo,quantum:Number(quantum)||1,processes:rows.map(p=>({id:p.id,arrival:Number(p.arrival),burst:Number(p.burst),priority:Number(p.priority)}))};
    const r=await fetch(API+"/cpu-scheduling/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const d=await r.json();
    if(!r.ok) throw Error(d.error||"Scheduling request failed");
    setResult({done:d.results,gantt:d.gantt.map(g=>({id:g.process_id,start:g.start,end:g.end})),trace:d.trace||[],avgWait:d.average_waiting_time,avgTat:d.average_turnaround_time});
  }catch(e){
    setResult(null);
    setError(e instanceof TypeError?"Cannot connect to Flask backend. Start it with: python app.py":e.message);
  }
 }
 return <div className="space-y-5"><Panel title="Scheduling Configuration"><div className="grid gap-3 sm:grid-cols-3"><Select label="Algorithm" value={algo} onChange={v=>{setAlgo(v);setResult(null)}} options={["FCFS","SJF","Priority","Round Robin"].map(x=>({value:x,label:x}))}/>{algo==="Round Robin"&&<Field label="Time quantum" type="number" min="1" value={quantum} onChange={e=>setQuantum(e.target.value)}/>}<div className="flex items-end"><Btn onClick={run}>Run Scheduling</Btn></div></div><p className="mt-3 text-xs text-slate-400">Lower priority number means higher priority. SJF and Priority are non-preemptive.</p></Panel><ErrorLine>{error}</ErrorLine><Panel title="Process Input"><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-xs text-slate-400"><th className="p-2">Process</th><th className="p-2">Arrival</th><th className="p-2">Burst</th><th className="p-2">Priority</th><th/></tr></thead><tbody>{rows.map((p,i)=><tr key={p.id} className="border-t border-slate-700"><td className="p-2">P{p.id}</td>{["arrival","burst","priority"].map(k=><td className="p-2" key={k}><input type="number" min={k==="priority"?1:0} value={p[k]} onChange={e=>setRows(rows.map(x=>x.id===p.id?{...x,[k]:e.target.value}:x))} className="w-20 rounded bg-slate-900 p-2"/></td>)}<td><button onClick={()=>setRows(rows.filter(x=>x.id!==p.id))} className="text-red-400">Remove</button></td></tr>)}</tbody></table></div><button className="mt-3 rounded bg-slate-700 px-3 py-2 text-xs" onClick={()=>setRows([...rows,{id:Math.max(0,...rows.map(x=>x.id))+1,arrival:0,burst:3,priority:2}])}>+ Add Process</button></Panel>{result&&<><Panel title="Execution Timeline"><div className="flex min-h-16 flex-wrap items-stretch gap-1">{result.gantt.map((g,i)=><div key={i} className="flex min-w-14 flex-1 flex-col items-center justify-center rounded bg-blue-600/80 p-2 text-xs"><b>P{g.id}</b><span>{g.start}–{g.end}</span></div>)}</div></Panel>{result.trace?.length>0&&<Panel title="Scheduler Decision Log"><p className="mb-3 text-xs text-slate-400">Each row is one decision the scheduler made: the ready queue at that moment, who got the CPU, and why.</p><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-xs text-slate-400"><th className="p-2">Time</th><th className="p-2">Event</th><th className="p-2">Ready queue</th><th className="p-2">CPU given to</th><th className="p-2">Why</th></tr></thead><tbody>{result.trace.map((t,i)=><tr key={i} className="border-t border-slate-700"><td className="p-2 font-mono">{t.time}</td><td className="p-2"><span className={`rounded px-2 py-0.5 text-xs font-semibold ${t.event==="dispatch"?"bg-blue-600/30 text-blue-300":t.event==="preempt"?"bg-amber-500/20 text-amber-300":t.event==="finish"?"bg-green-600/20 text-green-300":"bg-slate-600/40 text-slate-300"}`}>{t.event}</span></td><td className="p-2 font-mono text-xs">{t.ready_queue.length?"["+t.ready_queue.map(id=>"P"+id).join(", ")+"]":"empty"}</td><td className="p-2">{t.chosen!==null?"P"+t.chosen:"—"}</td><td className="p-2 text-xs text-slate-300">{t.reason}</td></tr>)}</tbody></table></div></Panel>}<Panel title="Scheduling Results"><div className="mb-3 grid gap-3 sm:grid-cols-2"><Stat label="Average waiting time" value={result.avgWait.toFixed(2)}/><Stat label="Average turnaround time" value={result.avgTat.toFixed(2)}/></div><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-slate-400"><th className="p-2">Process</th><th className="p-2">Completion</th><th className="p-2">Turnaround</th><th className="p-2">Waiting</th></tr></thead><tbody>{result.done.map(p=><tr className="border-t border-slate-700" key={p.id}><td className="p-2">P{p.id}</td><td className="p-2">{p.completion}</td><td className="p-2">{p.turnaround}</td><td className="p-2">{p.waiting}</td></tr>)}</tbody></table></div></Panel></>}</div>;
}

function DeadlockAnalyzer(){
 const [alloc,setAlloc]=useState([[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]]),[max,setMax]=useState([[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]]),[available,setAvailable]=useState([3,3,2]),[out,setOut]=useState(null),[error,setError]=useState("");
 async function run(){
  setError("");
  try{
   const d=await postJson("/deadlock/analyze",{allocation:alloc,maximum:max,available});
   setOut({need:d.need,seq:d.safe_sequence,safe:d.safe,steps:d.steps||[]});
  }catch(e){setOut(null);setError(errText(e))}
 }
 function edit(setter,data,i,j,val){setter(data.map((r,ri)=>ri===i?r.map((v,c)=>c===j?Math.max(0,Number(val)||0):v):r))}
 return <div className="space-y-5"><Panel title="Banker's Algorithm"><p className="mb-4 text-xs text-slate-400">Edit Allocation, Maximum and Available resource values, then check whether the system is in a safe state. Sample has 5 processes and 3 resource types.</p><div className="grid gap-4 lg:grid-cols-2">{[["Allocation",alloc,setAlloc],["Maximum",max,setMax]].map(([title,data,setter])=><div key={title}><h4 className="mb-2 text-sm font-semibold">{title}</h4><div className="space-y-2">{data.map((r,i)=><div key={i} className="flex items-center gap-2 text-xs"><span className="w-8">P{i}</span>{r.map((v,j)=><input key={j} type="number" min="0" value={v} onChange={e=>edit(setter,data,i,j,e.target.value)} className="w-14 rounded bg-slate-900 p-2"/>)}</div>)}</div></div>)}</div><div className="mt-4"><h4 className="mb-2 text-sm font-semibold">Available Resources</h4><div className="flex gap-2">{available.map((v,i)=><input key={i} aria-label={`Available R${i}`} type="number" min="0" value={v} onChange={e=>setAvailable(available.map((x,j)=>j===i?Math.max(0,Number(e.target.value)||0):x))} className="w-16 rounded bg-slate-900 p-2"/>)}</div></div><button onClick={run} className="mt-4 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold">Check Safe State</button><ErrorLine>{error}</ErrorLine></Panel>{out&&<Panel title="Analysis Result"><p className={`text-lg font-bold ${out.safe?"text-green-400":"text-red-400"}`}>{out.safe?"SAFE STATE":"UNSAFE STATE"}</p><p className="mt-2 text-sm">Safe sequence: {out.safe?out.seq.join(" → "):"No complete safe sequence exists."}</p><h4 className="mt-4 text-sm font-semibold">Need Matrix (Maximum − Allocation)</h4>{out.need.map((r,i)=><p key={i} className="mt-1 text-sm text-slate-300">P{i}: [{r.join(", ")}]</p>)}{out.steps.length>0&&<><h4 className="mt-4 text-sm font-semibold">Step-by-step: who can finish, and resources freed</h4><div className="mt-2 overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left text-xs text-slate-400"><th className="p-2">Step</th><th className="p-2">Process</th><th className="p-2">Need</th><th className="p-2">Available before</th><th className="p-2">Available after finishing</th></tr></thead><tbody>{out.steps.map((st,i)=><tr key={i} className="border-t border-slate-700"><td className="p-2">{i+1}</td><td className="p-2">{st.process}</td><td className="p-2 font-mono text-xs">[{st.need.join(", ")}]</td><td className="p-2 font-mono text-xs">[{st.available_before.join(", ")}]</td><td className="p-2 font-mono text-xs text-green-300">[{st.available_after.join(", ")}]</td></tr>)}</tbody></table></div></>}</Panel>}</div>;
}

function MemoryManagement(){
 const [holes,setHoles]=useState([100,500,200,300,600]),[sizes,setSizes]=useState([212,417,112,426]),[method,setMethod]=useState("First Fit"),[alloc,setAlloc]=useState(null),[error,setError]=useState("");
 async function run(){
  setError("");
  try{
   const d=await postJson("/memory-management/allocate",{blocks:holes,processes:sizes,algorithm:method});
   setAlloc({res:d.allocations.map((a,i)=>({id:i+1,size:a.size,block:a.block??-1})),free:d.remaining_blocks,total:d.total_free_memory,largest:d.largest_free_block,frag:d.external_fragmentation});
  }catch(e){setAlloc(null);setError(errText(e))}
 }
 return <div className="space-y-5"><Panel title="Memory Allocation"><div className="grid gap-3 sm:grid-cols-2"><Select label="Allocation strategy" value={method} onChange={setMethod} options={["First Fit","Best Fit","Worst Fit"].map(x=>({value:x,label:x}))}/><div className="flex items-end"><Btn onClick={run}>Allocate Processes</Btn></div></div><p className="mt-4 text-xs text-slate-400">Enter memory block sizes and process sizes in KB, separated by commas.</p><Field label="Memory blocks (KB)" value={holes.join(",")} onChange={e=>setHoles(e.target.value.split(",").map(x=>Math.max(0,Number(x.trim())||0)))}/><div className="mt-3"><Field label="Process sizes (KB)" value={sizes.join(",")} onChange={e=>setSizes(e.target.value.split(",").map(x=>Math.max(0,Number(x.trim())||0)))}/></div><ErrorLine>{error}</ErrorLine></Panel>{alloc&&<Panel title="Allocation Map"><div className="space-y-3">{alloc.res.map(p=><div key={p.id} className="rounded-lg bg-slate-900 p-3 text-sm"><span className="font-semibold">Process P{p.id} ({p.size} KB)</span><span className={p.block<0?"ml-3 text-red-400":"ml-3 text-green-400"}>{p.block<0?"Not Allocated":`Allocated to Block ${p.block}`}</span></div>)}</div><h4 className="mt-4 text-sm font-semibold">Remaining block sizes</h4><div className="mt-2 flex flex-wrap gap-2">{alloc.free.map((v,i)=><span key={i} className="rounded bg-slate-700 px-3 py-2 text-xs">B{i+1}: {v} KB</span>)}</div><p className="mt-4 text-xs text-slate-400">Total free: {alloc.total} KB · Largest free block: {alloc.largest} KB · External fragmentation (free memory that is not in the largest block): {alloc.frag} KB.</p></Panel>}</div>;
}

function VirtualMemory(){
 const [pages,setPages]=useState("7,0,1,2,0,3,0,4,2,3,0,3,2"),[frames,setFrames]=useState(3),[algo,setAlgo]=useState("FIFO"),[result,setResult]=useState(null),[error,setError]=useState("");
 async function run(){
  setError("");
  try{
   const refs=pages.split(",").map(x=>x.trim()).filter(Boolean).map(Number);
   const d=await postJson("/virtual-memory/simulate",{pages:refs,frames:Number(frames),algorithm:algo});
   setResult({rows:d.steps,faults:d.page_faults,hits:d.page_hits,rate:(d.page_faults/d.reference_count*100).toFixed(1)});
  }catch(e){setResult(null);setError(errText(e))}
 }
 return <div className="space-y-5"><Panel title="Page Replacement Simulator"><div className="grid gap-3 sm:grid-cols-3"><Select label="Replacement algorithm" value={algo} onChange={setAlgo} options={["FIFO","LRU","Optimal"].map(x=>({value:x,label:x}))}/><Field label="Number of frames" type="number" min="1" max="10" value={frames} onChange={e=>setFrames(Math.max(1,Math.min(10,Number(e.target.value)||1)))}/><div className="flex items-end"><Btn onClick={run}>Simulate</Btn></div></div><div className="mt-3"><Field label="Page reference string" value={pages} onChange={e=>setPages(e.target.value)} /></div><ErrorLine>{error}</ErrorLine></Panel>{result&&<Panel title="Simulation Results"><div className="mb-4 grid gap-3 sm:grid-cols-3"><Stat label="Page faults" value={result.faults}/><Stat label="Page hits" value={result.hits}/><Stat label="Fault rate" value={`${result.rate}%`}/></div><div className="overflow-x-auto"><table className="w-full text-center text-xs"><thead><tr className="text-slate-400"><th className="p-2">Step</th><th>Page</th>{Array.from({length:frames},(_,i)=><th key={i}>Frame {i+1}</th>)}<th>Status</th></tr></thead><tbody>{result.rows.map(r=><tr key={r.step} className="border-t border-slate-700"><td className="p-2">{r.step}</td><td>{r.page}</td>{Array.from({length:frames},(_,i)=><td key={i} className="p-2">{r.frames[i]??"—"}</td>)}<td className={r.status==="Fault"?"text-red-400":"text-green-400"}>{r.status}</td></tr>)}</tbody></table></div></Panel>}</div>;
}

function DiningBarber({type}){
 const [status,setStatus]=useState(null),[error,setError]=useState("");
 const path=type==="dining"?"/dining-philosophers":"/sleeping-barber";
 async function refresh(){try{let r=await fetch(API+path+"/status");if(!r.ok)throw Error();setStatus(await r.json());setError("")}catch{setError("Cannot connect to Flask backend. Start python app.py.")}}
 useEffect(()=>{refresh();let t=setInterval(refresh,700);return()=>clearInterval(t)},[type]);
 async function action(route,body){try{let r=await fetch(API+path+route,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body||{})});let d=await r.json();if(!r.ok)throw Error(d.error);await refresh()}catch(e){setError(e.message)}}
 return <div className="space-y-5"><Panel title={type==="dining"?"Philosopher Table":"Barber Shop"}><div className="mb-4 grid gap-3 sm:grid-cols-3">{type==="dining"?<><Stat label="Philosophers" value={status?.total_philosophers??5}/><Stat label="Thinking / Hungry / Eating" value={status?.states?Object.values(status.states).join(" / "):"—"}/></>:<><Stat label="Barber" value={status?.barber_status||"—"}/><Stat label="Waiting customers" value={status?.waiting_customers?.length??0}/><Stat label="Waiting chairs" value={status?.waiting_chairs??3}/></>}</div>{type==="dining"?<div className="grid grid-cols-2 gap-2 sm:grid-cols-5">{Array.from({length:status?.total_philosophers||5},(_,i)=><div key={i} className="rounded-lg bg-slate-900 p-4 text-center"><div className="text-2xl">🍽️</div><b className="text-sm">P{i+1}</b><p className="mt-1 text-xs text-blue-300">{status?.states?.[i]||"Thinking"}</p><button onClick={()=>action("/dine",{philosopher_id:i})} className="mt-3 rounded bg-blue-700 px-2 py-1 text-xs">Start dining</button></div>)}</div>:<><p className="mb-3 text-sm text-slate-300">Current customer: {status?.current_customer??"None"}</p><button onClick={()=>action("/customer")} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold">Add Customer</button><p className="mt-3 text-xs text-slate-400">Waiting queue: {(status?.waiting_customers||[]).join(", ")||"Empty"}</p></>}</Panel><Panel title="Activity Log"><div className="max-h-64 space-y-2 overflow-auto">{(status?.log||[]).slice().reverse().map((l,i)=><p key={i} className="rounded bg-slate-900 p-2 text-xs text-slate-300">{typeof l==="string"?l:(l.message||JSON.stringify(l))}</p>)}</div><ErrorLine>{error}</ErrorLine></Panel></div>;
}

function SyncMenu({onSelect}){return <div className="grid gap-3 sm:grid-cols-2">{syncItems.map(s=><button key={s.id} onClick={()=>onSelect(s)} className="rounded-xl border border-slate-700 bg-slate-800 p-5 text-left hover:border-blue-500"><span className="text-2xl">{s.icon}</span><h3 className="mt-2 font-semibold">{s.title}</h3><p className="mt-1 text-xs text-slate-400">{s.description}</p></button>)}</div>}

export default function App(){
 const [active,setActive]=useState(null),[sync,setSync]=useState(null);
 const home=()=>{setActive(null);setSync(null);};
 const select=(m)=>{setActive(m);setSync(null);};
 return <div className="min-h-screen bg-[#0d1728] text-slate-100 md:flex">
 <aside className="w-full shrink-0 border-b border-slate-700 bg-slate-800 md:min-h-screen md:w-56 md:border-b-0 md:border-r"><button onClick={home} className="w-full border-b border-slate-700 px-4 py-5 text-left hover:bg-slate-700"><h1 className="text-sm font-bold text-blue-400">Operating System Simulator</h1><p className="mt-1 text-[10px] text-slate-400">Click here anytime to return to Home</p></button><nav className="flex gap-1 overflow-x-auto p-2 md:flex-col">{modules.map(m=><button key={m.id} onClick={()=>select(m)} className={`flex min-w-max items-center gap-2 rounded-lg px-3 py-3 text-left text-xs ${active?.id===m.id?"bg-blue-600 text-white":"text-slate-300 hover:bg-slate-700"}`}><span>{m.icon}</span><span>{m.shortTitle}</span></button>)}</nav></aside>
 <main className="min-w-0 flex-1 px-4 py-7 sm:px-8"><div className="mx-auto max-w-6xl"><header className="mb-7"><p className="text-xs uppercase tracking-widest text-blue-400">Interactive Learning Lab</p><h1 className="mt-2 text-2xl font-bold sm:text-3xl">{sync?sync.title:active?active.title:"Operating System Simulator"}</h1><p className="mt-2 max-w-3xl text-sm text-slate-400">{sync?sync.description:active?active.description:"An interactive visual laboratory for learning operating system concepts. Choose a module to begin."}</p></header>
 {!active&&<><h2 className="mb-3 text-sm font-semibold">Learning Modules</h2><div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{modules.map(m=><button key={m.id} onClick={()=>select(m)} className="group rounded-xl border border-slate-700 bg-slate-800 p-5 text-left hover:-translate-y-0.5 hover:border-blue-500"><span className="text-2xl">{m.icon}</span><h3 className="mt-3 text-sm font-semibold group-hover:text-blue-300">{m.title}</h3><p className="mt-2 text-xs leading-relaxed text-slate-400">{m.description}</p></button>)}</div></>}
 {active&&<div className="mb-5 flex flex-wrap items-center justify-between gap-3"><span className="text-xs text-slate-500">MODULE {String(active.id).padStart(2,"0")}</span><button onClick={()=>sync?setSync(null):home()} className="rounded-lg border border-slate-600 px-3 py-2 text-xs hover:bg-slate-700">← {sync?"Back to problems":"Back to Home"}</button></div>}
 {active?.id===1&&<ProcessSimulator/>}
 {active?.id===2&&<CpuScheduling/>}
 {active?.id===3&&!sync&&<SyncMenu onSelect={setSync}/>}
 {active?.id===3&&sync?.id==="producer"&&<ProducerConsumer/>}
 {active?.id===3&&sync?.id==="readers"&&<ReadersWriters/>}
 {active?.id===3&&sync?.id==="dining"&&<DiningBarber type="dining"/>}
 {active?.id===3&&sync?.id==="barber"&&<DiningBarber type="barber"/>}
 {active?.id===4&&<DeadlockAnalyzer/>}
 {active?.id===5&&<MemoryManagement/>}
 {active?.id===6&&<VirtualMemory/>}
 {active?.id===7&&<MiniFileSystem/>}
 </div></main></div>;
}
