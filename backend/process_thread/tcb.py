import time

class TCB:

    def __init__(self, tid, pid, name, burst_time=0):

        self.tid = tid
        self.pid = pid
        self.name = name
        self.state = "New"
        self.burst_time = burst_time
        self.creation_time = time.time()

    def get_details(self):

        return {
            "tid": self.tid,
            "pid": self.pid,
            "name": self.name,
            "state": self.state,
            "burst_time": self.burst_time,
            "creation_time": self.creation_time
        }