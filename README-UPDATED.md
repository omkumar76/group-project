# Operating System Simulator – Updated Files

## Run the project

### 1. Backend
Open a terminal in the `backend` folder:

```bash
python -m pip install -r requirements.txt
python app.py
```

The Flask API runs at `http://127.0.0.1:5000`.

### 2. Frontend
Open another terminal in the project root:

```bash
npm install
npm run dev
```

Open the Vite URL shown in the terminal.

## Included updates
- Process and thread creation, state controls, termination and context switching (uses the existing Flask APIs).
- CPU scheduling: FCFS, non-preemptive SJF, non-preemptive Priority and Round Robin, with execution timeline and waiting/turnaround metrics.
- Synchronization interfaces for Producer–Consumer, Readers–Writers, Dining Philosophers and Sleeping Barber.
- Banker's algorithm safety check and Need matrix.
- First Fit, Best Fit and Worst Fit memory allocation.
- Virtual memory FIFO, LRU and Optimal page replacement.

## Explicit exclusions retained
- MLFQ scheduling.
- Clock page replacement.
- Mini File System frontend/code additions. The original backend and file-system source files are preserved unchanged.
