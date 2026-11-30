
import { useEffect, useState } from "react";

const API = "http://127.0.0.1:5000/api/readers-writers";

export default function ReadersWriters() {
    const [sharedData, setSharedData] = useState("Initial Data");
    const [activeReaders, setActiveReaders] = useState(0);
    const [waitingReaders, setWaitingReaders] = useState(0);
    const [waitingWriters, setWaitingWriters] = useState(0);
    const [writerActive, setWriterActive] = useState(false);
    const [logs, setLogs] = useState([]);
    const [newData, setNewData] = useState("");
    const [error, setError] = useState("");

    async function fetchStatus() {
        try {
            const response = await fetch(`${API}/status`);
            if (!response.ok) throw new Error("Could not fetch status");

            const data = await response.json();

            setSharedData(data.shared_data);
            setActiveReaders(data.active_readers);
            setWriterActive(data.writer_active);
            setWaitingReaders(data.waiting_readers);
            setWaitingWriters(data.waiting_writers);
            setLogs(data.log);
            setError("");
        } catch (err) {
            setError("Cannot connect to Flask backend. Make sure Flask is running.");
        }
    }

    useEffect(() => {
        fetchStatus();

        const interval = setInterval(fetchStatus, 300);

        return () => clearInterval(interval);
    }, []);

    async function startReader() {
        setError("");

        try {
            const response = await fetch(`${API}/reader`, {
                method: "POST"
            });

            if (!response.ok) throw new Error("Could not start reader");

            await fetchStatus();
        } catch (err) {
            setError(err.message);
        }
    }

    async function startWriter() {
        if (!newData.trim()) {
            setError("Please enter data to write.");
            return;
        }

        setError("");

        try {
            const response = await fetch(`${API}/writer`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ data: newData.trim() })
            });

            const data = await response.json();

            if (!response.ok) throw new Error(data.error);

            setNewData("");
            await fetchStatus();
        } catch (err) {
            setError(err.message);
        }
    }

    return (
        <section className="mt-6 space-y-5">

            {/* Shared Resource */}
            <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
                <h3 className="text-lg font-semibold">Shared Resource</h3>

                <div className="mt-4 rounded-lg bg-slate-900 p-5">
                    <p className="text-xs text-slate-400">Current Shared Data</p>
                    <p className="mt-2 text-xl font-bold text-blue-400">
                        {sharedData}
                    </p>
                </div>
            </div>

            {/* Reader and Writer Controls */}
            <div className="grid gap-4 sm:grid-cols-2">

                <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
                    <h3 className="text-base font-semibold text-green-400">Reader</h3>

                    <p className="mt-2 text-xs text-slate-400">
                        Read the shared resource. Multiple readers can read simultaneously.
                    </p>

                    <button
                        onClick={startReader}
                        className="mt-4 w-full rounded-md bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-500"
                    >
                        Start Reader
                    </button>
                </div>

                <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
                    <h3 className="text-base font-semibold text-blue-400">Writer</h3>

                    <p className="mt-2 text-xs text-slate-400">
                        Update shared data. Only one writer can access it at a time.
                    </p>

                    <input
                        type="text"
                        value={newData}
                        onChange={(e) => setNewData(e.target.value)}
                        placeholder="Enter new data"
                        className="mt-4 w-full rounded-md border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white outline-none focus:border-blue-500"
                    />

                    <button
                        onClick={startWriter}
                        className="mt-3 w-full rounded-md bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500"
                    >
                        Start Writer
                    </button>
                </div>

            </div>

            {/* Synchronization Status */}
            <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
                <h3 className="text-lg font-semibold">Synchronization Status</h3>

                <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">

                    <div className="rounded-lg bg-slate-900 p-4">
                        <p className="text-xs text-slate-400">Active Readers</p>
                        <p className="mt-2 text-2xl font-bold text-green-400">
                            {activeReaders}
                        </p>
                        <p className="text-xs text-slate-500">Currently reading</p>
                    </div>

                    <div className="rounded-lg bg-slate-900 p-4">
                        <p className="text-xs text-slate-400">Writer Status</p>
                        <p className={`mt-2 text-2xl font-bold ${writerActive ? "text-red-400" : "text-green-400"
                            }`}>
                            {writerActive ? "Writing" : "Idle"}
                        </p>
                        <p className="text-xs text-slate-500">Exclusive access</p>
                    </div>

                    <div className="rounded-lg bg-slate-900 p-4">
                        <p className="text-xs text-slate-400">Shared Resource</p>
                        <p className="mt-2 text-2xl font-bold text-blue-400">
                            {writerActive ? "Locked" : "Available"}
                        </p>
                        <p className="text-xs text-slate-500">Resource access</p>
                    </div>
                    <div className="rounded-lg bg-slate-900 p-4">
                        <p className="text-xs text-slate-400">Waiting Readers</p>
                        <p className="mt-2 text-2xl font-bold text-yellow-400">
                            {waitingReaders}
                        </p>
                        <p className="text-xs text-slate-500">Waiting for access</p>
                    </div>

                    <div className="rounded-lg bg-slate-900 p-4">
                        <p className="text-xs text-slate-400">Waiting Writers</p>
                        <p className="mt-2 text-2xl font-bold text-orange-400">
                            {waitingWriters}
                        </p>
                        <p className="text-xs text-slate-500">Waiting for exclusive access</p>
                    </div>

                </div>

                <p className="mt-4 text-xs leading-5 text-slate-400">
                    Multiple readers can access the shared resource simultaneously.
                    Writers require exclusive access. Readers cannot access the resource
                    while a writer is writing.
                </p>
            </div>

            {/* Error */}
            {error && (
                <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-400">
                    {error}
                </div>
            )}

            {/* Activity Logs */}
            <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
                <h3 className="text-base font-semibold">Synchronization Logs</h3>

                <div className="mt-4 max-h-56 space-y-2 overflow-y-auto">
                    {logs.length === 0 ? (
                        <p className="text-sm text-slate-500">No activities yet.</p>
                    ) : (
                        [...logs].reverse().map((log, index) => (
                            <div
                                key={index}
                                className="rounded-md bg-slate-900 p-3 text-xs text-slate-300"
                            >
                                <span className={
                                    log.action === "read_start" || log.action === "read_end"
                                        ? "text-green-400"
                                        : "text-blue-400"
                                }>
                                    {log.action.replace("_", " ").toUpperCase()}
                                </span>
                                {" — "}
                                {log.message}
                            </div>
                        ))
                    )}
                </div>
            </div>

        </section>
    );
}
