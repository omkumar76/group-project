import time
from process_thread.states import TRANSITIONS, reason_for


class PCB:
    """Process Control Block: everything the OS remembers about one process."""

    def __init__(self, pid, name, priority=1, memory=0):

        self.pid = pid
        self.name = name
        self.state = "New"
        self.priority = priority
        self.memory = memory
        self.creation_time = time.time()
        self.thread_ids = []
        self.history = [{"time": self.creation_time, "from": None, "to": "New",
                         "reason": "created: PCB allocated"}]

    def set_state(self, new_state, reason=None):
        old = self.state
        self.state = new_state
        self.history.append({"time": time.time(), "from": old, "to": new_state,
                             "reason": reason or reason_for(old, new_state)})

    def get_details(self):

        return {
            "pid": self.pid,
            "name": self.name,
            "state": self.state,
            "priority": self.priority,
            "memory": self.memory,
            "creation_time": self.creation_time,
            "thread_ids": self.thread_ids,
            "history": list(self.history),
            "allowed_next": list(TRANSITIONS[self.state])
        }
