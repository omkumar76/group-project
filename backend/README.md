# Operating System Simulator – Backend

This backend is separated by simulator module. It includes the Mini File System (FAT-style virtual disk, directories, file CRUD, block statistics, directory tree and shell commands).

## Run

1. Open a terminal in this `backend` folder.
2. Install dependencies: `python -m pip install -r requirements.txt`
3. Start the server: `python app.py`
4. Server: `http://127.0.0.1:5000`

The virtual disk is in-memory: its contents reset when the Flask server restarts.

## Module folders

- `process_thread/`: PCB, TCB, ProcessManager and process/thread REST API.
- `cpu_scheduling/`: FCFS, non-preemptive SJF, non-preemptive Priority and Round Robin.
- `synchronization/`: Producer–Consumer, Readers–Writers, Dining Philosophers and Sleeping Barber.
- `deadlock/`: Banker's safety algorithm.
- `memory_management/`: First Fit, Best Fit and Worst Fit allocation.
- `virtual_memory/`: FIFO, LRU and Optimal page replacement. Clock is intentionally excluded.
- `file_system/`: FAT-style virtual disk and shell command API.

## API endpoints

### Process & Thread
- `GET /api/processes`, `POST /api/processes`
- `GET /api/threads`, `POST /api/processes/<pid>/threads`
- `GET /api/threads/<tid>`
- `PATCH /api/processes/<pid>/state`, `PATCH /api/threads/<tid>/state`
- `DELETE /api/processes/<pid>`, `DELETE /api/threads/<tid>`
- `POST /api/processes/<pid>/context-switch`, `GET /api/processes/current`

### Synchronization
- `GET /api/producer-consumer/status`, `POST /api/producer-consumer/produce`, `POST /api/producer-consumer/consume`
- `GET /api/readers-writers/status`, `POST /api/readers-writers/reader`, `POST /api/readers-writers/writer`
- `GET /api/dining-philosophers/status`, `POST /api/dining-philosophers/dine`
- `GET /api/sleeping-barber/status`, `POST /api/sleeping-barber/customer`

### CPU Scheduling
`POST /api/cpu-scheduling/run`
```json
{"algorithm":"Round Robin","quantum":2,"processes":[{"id":"P1","arrival":0,"burst":5,"priority":2},{"id":"P2","arrival":1,"burst":3,"priority":1}]}
```

### Deadlock
`POST /api/deadlock/analyze`
```json
{"allocation":[[0,1,0],[2,0,0]],"maximum":[[7,5,3],[3,2,2]],"available":[3,3,2]}
```

### Memory Management
`POST /api/memory-management/allocate`
```json
{"algorithm":"Best Fit","blocks":[100,500,200,300,600],"processes":[212,417,112,426]}
```

### Virtual Memory
`POST /api/virtual-memory/simulate`
```json
{"algorithm":"FIFO","frames":3,"pages":[7,0,1,2,0,3,0,4,2,3,0,3,2]}
```
Supported: FIFO, LRU, Optimal. No Clock replacement.

### Mini File System
- `GET /api/file-system/status`
- `GET /api/file-system/files`, `POST /api/file-system/files`
- `GET /api/file-system/files/<filename>`, `PUT /api/file-system/files/<filename>`, `DELETE /api/file-system/files/<filename>`
- `GET /api/file-system/files/<filename>/info`
- `GET /api/file-system/directories`, `POST /api/file-system/directories`, `DELETE /api/file-system/directories/<path>`
- `GET /api/file-system/tree?path=root`
- `POST /api/file-system/command` with `{"command":"..."}`

Shell commands: `help`, `ls`, `df`, `mkdir <name> [parent]`, `touch <name> [parent]`, `cat <name>`, `write <name> <content>`, `rm <name>`, `rmdir <path>`, `tree [path]`.

File API example:
```json
{"filename":"notes.txt","content":"Operating Systems","parent":"root"}
```
Nested directory example: create directory `docs` with parent `root`, then create a file with parent `root/docs`.
