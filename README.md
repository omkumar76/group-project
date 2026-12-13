# Operating System Simulator

## Run the project

### 1. Backend (Flask)
Open a terminal in the `backend` folder:

```bash
python -m pip install -r requirements.txt
python app.py
```

The API runs at `http://127.0.0.1:5000`.

### 2. Frontend (React + Vite)
Open a second terminal in the project root:

```bash
npm install
npm run dev
```

Open the local Vite URL shown in the terminal.

## Modules
- Process and Thread Simulator: create, run, wait, and terminate processes and threads.
- CPU Scheduling: FCFS, non-preemptive SJF, non-preemptive Priority and Round Robin, with Gantt timeline and metrics.
- Synchronization: Producer–Consumer, Readers–Writers, Dining Philosophers and Sleeping Barber.
- Deadlock Analyzer: Banker's safety algorithm.
- Memory Management: First Fit, Best Fit and Worst Fit.
- Virtual Memory: FIFO, LRU and Optimal page replacement.
- Mini File System: FAT-style virtual disk, nested directories, file create/read/update/delete, file information, directory tree, disk usage statistics and command shell.

## Exclusions retained
- MLFQ scheduling is not included.
- Clock page replacement is not included.
- CPU scheduling and virtual-memory features remain as in the supplied frontend; the Mini File System has been added as a working module.

## Mini File System API
- `GET /api/file-system/status`
- `GET /api/file-system/files`
- `POST /api/file-system/files`
- `GET /api/file-system/files/<filename>`
- `PUT /api/file-system/files/<filename>`
- `DELETE /api/file-system/files/<filename>`
- `GET /api/file-system/files/<filename>/info`
- `GET/POST /api/file-system/directories`
- `DELETE /api/file-system/directories/<dirname>`
- `GET /api/file-system/tree`
- `POST /api/file-system/command`

The virtual disk is in-memory: its contents reset when the Flask backend restarts.
