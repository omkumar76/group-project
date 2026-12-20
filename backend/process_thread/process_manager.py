from process_thread.pcb import PCB
from process_thread.tcb import TCB


class ProcessManager:

    def __init__(self):

        self.processes = {}
        self.threads = {}

        self.pid_counter = 1
        self.tid_counter = 1
        self.current_process = None

    def create_process(self, name, priority=1, memory=0):

        pid = self.pid_counter
        self.pid_counter += 1

        process = PCB(pid, name, priority, memory)

        self.processes[pid] = process

        return process.get_details()

    def create_thread(self, pid, name, burst_time=0):

        if pid not in self.processes:
            return None

        tid = self.tid_counter
        self.tid_counter += 1

        thread = TCB(tid, pid, name, burst_time)

        self.threads[tid] = thread

        self.processes[pid].thread_ids.append(tid)

        return thread.get_details()
    
    def change_process_state(self, pid, new_state):
        if pid not in self.processes:
           return None

        valid_states = [
        "New",
        "Ready",
        "Running",
        "Waiting",
        "Terminated"
        ]
        if new_state not in valid_states:
          return False

        process = self.processes[pid]
        process.state = new_state
        return process.get_details()
    
    def change_thread_state(self, tid, new_state):

        if tid not in self.threads:
          return None

        valid_states = [
        "New",
        "Ready",
        "Running",
        "Waiting",
        "Terminated"
    ]

        if new_state not in valid_states:
             return False
 
        thread = self.threads[tid]
        thread.state = new_state

        return thread.get_details()
    
    def terminate_process(self, pid):
        if pid not in self.processes:
          return None

        process = self.processes[pid]

        process.state = "Terminated"

        for tid in process.thread_ids:
           self.threads[tid].state = "Terminated"
        
        # Clear current process if it is being terminated
        if self.current_process == pid:
          self.current_process = None
  
        return process.get_details()
    
    def terminate_thread(self, tid):

      if tid not in self.threads:
        return None

      thread = self.threads[tid]
      thread.state = "Terminated"

      return thread.get_details()
    
    def get_all_processes(self):

      process_list = []

      for process in self.processes.values():
        process_list.append(process.get_details())

      return process_list
    
    def get_all_threads(self):

       thread_list = []

       for thread in self.threads.values():
        thread_list.append(thread.get_details())

       return thread_list
    
    def get_thread(self, tid):

      if tid not in self.threads:
        return None

      return self.threads[tid].get_details()
    
    #context switching

    def context_switch(self, pid):

      if pid not in self.processes:
        return None

      if self.processes[pid].state == "Terminated":
        return {"error": "Cannot switch to a terminated process"}

      if self.current_process is not None:
        current = self.processes[self.current_process]

        if current.state == "Running":
            current.state = "Ready"

      self.processes[pid].state = "Running"
      self.current_process = pid

      return {
        "message": f"Context switched to Process {pid}",
        "current_process": pid
    }
    def get_current_process(self):

      if self.current_process is None:
        return None

      return self.processes[self.current_process].get_details()