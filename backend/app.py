
from flask import Flask, jsonify, request
from flask_cors import CORS
import time

from synchronization.producer_consumer import ProducerConsumer
import threading
from synchronization.readers_writers import ReadersWriters
from synchronization.dining_philosophers import DiningPhilosophers
from synchronization.sleeping_barber import SleepingBarber
from file_system.virtual_disk import VirtualDisk
from process_thread.process_manager import ProcessManager

app = Flask(__name__)
CORS(app)

pc = ProducerConsumer(capacity=5)
rw = ReadersWriters()
reader_counter = 0
writer_counter = 0
dp = DiningPhilosophers(total_philosophers=5)
sb = SleepingBarber(waiting_chairs=3)
barber_thread = threading.Thread(
    target=sb.barber_work,
    daemon=True
)
customer_counter = 0

barber_thread.start()

disk = VirtualDisk(total_blocks=100)
pm = ProcessManager()

@app.route("/")
def home():
    return jsonify({
        "message": "Operating System Simulator Backend Running"
    })


@app.route("/api/producer-consumer/status", methods=["GET"])
def status():
    buffer = list(pc.buffer)

    return jsonify({
        "buffer": buffer,
        "capacity": pc.capacity,
        "empty_slots": pc.capacity - len(buffer),
        "full_slots": len(buffer),
        "mutex_locked": pc.mutex.locked(),
        "log": pc.log
    })


@app.route("/api/producer-consumer/produce", methods=["POST"])
def produce():
    data = request.get_json(silent=True) or {}
    item = data.get("item")

    if item is None or str(item).strip() == "":
        return jsonify({"error": "Item is required"}), 400

    if not pc.empty.acquire(blocking=False):
        return jsonify({"error": "Buffer is full"}), 409

    try:
        with pc.mutex:
            pc.buffer.append(item)

            # Demonstration delay to make mutex locking observable
            time.sleep(0.8)

            pc.log.append({
                "action": "produce",
                "item": item,
                "buffer": list(pc.buffer),
                "message": f"Producer produced: {item}"
            })

    except Exception:
        pc.empty.release()
        raise

    pc.full.release()

    return jsonify({
        "message": f"Item {item} produced successfully",
        "buffer": list(pc.buffer)
    })


@app.route("/api/producer-consumer/consume", methods=["POST"])
def consume():

    if not pc.full.acquire(blocking=False):
        return jsonify({"error": "Buffer is empty"}), 409

    try:
        with pc.mutex:
            item = pc.buffer.popleft()

            # Demonstration delay to make mutex locking observable
            time.sleep(0.8)

            pc.log.append({
                "action": "consume",
                "item": item,
                "buffer": list(pc.buffer),
                "message": f"Consumer consumed: {item}"
            })

    except Exception:
        pc.full.release()
        raise

    pc.empty.release()

    return jsonify({
        "message": f"Item {item} consumed successfully",
        "item": item,
        "buffer": list(pc.buffer)
    })


# READER-WRITER APIs

@app.route("/api/readers-writers/status", methods=["GET"])
def rw_status():
    with rw.condition:
        return jsonify({
            "shared_data": rw.shared_data,
            "active_readers": rw.active_readers,
            "waiting_readers": rw.waiting_readers,
            "waiting_writers": rw.waiting_writers,
            "writer_active": rw.writer_active,
            "read_count": rw.read_count,
            "log": list(rw.log)
        })


@app.route("/api/readers-writers/reader", methods=["POST"])
def start_reader():
    global reader_counter

    reader_counter += 1
    reader_id = reader_counter

    thread = threading.Thread(
        target=rw.start_read,
        args=(reader_id,),
        daemon=True
    )
    thread.start()

    return jsonify({
        "message": f"Reader {reader_id} started",
        "reader_id": reader_id
    }), 202


@app.route("/api/readers-writers/writer", methods=["POST"])
def start_writer():
    global writer_counter

    data = request.get_json(silent=True) or {}
    new_data = data.get("data")

    if new_data is None or str(new_data).strip() == "":
        return jsonify({"error": "Please provide data to write"}), 400

    writer_counter += 1
    writer_id = writer_counter

    thread = threading.Thread(
        target=rw.start_write,
        args=(writer_id, str(new_data)),
        daemon=True
    )
    thread.start()

    return jsonify({
        "message": f"Writer {writer_id} started",
        "writer_id": writer_id
    }), 202
# DINING PHILOSOPHERS APIs

@app.route("/api/dining-philosophers/status", methods=["GET"])
def dp_status():
    with dp.mutex:
        return jsonify({
            "total_philosophers": dp.total,
            "states": dp.states.copy(),
            "log": dp.log.copy()
        })


@app.route("/api/dining-philosophers/dine", methods=["POST"])
def start_dining():
    data = request.get_json(silent=True) or {}

    philosopher_id = data.get("philosopher_id")

    if philosopher_id is None:
        return jsonify({"error": "Philosopher ID is required"}), 400

    try:
        philosopher_id = int(philosopher_id)
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid philosopher ID"}), 400

    if philosopher_id < 0 or philosopher_id >= dp.total:
        return jsonify({"error": "Invalid philosopher ID"}), 400

    thread = threading.Thread(
        target=dp.dine,
        args=(philosopher_id,),
        daemon=True
    )
    thread.start()

    return jsonify({
        "message": f"Philosopher {philosopher_id + 1} started dining"
    }), 202


# SLEEPING BARBER APIs

@app.route("/api/sleeping-barber/status", methods=["GET"])
def sb_status():
    with sb.mutex:
        return jsonify({
            "waiting_chairs": sb.waiting_chairs,
            "waiting_customers": list(sb.customers),
            "barber_status": (
                "Sleeping" if sb.barber_sleeping else "Working"
            ),
            "current_customer": sb.current_customer,
            "log": sb.log.copy()
        })


@app.route("/api/sleeping-barber/customer", methods=["POST"])
def add_customer():
    global customer_counter

    data = request.get_json(silent=True) or {}

    customer_counter += 1
    customer_id = customer_counter

    thread = threading.Thread(
        target=sb.arrive,
        args=(customer_id,),
        daemon=True
    )
    thread.start()

    return jsonify({
        "message": f"Customer {customer_id} arrived",
        "customer_id": customer_id
    }), 202

# MINI FILE SYSTEM APIs

@app.route("/api/file-system/status", methods=["GET"])
def file_system_status():
    status = disk.get_status()
    status["files"] = disk.list_files()
    status["directories"] = disk.list_directories()
    return jsonify(status)


@app.route("/api/file-system/files", methods=["GET"])
def get_files():
    return jsonify({
        "files": disk.list_files()
    })


@app.route("/api/file-system/files", methods=["POST"])
def create_file():
    data = request.get_json(silent=True) or {}

    filename = data.get("filename")
    content = data.get("content")
    parent = data.get("parent", "root")

    if not isinstance(filename, str) or not filename.strip():
        return jsonify({"error": "Filename is required"}), 400

    if not isinstance(content, str):
        return jsonify({"error": "File content is required"}), 400

    if not isinstance(parent, str) or not parent.strip():
        return jsonify({"error": "Invalid parent directory"}), 400

    filename = filename.strip()
    parent = parent.strip()

    success = disk.create_file(filename, content, parent)

    if not success:
        return jsonify({
            "error": "File already exists, directory not found, or insufficient disk space"
        }), 409

    return jsonify({
        "message": "File created successfully",
        "filename": filename,
        "parent": parent
    }), 201


@app.route("/api/file-system/files/<filename>", methods=["GET"])
def open_file(filename):
    content = disk.open_file(filename)

    if content is None:
        return jsonify({"error": "File not found"}), 404

    return jsonify({
        "filename": filename,
        "content": content
    })


@app.route("/api/file-system/files/<filename>", methods=["DELETE"])
def delete_file(filename):
    if not disk.remove_file(filename):
        return jsonify({"error": "File not found"}), 404

    return jsonify({
        "message": "File deleted successfully",
        "filename": filename
    })


@app.route("/api/file-system/files/<filename>/info", methods=["GET"])
def file_info(filename):
    info = disk.get_file_info(filename)

    if info is None:
        return jsonify({"error": "File not found"}), 404

    return jsonify(info)


# Get all directories in the file system
@app.route("/api/file-system/directories", methods=["GET"])
def get_directories():
    return jsonify({
        "directories": disk.list_directories()
    })


# Get complete directory tree
@app.route("/api/file-system/tree", methods=["GET"])
def get_directory_tree():
    tree = disk.get_directory_tree()
    return jsonify(tree)


@app.route("/api/file-system/directories", methods=["POST"])
def create_directory():
    data = request.get_json(silent=True) or {}
    dirname = data.get("name")
    parent = data.get("parent", "root")

    if not isinstance(dirname, str) or not dirname.strip():
        return jsonify({"error": "Directory name is required"}), 400

    if not isinstance(parent, str) or not parent.strip():
        return jsonify({"error": "Invalid parent directory"}), 400

    dirname = dirname.strip()
    parent = parent.strip()

    if not disk.create_directory(dirname, parent):
        return jsonify({
            "error": "Directory already exists or parent directory not found"
        }), 409

    return jsonify({
        "message": "Directory created successfully",
        "name": dirname,
        "parent": parent
    }), 201

# PROCESS AND THREAD SIMULATOR APIs

@app.route("/api/processes", methods=["POST"])
def create_process():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    priority = data.get("priority", 1)
    memory = data.get("memory", 0)

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Process name is required"}), 400

    process = pm.create_process(name.strip(), priority, memory)

    return jsonify(process), 201
@app.route("/api/processes", methods=["GET"])
def get_processes():
    processes = pm.get_all_processes()

    return jsonify({
        "processes": processes
    })
@app.route("/api/processes/<int:pid>/threads", methods=["POST"])
def create_thread(pid):
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    burst_time = data.get("burst_time", 0)

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Thread name is required"}), 400

    thread = pm.create_thread(pid, name.strip(), burst_time)

    if thread is None:
        return jsonify({"error": "Process not found"}), 404

    return jsonify(thread), 201
@app.route("/api/threads", methods=["GET"])
def get_threads():
    threads = pm.get_all_threads()

    return jsonify({
        "threads": threads
    })
@app.route("/api/threads/<int:tid>", methods=["GET"])
def get_thread(tid):
    thread = pm.get_thread(tid)

    if thread is None:
        return jsonify({"error": "Thread not found"}), 404

    return jsonify(thread)
@app.route("/api/processes/<int:pid>/state", methods=["PATCH"])
def update_process_state(pid):
    data = request.get_json(silent=True) or {}

    new_state = data.get("state")

    if not new_state:
        return jsonify({"error": "New state is required"}), 400

    result = pm.change_process_state(pid, new_state)

    if result is None:
        return jsonify({"error": "Process not found"}), 404

    if result is False:
        return jsonify({"error": "Invalid process state"}), 400

    return jsonify(result)
@app.route("/api/threads/<int:tid>/state", methods=["PATCH"])
def update_thread_state(tid):
    data = request.get_json(silent=True) or {}

    new_state = data.get("state")

    if not new_state:
        return jsonify({"error": "New state is required"}), 400

    result = pm.change_thread_state(tid, new_state)

    if result is None:
        return jsonify({"error": "Thread not found"}), 404

    if result is False:
        return jsonify({"error": "Invalid thread state"}), 400

    return jsonify(result)
@app.route("/api/processes/<int:pid>", methods=["DELETE"])
def terminate_process(pid):
    result = pm.terminate_process(pid)

    if result is None:
        return jsonify({"error": "Process not found"}), 404

    return jsonify({
        "message": "Process terminated successfully",
        "process": result
    })
@app.route("/api/threads/<int:tid>", methods=["DELETE"])
def terminate_thread(tid):
    result = pm.terminate_thread(tid)

    if result is None:
        return jsonify({"error": "Thread not found"}), 404

    return jsonify({
        "message": "Thread terminated successfully",
        "thread": result
    })
@app.route("/api/processes/<int:pid>/context-switch", methods=["POST"])
def context_switch(pid):
    result = pm.context_switch(pid)

    if result is None:
        return jsonify({"error": "Process not found"}), 404

    if "error" in result:
        return jsonify(result), 400

    return jsonify(result)
@app.route("/api/processes/current", methods=["GET"])
def get_current_process():
    process = pm.get_current_process()

    if process is None:
        return jsonify({"message": "No process is currently running"}), 404

    return jsonify(process)

if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)
