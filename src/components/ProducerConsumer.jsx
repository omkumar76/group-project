
import { useEffect, useState } from "react";

const API = "http://127.0.0.1:5000/api/producer-consumer";

export default function ProducerConsumer() {
  const [buffer, setBuffer] = useState([]);
  const [capacity, setCapacity] = useState(5);
  const [item, setItem] = useState("");
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [mutexLocked, setMutexLocked] = useState(false);

  async function fetchStatus() {
    try {
      const response = await fetch(`${API}/status`);
      if (!response.ok) throw new Error("Could not fetch buffer status");

      const data = await response.json();
      setBuffer(data.buffer);
      setCapacity(data.capacity);
      setLogs(data.log);
      setMutexLocked(data.mutex_locked);
    } catch (err) {
      setError("Cannot connect to Flask backend. Make sure Flask is running.");
    }
  }

  useEffect(() => {
  fetchStatus();

  const interval = setInterval(() => {
    fetchStatus();
  }, 100);

  return () => clearInterval(interval);
}, []);

  async function produceItem() {
    if (!item.trim()) {
      setError("Please enter an item to produce.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/produce`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item: item.trim() })
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.error);

      setItem("");
      await fetchStatus();
    } catch (err) {
      setError(err.message);
      await fetchStatus();
    } finally {
      setLoading(false);
    }
  }

  async function consumeItem() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API}/consume`, {
        method: "POST"
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.error);

      await fetchStatus();
    } catch (err) {
      setError(err.message);
      await fetchStatus();
    } finally {
      setLoading(false);
    }
  }

  const emptySlots = capacity - buffer.length;
  const isFull = buffer.length === capacity;
  const isEmpty = buffer.length === 0;

  const bufferStatus = isFull
    ? "Buffer Full"
    : isEmpty
      ? "Buffer Empty"
      : "Buffer Partially Full";

  const statusColor = isFull
    ? "text-red-400"
    : isEmpty
      ? "text-yellow-400"
      : "text-green-400";

  return (
    <section className="mt-6 space-y-5">

      {/* Shared Buffer */}
      <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
        <div className="flex justify-between items-center">
          <h2 className="text-lg font-semibold">Shared Buffer</h2>
          <span className="text-sm text-blue-400">
            {buffer.length} / {capacity} slots occupied
          </span>
        </div>

        <div className="mt-5 grid grid-cols-5 gap-2">
          {Array.from({ length: capacity }, (_, index) => (
            <div
              key={index}
              className={`min-h-16 flex items-center justify-center rounded-lg border ${buffer[index] !== undefined
                  ? "border-blue-500 bg-blue-500/20 text-blue-300"
                  : "border-slate-600 bg-slate-900 text-slate-500"
                }`}
            >
              {buffer[index] !== undefined ? buffer[index] : "Empty"}
            </div>
          ))}
        </div>

        <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-700">
          <div
            className="h-full rounded-full bg-blue-500 transition-all"
            style={{ width: `${(buffer.length / capacity) * 100}%` }}
          />
        </div>
      </div>

      {/* Producer and Consumer */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
          <h3 className="text-base font-semibold text-green-400">Producer</h3>
          <p className="mt-2 text-xs text-slate-400">
            Generate an item and add it to the buffer.
          </p>

          <input
            type="text"
            value={item}
            onChange={(e) => setItem(e.target.value)}
            placeholder="Enter item"
            className="mt-4 w-full rounded-md border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-white outline-none focus:border-green-500"
          />

          <button
            onClick={produceItem}
            disabled={loading}
            className="mt-3 w-full rounded-md bg-green-600 px-4 py-2 text-sm font-semibold text-white hover:bg-green-500 disabled:opacity-50"
          >
            Produce Item
          </button>
        </div>

        <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
          <h3 className="text-base font-semibold text-blue-400">Consumer</h3>
          <p className="mt-2 text-xs text-slate-400">
            Remove an item from the buffer.
          </p>

          <div className="mt-4 rounded-md border border-slate-600 bg-slate-900 px-3 py-2 text-sm text-slate-400">
            {isEmpty ? "No items available" : "Items available to consume"}
          </div>

          <button
            onClick={consumeItem}
            disabled={loading}
            className="mt-3 w-full rounded-md bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
          >
            Consume Item
          </button>
        </div>
      </div>

      {/* Synchronization Status */}
      <div className="rounded-xl border border-slate-700 bg-slate-800 p-5">
        <h3 className="text-lg font-semibold">Synchronization Status</h3>

        <p className={`mt-3 font-semibold ${statusColor}`}>
          ● {bufferStatus}
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <div className="rounded-lg bg-slate-900 p-4">
            <p className="text-xs text-slate-400">Empty Semaphore</p>
            <p className="mt-2 text-2xl font-bold text-green-400">
              {emptySlots}
            </p>
            <p className="text-xs text-slate-500">Available slots</p>
          </div>

          <div className="rounded-lg bg-slate-900 p-4">
            <p className="text-xs text-slate-400">Full Semaphore</p>
            <p className="mt-2 text-2xl font-bold text-blue-400">
              {buffer.length}
            </p>
            <p className="text-xs text-slate-500">Occupied slots</p>
          </div>

          <div className="rounded-lg bg-slate-900 p-4">
            <p className="text-xs text-slate-400">Mutex</p>
            <p className={`mt-2 text-2xl font-bold ${mutexLocked ? "text-red-400" : "text-green-400"
              }`}>
              {mutexLocked ? "Locked" : "Unlocked"}
            </p>
            <p className="text-xs text-slate-500">
              No API operation in progress
            </p>
          </div>
        </div>

        <p className="mt-4 text-xs leading-5 text-slate-400">
          Mutex provides mutual exclusion while accessing the shared buffer.
          Empty semaphore counts available slots, while Full semaphore counts
          occupied slots. The displayed semaphore values represent the
          current buffer counts.
        </p>
      </div>

      {/* Error */}
      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-400">
          {error}
        </div>
      )}

      {/* Logs */}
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
                  log.action === "produce"
                    ? "text-green-400"
                    : "text-blue-400"
                }>
                  {log.action.toUpperCase()}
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
