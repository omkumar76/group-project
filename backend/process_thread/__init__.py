def __init__(self):

    self.processes = {}
    self.threads = {}

    self.pid_counter = 1
    self.tid_counter = 1

    self.current_process = None
