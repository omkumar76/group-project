import time
from process_thread.states import TRANSITIONS, reason_for


class TCB:
    """Thread Control Block: the per-thread record. Memory belongs to the parent process."""

    def __init__(self, tid, pid, name, burst_time=0):

        self.tid = tid
        self.pid = pid
        self.name = name
        self.state = "New"
        self.burst_time = burst_time
        self.creation_time = time.time()
        self.history = [{"time": self.creation_time, "from": None, "to": "New",
                         "reason": "created: TCB allocated inside the parent process"}]

    def set_state(self, new_state, reason=None):
        old = self.state
        self.state = new_state
        self.history.append({"time": time.time(), "from": old, "to": new_state,
                             "reason": reason or reason_for(old, new_state)})

    def get_details(self):

        return {
            "tid": self.tid,
            "pid": self.pid,
            "name": self.name,
            "state": self.state,
            "burst_time": self.burst_time,
            "creation_time": self.creation_time,
            "history": list(self.history),
            "allowed_next": list(TRANSITIONS[self.state])
        }
