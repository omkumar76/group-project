def schedule(payload):
    algorithm = str(payload.get("algorithm", "FCFS")).upper().replace(" ", "_")
    if algorithm not in {"FCFS", "SJF", "PRIORITY", "ROUND_ROBIN", "RR"}:
        raise ValueError("Supported algorithms: FCFS, SJF, Priority, Round Robin")
    raw = payload.get("processes")
    if not isinstance(raw, list) or not raw:
        raise ValueError("processes must be a non-empty array")
    jobs = []
    for i, p in enumerate(raw):
        try:
            arrival = int(p.get("arrival", 0))
            burst = int(p.get("burst", 0))
            priority = int(p.get("priority", 1))
        except (TypeError, ValueError):
            raise ValueError("Arrival, burst and priority must be integers")
        if arrival < 0 or burst <= 0 or priority < 1:
            raise ValueError("Arrival must be >= 0, burst > 0 and priority >= 1")
        jobs.append(
            {
                "id": p.get("id", i + 1),
                "arrival": arrival,
                "burst": burst,
                "remaining": burst,
                "priority": priority,
                "order": i,
            }
        )
    time = 0
    completed = []
    gantt = []
    trace = (
        []
    )  # step-by-step log of every scheduler decision (shows how the OS decides)

    def append(p, start, end):
        if gantt and gantt[-1]["process_id"] == p["id"] and gantt[-1]["end"] == start:
            gantt[-1]["end"] = end
        else:
            gantt.append({"process_id": p["id"], "start": start, "end": end})

    if algorithm in {"FCFS", "SJF", "PRIORITY"}:
        pending = jobs[:]
        while pending:
            ready = [p for p in pending if p["arrival"] <= time]
            if not ready:
                idle_from = time
                time = min(p["arrival"] for p in pending)
                trace.append(
                    {
                        "time": idle_from,
                        "event": "idle",
                        "ready_queue": [],
                        "chosen": None,
                        "reason": f"CPU idle until t={time} (no process has arrived)",
                    }
                )
                ready = [p for p in pending if p["arrival"] <= time]
            if algorithm == "FCFS":
                ready.sort(key=lambda p: (p["arrival"], p["order"]))
            elif algorithm == "SJF":
                ready.sort(key=lambda p: (p["burst"], p["arrival"], p["order"]))
            else:
                ready.sort(key=lambda p: (p["priority"], p["arrival"], p["order"]))
            p = ready[0]
            if algorithm == "FCFS":
                why = f"earliest arrival (t={p['arrival']})"
            elif algorithm == "SJF":
                why = f"shortest burst ({p['burst']})"
            else:
                why = f"highest priority (number {p['priority']}, lower runs first)"
            trace.append(
                {
                    "time": time,
                    "event": "dispatch",
                    "ready_queue": [r["id"] for r in ready],
                    "chosen": p["id"],
                    "reason": why
                    + f"; runs {p['burst']} unit(s) to completion (non-preemptive)",
                }
            )
            start = time
            time += p["burst"]
            p["completion"] = time
            p["turnaround"] = time - p["arrival"]
            p["waiting"] = p["turnaround"] - p["burst"]
            append(p, start, time)
            completed.append(p)
            pending.remove(p)
    else:
        try:
            q = int(payload.get("quantum", 1))
        except (TypeError, ValueError):
            raise ValueError("quantum must be a positive integer")
        if q <= 0:
            raise ValueError("quantum must be a positive integer")
        pending = sorted(jobs, key=lambda p: (p["arrival"], p["order"]))
        queue = []
        while pending or queue:
            if not queue and pending and time < pending[0]["arrival"]:
                trace.append(
                    {
                        "time": time,
                        "event": "idle",
                        "ready_queue": [],
                        "chosen": None,
                        "reason": f"CPU idle until t={pending[0]['arrival']} (no process has arrived)",
                    }
                )
                time = pending[0]["arrival"]
            while pending and pending[0]["arrival"] <= time:
                queue.append(pending.pop(0))
            snapshot = [r["id"] for r in queue]
            p = queue.pop(0)
            start = time
            run = min(q, p["remaining"])
            trace.append(
                {
                    "time": time,
                    "event": "dispatch",
                    "ready_queue": snapshot,
                    "chosen": p["id"],
                    "reason": f"front of queue; gets min(quantum={q}, remaining={p['remaining']}) = {run} unit(s)",
                }
            )
            time += run
            p["remaining"] -= run
            append(p, start, time)
            while pending and pending[0]["arrival"] <= time:
                queue.append(pending.pop(0))
            if p["remaining"]:
                queue.append(p)
                trace.append(
                    {
                        "time": time,
                        "event": "preempt",
                        "ready_queue": [r["id"] for r in queue],
                        "chosen": p["id"],
                        "reason": f"quantum expired; {p['remaining']} unit(s) left, moved to back of queue",
                    }
                )
            else:
                trace.append(
                    {
                        "time": time,
                        "event": "finish",
                        "ready_queue": [r["id"] for r in queue],
                        "chosen": p["id"],
                        "reason": "burst complete; process terminated",
                    }
                )
                p["completion"] = time
                p["turnaround"] = time - p["arrival"]
                p["waiting"] = p["turnaround"] - p["burst"]
                completed.append(p)
    completed.sort(key=lambda p: p["order"])
    n = len(completed)
    return {
        "algorithm": algorithm,
        "gantt": gantt,
        "trace": trace,
        "results": [
            {
                "id": p["id"],
                "arrival": p["arrival"],
                "burst": p["burst"],
                "priority": p["priority"],
                "completion": p["completion"],
                "turnaround": p["turnaround"],
                "waiting": p["waiting"],
            }
            for p in completed
        ],
        "average_waiting_time": sum(p["waiting"] for p in completed) / n,
        "average_turnaround_time": sum(p["turnaround"] for p in completed) / n,
    }
