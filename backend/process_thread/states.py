"""Process / thread life cycle rules (the state diagram from the slides)."""

STATES = ["New", "Ready", "Running", "Waiting", "Terminated"]

# Which state can follow which. Anything not listed here is not allowed.
TRANSITIONS = {
    "New": ["Ready", "Terminated"],
    "Ready": ["Running", "Terminated"],
    "Running": ["Ready", "Waiting", "Terminated"],
    "Waiting": ["Ready", "Terminated"],
    "Terminated": [],
}

_REASONS = {
    ("New", "Ready"): "admitted: the OS put it in the ready queue",
    ("Ready", "Running"): "dispatched: the scheduler gave it the CPU",
    ("Running", "Ready"): "preempted: it lost the CPU but can still run",
    ("Running", "Waiting"): "blocked: waiting for I/O or an event",
    ("Waiting", "Ready"): "I/O or event finished: back in the ready queue",
}


def reason_for(old, new):
    if new == "Terminated":
        return "terminated: finished or killed"
    return _REASONS.get((old, new), f"{old} to {new}")


def invalid_transition_message(kind, label, old, new):
    allowed = TRANSITIONS.get(old, [])
    if allowed:
        allowed_text = ", ".join(allowed)
    else:
        allowed_text = "nothing (a terminated one is gone for good)"
    return (f"Invalid transition for {kind} {label}: {old} \u2192 {new}. "
            f"From {old} it can only go to: {allowed_text}.")
