
import threading
import time
from collections import deque


class ProducerConsumer:

    def __init__(self, capacity=5):

        self.buffer = deque()
        self.capacity = capacity

        self.empty = threading.Semaphore(capacity)
        self.full = threading.Semaphore(0)

        self.mutex = threading.Lock()

        self.log = []

    def produce(self, item):

        self.empty.acquire()

        with self.mutex:

            self.buffer.append(item)

            message = f"Producer produced: {item}"
            self.log.append({
                "action": "produce",
                "item": item,
                "buffer": list(self.buffer),
                "message": message
            })

            print(message)

        self.full.release()

    def consume(self):

        self.full.acquire()

        with self.mutex:

            item = self.buffer.popleft()

            message = f"Consumer consumed: {item}"
            self.log.append({
                "action": "consume",
                "item": item,
                "buffer": list(self.buffer),
                "message": message
            })

            print(message)

        self.empty.release()
        return item
