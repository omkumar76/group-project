from process_thread.pcb import PCB
from process_thread.tcb import TCB

class ProcessManager:
    VALID_STATES = {'New', 'Ready', 'Running', 'Waiting', 'Terminated'}

    def __init__(self):
        self.processes, self.threads = {}, {}
        self.pid_counter = self.tid_counter = 1
        self.current_process = None

    def create_process(self, name, priority=1, memory=0):
        if not isinstance(priority, int) or priority < 1: raise ValueError('Priority must be a positive integer')
        if not isinstance(memory, int) or memory < 0: raise ValueError('Memory must be a non-negative integer')
        pid = self.pid_counter; self.pid_counter += 1
        p = PCB(pid, name, priority, memory); self.processes[pid] = p
        return p.get_details()

    def create_thread(self, pid, name, burst_time=0):
        if pid not in self.processes or self.processes[pid].state == 'Terminated': return None
        if not isinstance(burst_time, (int, float)) or burst_time < 0: raise ValueError('Burst time must be non-negative')
        tid = self.tid_counter; self.tid_counter += 1
        t = TCB(tid, pid, name, burst_time); self.threads[tid] = t
        self.processes[pid].thread_ids.append(tid)
        return t.get_details()

    def change_process_state(self, pid, state):
        if pid not in self.processes: return None
        if state not in self.VALID_STATES: return False
        self.processes[pid].state = state
        if state == 'Terminated':
            for tid in self.processes[pid].thread_ids: self.threads[tid].state = 'Terminated'
            if self.current_process == pid: self.current_process = None
        elif state == 'Running': self.current_process = pid
        elif self.current_process == pid: self.current_process = None
        return self.processes[pid].get_details()

    def change_thread_state(self, tid, state):
        if tid not in self.threads: return None
        if state not in self.VALID_STATES: return False
        self.threads[tid].state = state
        return self.threads[tid].get_details()

    def terminate_process(self, pid): return self.change_process_state(pid, 'Terminated')
    def terminate_thread(self, tid): return self.change_thread_state(tid, 'Terminated')
    def get_all_processes(self): return [p.get_details() for p in self.processes.values()]
    def get_all_threads(self): return [t.get_details() for t in self.threads.values()]
    def get_thread(self, tid): return self.threads[tid].get_details() if tid in self.threads else None

    def context_switch(self, pid):
        if pid not in self.processes: return None
        if self.processes[pid].state == 'Terminated': return {'error': 'Cannot switch to a terminated process'}
        if self.current_process in self.processes and self.processes[self.current_process].state == 'Running':
            self.processes[self.current_process].state = 'Ready'
        self.processes[pid].state = 'Running'; self.current_process = pid
        return {'message': f'Context switched to Process {pid}', 'current_process': pid}

    def get_current_process(self):
        return self.processes[self.current_process].get_details() if self.current_process in self.processes else None
