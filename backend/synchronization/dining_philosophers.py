import threading,time
class DiningPhilosophers:
    def __init__(self,total_philosophers=5):
        self.total=total_philosophers; self.forks=[threading.Lock() for _ in range(total_philosophers)]
        self.states=['Thinking']*total_philosophers; self.mutex=threading.Lock(); self.log=[]
    def dine(self, philosopher_id):
        left=philosopher_id; right=(philosopher_id+1)%self.total
        with self.mutex:
            self.states[philosopher_id]='Hungry'; self.log.append({'philosopher':philosopher_id+1,'action':'hungry','message':f'Philosopher {philosopher_id+1} is hungry'})
        with self.forks[min(left,right)]:
            with self.forks[max(left,right)]:
                with self.mutex:
                    self.states[philosopher_id]='Eating'; self.log.append({'philosopher':philosopher_id+1,'action':'eating','message':f'Philosopher {philosopher_id+1} is eating'})
                time.sleep(2)
        with self.mutex:
            self.states[philosopher_id]='Thinking'; self.log.append({'philosopher':philosopher_id+1,'action':'thinking','message':f'Philosopher {philosopher_id+1} finished eating and is thinking'})
