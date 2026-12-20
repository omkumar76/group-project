def simulate(data):
    refs = data.get("pages")
    algorithm = str(data.get("algorithm", "FIFO")).upper()
    frames = data.get("frames", 3)
    if algorithm not in {"FIFO", "LRU", "OPTIMAL"}:
        raise ValueError(
            "Supported algorithms: FIFO, LRU and Optimal. Clock is not included."
        )
    if not isinstance(refs, list) or not refs:
        raise ValueError("pages must be a non-empty array")
    try:
        refs = [int(x) for x in refs]
        frames = int(frames)
    except (TypeError, ValueError):
        raise ValueError("Page references and frame count must be integers")
    if frames < 1 or frames > 50 or any(x < 0 for x in refs):
        raise ValueError("Frames must be 1–50 and page numbers non-negative")
    memory = []
    last_used = {}
    queue = []
    rows = []
    faults = 0
    for i, page in enumerate(refs):
        hit = page in memory
        victim = None
        if not hit:
            faults += 1
            if len(memory) < frames:
                memory.append(page)
                queue.append(page)
            else:
                if algorithm == "FIFO":
                    victim = queue.pop(0)
                    memory.remove(victim)
                    memory.append(page)
                    queue.append(page)
                elif algorithm == "LRU":
                    victim = min(memory, key=lambda x: last_used[x])
                    memory.remove(victim)
                    memory.append(page)
                else:

                    def next_use(x):
                        try:
                            return refs.index(x, i + 1)
                        except ValueError:
                            return float("inf")

                    victim = max(memory, key=next_use)
                    memory.remove(victim)
                    memory.append(page)
        last_used[page] = i
        rows.append(
            {
                "step": i + 1,
                "page": page,
                "frames": list(memory) + [None] * (frames - len(memory)),
                "status": "Hit" if hit else "Fault",
                "victim": victim,
            }
        )
    return {
        "algorithm": algorithm,
        "frame_count": frames,
        "reference_count": len(refs),
        "page_faults": faults,
        "page_hits": len(refs) - faults,
        "fault_rate": round(faults / len(refs) * 100, 2),
        "steps": rows,
    }
