
import threading
import time

from synchronization.producer_consumer import ProducerConsumer

pc = ProducerConsumer(capacity=3)


def producer():
    for i in range(1, 6):
        pc.produce(i)
        time.sleep(1)


def consumer():
    for i in range(1, 6):
        item = pc.consume()
        time.sleep(2)


t1 = threading.Thread(target=producer)
t2 = threading.Thread(target=consumer)

t1.start()
t2.start()

t1.join()
t2.join()

print("\nFinal Buffer:", list(pc.buffer))

