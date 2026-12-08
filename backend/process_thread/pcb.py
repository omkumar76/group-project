import time

class PCB:

    def __init__(self, pid, name, priority=1, memory=0):

        self.pid = pid
        self.name = name
        self.state = "New"
        self.priority = priority
        self.memory = memory
        self.creation_time = time.time()
        self.thread_ids = []

    def get_details(self):

        return {
            "pid": self.pid,
            "name": self.name,
            "state": self.state,
            "priority": self.priority,
            "memory": self.memory,
            "creation_time": self.creation_time,
            "thread_ids": self.thread_ids
        }