
import threading
import time


class DiningPhilosophers:

    def __init__(self, total_philosophers=5):

        self.total = total_philosophers

        # One lock for each fork
        self.forks = [
            threading.Lock()
            for _ in range(total_philosophers)
        ]

        # Track philosopher states
        self.states = ["Thinking"] * total_philosophers

        # Protect shared states and logs
        self.mutex = threading.Lock()

        self.log = []

    def dine(self, philosopher_id):

        left_fork = philosopher_id
        right_fork = (philosopher_id + 1) % self.total

        with self.mutex:
            self.states[philosopher_id] = "Hungry"

            self.log.append({
                "philosopher": philosopher_id + 1,
                "action": "hungry",
                "message": f"Philosopher {philosopher_id + 1} is hungry"
            })

        # Acquire forks in a fixed order to avoid circular waiting
        first_fork = min(left_fork, right_fork)
        second_fork = max(left_fork, right_fork)

        with self.forks[first_fork]:
            with self.forks[second_fork]:

                with self.mutex:
                    self.states[philosopher_id] = "Eating"

                    self.log.append({
                        "philosopher": philosopher_id + 1,
                        "action": "eating",
                        "message": f"Philosopher {philosopher_id + 1} is eating"
                    })

                time.sleep(3)

        with self.mutex:
            self.states[philosopher_id] = "Thinking"

            self.log.append({
                "philosopher": philosopher_id + 1,
                "action": "thinking",
                "message": f"Philosopher {philosopher_id + 1} finished eating and is thinking"
            })

