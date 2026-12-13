
import threading
import time


class ReadersWriters:

    def __init__(self):
        self.read_count = 0
        self.active_readers = 0
        self.waiting_readers = 0
        self.waiting_writers = 0
        self.writer_active = False

        self.mutex = threading.Lock()
        self.condition = threading.Condition(self.mutex)

        self.shared_data = "Initial Data"
        self.log = []

    def start_read(self, reader_id):

        with self.condition:
            self.waiting_readers += 1

            while self.writer_active or self.waiting_writers > 0:
                self.condition.wait()

            self.waiting_readers -= 1
            self.read_count += 1
            self.active_readers = self.read_count

            self.log.append({
                "action": "read_start",
                "reader": reader_id,
                "message": f"Reader {reader_id} started reading"
            })

        time.sleep(2)

        with self.condition:
            data = self.shared_data

            self.read_count -= 1
            self.active_readers = self.read_count

            self.log.append({
                "action": "read_end",
                "reader": reader_id,
                "message": f"Reader {reader_id} finished reading"
            })

            if self.read_count == 0:
                self.condition.notify_all()

        return data

    def start_write(self, writer_id, new_data):

        with self.condition:
            self.waiting_writers += 1

            while self.writer_active or self.active_readers > 0:
                self.condition.wait()

            self.waiting_writers -= 1
            self.writer_active = True

            self.log.append({
                "action": "write_start",
                "writer": writer_id,
                "message": f"Writer {writer_id} started writing"
            })

        time.sleep(2)

        with self.condition:
            self.shared_data = new_data

            self.log.append({
                "action": "write_end",
                "writer": writer_id,
                "message": f"Writer {writer_id} finished writing"
            })

            self.writer_active = False
            self.condition.notify_all()

        return self.shared_data
