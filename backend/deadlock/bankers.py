def analyze(data):
    allocation = data.get("allocation")
    maximum = data.get("maximum")
    available = data.get("available")
    if (
        not isinstance(allocation, list)
        or not allocation
        or not isinstance(maximum, list)
        or len(maximum) != len(allocation)
    ):
        raise ValueError(
            "Allocation and maximum must be equally sized non-empty matrices"
        )
    if not isinstance(available, list) or not available:
        raise ValueError("available must be a non-empty list")
    width = len(available)

    def matrix(m, label):
        if any(not isinstance(r, list) or len(r) != width for r in m):
            raise ValueError(f"{label} rows must have {width} resource values")
        try:
            vals = [[int(x) for x in r] for r in m]
        except (TypeError, ValueError):
            raise ValueError(f"{label} values must be integers")
        if any(x < 0 for r in vals for x in r):
            raise ValueError(f"{label} values cannot be negative")
        return vals

    alloc = matrix(allocation, "allocation")
    maximum = matrix(maximum, "maximum")
    try:
        work = [int(x) for x in available]
    except (TypeError, ValueError):
        raise ValueError("available values must be integers")
    if any(x < 0 for x in work):
        raise ValueError("available values cannot be negative")
    if any(
        alloc[i][j] > maximum[i][j] for i in range(len(alloc)) for j in range(width)
    ):
        raise ValueError("Allocation cannot exceed maximum")
    need = [
        [maximum[i][j] - alloc[i][j] for j in range(width)] for i in range(len(alloc))
    ]
    finish = [False] * len(alloc)
    sequence = []
    steps = []
    changed = True
    while changed:
        changed = False
        for i in range(len(alloc)):
            if not finish[i] and all(need[i][j] <= work[j] for j in range(width)):
                before = work[:]
                work = [work[j] + alloc[i][j] for j in range(width)]
                finish[i] = True
                sequence.append(i)
                changed = True
                steps.append(
                    {
                        "process": f"P{i}",
                        "need": need[i],
                        "available_before": before,
                        "available_after": work[:],
                    }
                )
    return {
        "safe": all(finish),
        "safe_sequence": [f"P{i}" for i in sequence] if all(finish) else [],
        "need": need,
        "finished": finish,
        "remaining_work": work,
        "steps": steps,
    }
