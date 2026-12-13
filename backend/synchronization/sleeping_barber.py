import threading
import time
from collections import deque


class SleepingBarber:

    def __init__(self, waiting_chairs=3):

        self.waiting_chairs = waiting_chairs
        self.customers = deque()

        self.mutex = threading.Lock()
        self.customer_available = threading.Semaphore(0)
        self.barber_ready = threading.Semaphore(0)

        self.barber_sleeping = True
        self.current_customer = None

        self.log = []

    def arrive(self, customer_id):

        with self.mutex:

            if len(self.customers) >= self.waiting_chairs:
                self.log.append({
                    "customer": customer_id,
                    "action": "left",
                    "message": f"Customer {customer_id} left because waiting room is full"
                })
                return False

            self.customers.append(customer_id)

            self.log.append({
                "customer": customer_id,
                "action": "waiting",
                "message": f"Customer {customer_id} is waiting"
            })

        self.customer_available.release()

        self.barber_ready.acquire()

        return True

    def barber_work(self):

        while True:

            self.customer_available.acquire()

            with self.mutex:

                if self.customers:
                    customer_id = self.customers.popleft()

                    self.current_customer = customer_id
                    self.barber_sleeping = False

                    self.log.append({
                        "customer": customer_id,
                        "action": "cutting",
                        "message": f"Barber started haircut for Customer {customer_id}"
                    })

            if self.current_customer is not None:

                self.barber_ready.release()

                time.sleep(3)

                with self.mutex:

                    self.log.append({
                        "customer": self.current_customer,
                        "action": "finished",
                        "message": f"Barber finished haircut for Customer {self.current_customer}"
                    })

                    self.current_customer = None
                    self.barber_sleeping = True
                    