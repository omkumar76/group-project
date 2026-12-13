import threading
from collections import deque
class ProducerConsumer:
    def __init__(self, capacity=5):
        self.buffer=deque(); self.capacity=capacity
        self.empty=threading.Semaphore(capacity); self.full=threading.Semaphore(0)
        self.mutex=threading.Lock(); self.log=[]
