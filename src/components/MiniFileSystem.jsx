import { useEffect, useState } from "react";

const API = "http://127.0.0.1:5000/api/file-system";

async function api(path, options = {}) {
  const response = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "File system request failed");
  return data;
}

function Panel({ title, children }) {
  return <section className="rounded-xl border border-slate-700 bg-slate-800/80 p-5">
    <h3 className="mb-4 text-base font-semibold text-slate-100">{title}</h3>
    {children}
  </section>;
}

function Button({ children, onClick, danger = false, disabled = false }) {
  return <button disabled={disabled} onClick={onClick}
    className={`rounded-lg px-3 py-2 text-xs font-semibold text-white disabled:opacity-40 ${danger ? "bg-red-700 hover:bg-red-600" : "bg-blue-600 hover:bg-blue-500"}`}>
    {children}
  </button>;
}

export default function MiniFileSystem() {
  const [status, setStatus] = useState(null);
  const [tree, setTree] = useState(null);
  const [selected, setSelected] = useState("");
  const [content, setContent] = useState("");
  const [filename, setFilename] = useState("");
  const [foldername, setFoldername] = useState("");
  const [parent, setParent] = useState("root");
  const [command, setCommand] = useState("");
  const [terminal, setTerminal] = useState("Type help to see available commands.");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function refresh() {
    try {
      const [s, t] = await Promise.all([api("/status"), api("/tree")]);
      setStatus(s);
      setTree(t);
      setError("");
    } catch (e) {
      setError("Cannot connect to Flask. Start the backend using: python app.py");
    }
  }

  useEffect(() => { refresh(); }, []);

  async function run(action) {
    try {
      setMessage("");
      setError("");
      await action();
      await refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  async function openFile(path) {
    await run(async () => {
      const data = await api(`/files/${encodeURIComponent(path)}`);
      setSelected(path);
      setContent(data.content ?? "");
      setMessage(`Opened ${path}`);
    });
  }

  async function saveFile() {
    if (!selected) return setError("Select a file first.");
    await run(async () => {
      await api(`/files/${encodeURIComponent(selected)}`, {
        method: "PUT", body: JSON.stringify({ content }),
      });
      setMessage(`Saved ${selected}`);
    });
  }

  async function createFile() {
    if (!filename.trim()) return setError("Enter a file name.");
    await run(async () => {
      await api("/files", {
        method: "POST",
        body: JSON.stringify({ filename: filename.trim(), content: "", parent }),
      });
      setFilename("");
      setMessage("File created successfully.");
    });
  }

  async function createFolder() {
    if (!foldername.trim()) return setError("Enter a folder name.");
    await run(async () => {
      await api("/directories", {
        method: "POST",
        body: JSON.stringify({ name: foldername.trim(), parent }),
      });
      setFoldername("");
      setMessage("Directory created successfully.");
    });
  }

  async function deleteSelected() {
    if (!selected) return setError("Select a file first.");
    const path = selected;
    await run(async () => {
      await api(`/files/${encodeURIComponent(path)}`, { method: "DELETE" });
      setSelected("");
      setContent("");
      setMessage(`Deleted ${path}`);
    });
  }

  async function executeCommand(e) {
    e.preventDefault();
    if (!command.trim()) return;
    const entered = command;
    await run(async () => {
      const result = await api("/command", {
        method: "POST", body: JSON.stringify({ command: entered }),
      });
      setTerminal(old => `${old}\n$ ${entered}\n${typeof result.output === "string" ? result.output : JSON.stringify(result.output, null, 2)}`);
      setCommand("");
    });
  }

  function renderTree(node) {
    if (!node) return null;
    const path = node.path || (node.name === "root" ? "root" : `${parent}/${node.name}`);
    return <div key={path} className="ml-2 border-l border-slate-700 pl-3">
      <div className="py-1 text-sm font-semibold text-amber-300">📁 {node.name}</div>
      {(node.files || []).map(file => {
        const fullPath = path === "root" ? file : `${path}/${file}`;
        return <button key={fullPath} onClick={() => openFile(fullPath)}
          className={`block w-full rounded px-2 py-1 text-left text-xs ${selected === fullPath ? "bg-blue-600 text-white" : "text-slate-300 hover:bg-slate-700"}`}>
          📄 {file}
        </button>;
      })}
      {(node.children || []).map(child => renderTree(child))}
    </div>;
  }

  return <div className="space-y-5">
    <Panel title="Virtual Disk Overview">
      <div className="grid gap-3 sm:grid-cols-4">
        {[
          ["Total blocks", status?.total_blocks ?? "—"],
          ["Used blocks", status?.used_blocks ?? "—"],
          ["Free blocks", status?.free_blocks ?? "—"],
          ["Block size", status?.block_size ? `${status.block_size} bytes` : "—"],
        ].map(([label, value]) => <div key={label} className="rounded-lg bg-slate-900 p-3">
          <p className="text-xs text-slate-400">{label}</p><p className="mt-1 text-xl font-bold text-blue-300">{value}</p>
        </div>)}
      </div>
      <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-700">
        <div className="h-full rounded-full bg-blue-500" style={{ width: `${status ? status.used_blocks / status.total_blocks * 100 : 0}%` }} />
      </div>
      <p className="mt-2 text-xs text-slate-400">Disk utilization · Read operations: {status?.read_operations ?? 0} · Write operations: {status?.write_operations ?? 0} · Delete operations: {status?.delete_operations ?? 0}</p>
    </Panel>

    <div className="grid gap-5 lg:grid-cols-2">
      <Panel title="File Explorer">
        <div className="mb-3 grid gap-2 sm:grid-cols-2">
          <label className="text-xs text-slate-400">Create inside
            <select value={parent} onChange={e => setParent(e.target.value)} className="mt-1 w-full rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white">
              {(status?.directories || ["root"]).map(dir => <option key={dir} value={dir}>{dir}</option>)}
            </select>
          </label>
          <div className="flex items-end gap-2">
            <input value={foldername} onChange={e => setFoldername(e.target.value)} placeholder="New folder name" className="min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white" />
            <Button onClick={createFolder}>+ Folder</Button>
          </div>
          <div className="flex gap-2 sm:col-span-2">
            <input value={filename} onChange={e => setFilename(e.target.value)} placeholder="New file name (e.g. notes.txt)" className="min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white" />
            <Button onClick={createFile}>+ File</Button>
          </div>
        </div>
        <div className="max-h-80 overflow-auto rounded-lg bg-slate-900 p-3">
          {tree ? renderTree(tree) : <p className="text-xs text-slate-500">Loading file tree…</p>}
        </div>
        <div className="mt-3 flex flex-wrap gap-2">
          <Button onClick={refresh}>Refresh</Button>
          <Button onClick={deleteSelected} danger disabled={!selected}>Delete selected file</Button>
        </div>
      </Panel>

      <Panel title={selected ? `Text Editor — ${selected}` : "Text Editor"}>
        <textarea value={content} onChange={e => setContent(e.target.value)} disabled={!selected}
          placeholder="Select a file from the explorer to view or edit its contents…"
          className="min-h-64 w-full resize-y rounded-lg border border-slate-700 bg-slate-950 p-3 font-mono text-xs leading-6 text-slate-200 outline-none focus:border-blue-500 disabled:opacity-50" />
        <div className="mt-3 flex gap-2">
          <Button onClick={saveFile} disabled={!selected}>Save changes</Button>
          <Button onClick={() => selected && openFile(selected)} disabled={!selected}>Reload file</Button>
        </div>
      </Panel>
    </div>

    <Panel title="File System Shell">
      <p className="mb-3 text-xs text-slate-400">Try: help, ls, tree, mkdir docs, touch notes.txt, write notes.txt Hello OS, cat notes.txt, rm notes.txt, df</p>
      <pre className="mb-3 max-h-48 overflow-auto whitespace-pre-wrap rounded-lg bg-black p-3 font-mono text-xs text-green-300">{terminal}</pre>
      <form onSubmit={executeCommand} className="flex gap-2">
        <input value={command} onChange={e => setCommand(e.target.value)} placeholder="Enter a file-system command…" className="min-w-0 flex-1 rounded-lg border border-slate-600 bg-slate-900 px-3 py-2 font-mono text-sm text-white" />
        <Button>Run</Button>
      </form>
    </Panel>

    {message && <p className="rounded-lg border border-green-500/30 bg-green-500/10 p-3 text-sm text-green-300">{message}</p>}
    {error && <p className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-300">{error}</p>}
  </div>;
}
