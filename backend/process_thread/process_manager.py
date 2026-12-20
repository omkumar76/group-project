import time

from process_thread.pcb import PCB
from process_thread.tcb import TCB
from process_thread.states import STATES, TRANSITIONS, invalid_transition_message


class ProcessManager:

    def __init__(self):

        self.processes = {}
        self.threads = {}

        self.pid_counter = 1
        self.tid_counter = 1
        self.current_process = None

        # What the OS did, newest last (shown in the UI as an event log)
        self.events = []
        self.event_counter = 0
        self.context_switch_count = 0

    # ---------- helpers ----------

    def _log(self, text, detail=None):
        self.event_counter += 1
        self.events.append({"seq": self.event_counter, "time": time.time(),
                            "text": text, "detail": detail or []})
        del self.events[:-100]

    def _threads_of(self, pid):
        return [self.threads[t] for t in self.processes[pid].thread_ids]

    def _stop_running_threads(self, pid):
        """When a process loses the CPU, the threads running inside it stop too."""
        for t in self._threads_of(pid):
            if t.state == "Running":
                t.set_state("Ready", "its process lost the CPU")
                self._log(f"T{t.tid} stopped running because P{pid} lost the CPU (Running \u2192 Ready).")

    def get_events(self):
        return {"events": list(reversed(self.events[-50:])),
                "context_switches": self.context_switch_count}

    # ---------- creation ----------

    def create_process(self, name, priority=1, memory=0):

        pid = self.pid_counter
        self.pid_counter += 1

        process = PCB(pid, name, priority, memory)

        self.processes[pid] = process
        self._log(f"Created P{pid} '{name}' ({memory} KB): the OS allocated a PCB. State: New.")

        return process.get_details()

    def create_thread(self, pid, name, burst_time=0):

        if pid not in self.processes:
            return None

        if self.processes[pid].state == "Terminated":
            return {"error": f"P{pid} is terminated, so it cannot get new threads."}

        tid = self.tid_counter
        self.tid_counter += 1

        thread = TCB(tid, pid, name, burst_time)

        self.threads[tid] = thread

        self.processes[pid].thread_ids.append(tid)
        self._log(f"Created T{tid} '{name}' inside P{pid}: a TCB was allocated. "
                  f"It shares P{pid}'s memory ({self.processes[pid].memory} KB), so no new address space is needed.")

        return thread.get_details()

    # ---------- state changes ----------

    def change_process_state(self, pid, new_state):
        if pid not in self.processes:
            return None

        if new_state not in STATES:
            return False

        process = self.processes[pid]

        if new_state == process.state:
            return {"error": f"P{pid} is already {new_state}."}

        if new_state not in TRANSITIONS[process.state]:
            return {"error": invalid_transition_message("process", f"P{pid}", process.state, new_state)}

        if new_state == "Running":
            result = self.context_switch(pid)
            return result if "error" in result else process.get_details()

        if new_state == "Terminated":
            return self.terminate_process(pid)

        old = process.state
        was_running = old == "Running"
        process.set_state(new_state)
        if was_running:
            if self.current_process == pid:
                self.current_process = None
            self._stop_running_threads(pid)
        self._log(f"P{pid} '{process.name}': {old} \u2192 {new_state} ({process.history[-1]['reason']}).")
        return process.get_details()

    def change_thread_state(self, tid, new_state):

        if tid not in self.threads:
            return None

        if new_state not in STATES:
            return False

        thread = self.threads[tid]
        parent = self.processes[thread.pid]

        if new_state == thread.state:
            return {"error": f"T{tid} is already {new_state}."}

        if new_state not in TRANSITIONS[thread.state]:
            return {"error": invalid_transition_message("thread", f"T{tid}", thread.state, new_state)}

        if new_state == "Running":
            if parent.state != "Running":
                return {"error": (f"T{tid} cannot run: its process P{parent.pid} is {parent.state}, not Running. "
                                  f"Threads only get the CPU through their process, so dispatch P{parent.pid} first.")}
            for other in self._threads_of(parent.pid):
                if other.state == "Running":
                    other.set_state("Ready", f"thread switch: T{tid} was chosen instead")
                    self._log(f"Thread switch inside P{parent.pid}: T{other.tid} \u2192 T{tid}. "
                              "The address space stays loaded, so this is cheaper than a process context switch.")

        old = thread.state
        thread.set_state(new_state)
        self._log(f"T{tid} '{thread.name}' (in P{parent.pid}): {old} \u2192 {new_state} ({thread.history[-1]['reason']}).")
        return thread.get_details()

    def terminate_process(self, pid):
        if pid not in self.processes:
            return None

        process = self.processes[pid]

        if process.state == "Terminated":
            return process.get_details()

        old = process.state
        process.set_state("Terminated")

        killed = []
        for tid in process.thread_ids:
            if self.threads[tid].state != "Terminated":
                self.threads[tid].set_state("Terminated", "its process was terminated")
                killed.append(f"T{tid}")

        # Clear current process if it is being terminated
        if self.current_process == pid:
            self.current_process = None

        extra = f" Its threads ({', '.join(killed)}) were terminated with it." if killed else ""
        self._log(f"P{pid} '{process.name}': {old} \u2192 Terminated. The OS frees its memory and PCB.{extra}")

        return process.get_details()

    def terminate_thread(self, tid):

        if tid not in self.threads:
            return None

        thread = self.threads[tid]

        if thread.state != "Terminated":
            old = thread.state
            thread.set_state("Terminated")
            self._log(f"T{tid} '{thread.name}' (in P{thread.pid}): {old} \u2192 Terminated. Its parent process keeps running.")

        return thread.get_details()

    # ---------- queries ----------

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

    # ---------- context switching ----------

    def context_switch(self, pid):
        """Dispatch process `pid` onto the CPU (only a Ready process can be dispatched)."""

        if pid not in self.processes:
            return None

        target = self.processes[pid]

        if target.state == "Terminated":
            return {"error": "Cannot switch to a terminated process"}

        if target.state == "Running":
            return {"error": f"P{pid} is already running on the CPU."}

        if target.state == "New":
            return {"error": f"P{pid} is still New. Admit it first (New \u2192 Ready) so it joins the ready queue."}

        if target.state == "Waiting":
            return {"error": f"P{pid} is Waiting for I/O. It must become Ready (I/O complete) before it can be dispatched."}

        previous = None
        if self.current_process is not None and self.processes[self.current_process].state == "Running":
            previous = self.processes[self.current_process]

        steps = []
        if previous is not None:
            previous.set_state("Ready", f"preempted: CPU given to P{pid}")
            self._stop_running_threads(previous.pid)
            self.context_switch_count += 1
            steps.append(f"Save P{previous.pid}'s registers and program counter into its PCB")
            steps.append(f"P{previous.pid}: Running \u2192 Ready (back to the ready queue)")
            steps.append(f"Load P{pid}'s saved registers and program counter from its PCB")
        else:
            steps.append("The CPU was idle, so there is no old context to save")
            steps.append(f"Load P{pid}'s registers and program counter from its PCB")

        target.set_state("Running", "dispatched: the scheduler gave it the CPU")
        steps.append(f"P{pid}: Ready \u2192 Running")
        self.current_process = pid

        if previous is not None:
            message = f"Context switch: P{previous.pid} \u2192 P{pid}"
        else:
            message = f"Dispatch: P{pid} got the idle CPU"

        self._log(f"{message}. Total context switches so far: {self.context_switch_count}.", steps)

        return {
            "message": message,
            "current_process": pid,
            "previous_process": previous.pid if previous else None,
            "context_switches": self.context_switch_count,
            "steps": steps
        }

    def get_current_process(self):

        if self.current_process is None:
            return None

        return self.processes[self.current_process].get_details()
