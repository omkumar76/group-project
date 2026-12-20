import threading
from synchronization.producer_consumer import ProducerConsumer
from synchronization.readers_writers import ReadersWriters
from synchronization.dining_philosophers import DiningPhilosophers
from synchronization.sleeping_barber import SleepingBarber
def create_sync_state():
    state = {
        "pc": ProducerConsumer(5),
        "rw": ReadersWriters(),
        "dp": DiningPhilosophers(5),
        "sb": SleepingBarber(3),
        "counters": {"reader": 0, "writer": 0, "customer": 0},
    }
    threading.Thread(target=state["sb"].barber_work, daemon=True).start()
    return state
