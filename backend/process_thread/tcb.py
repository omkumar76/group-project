import time

class TCB:
    def __init__(self, tid, pid, name, burst_time=0):
        self.tid, self.pid, self.name = tid, pid, name
        self.state, self.burst_time = 'New', burst_time
        self.creation_time = time.time()

    def get_details(self):
        return {'tid': self.tid, 'pid': self.pid, 'name': self.name,
                'state': self.state, 'burst_time': self.burst_time,
                'creation_time': self.creation_time}
