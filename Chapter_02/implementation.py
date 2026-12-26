"""Dispatch six orders with limited stock and two packing stations."""
import queue
import threading as th
import time


class Warehouse:
    def __init__(self):
        self.stock = 2
        self.available = th.Condition(th.RLock())
        self.shortage = th.Event()
        self.packed = {}

    def enough(self, units):
        with self.available:  # Re-enter the lock held by wait_for.
            return self.stock >= units

    def reserve(self, units):
        with self.available:
            if not self.enough(units):
                self.shortage.set()
            self.available.wait_for(lambda: self.enough(units))
            self.stock -= units

    def replenish(self):
        self.shortage.wait()
        with self.available:
            self.stock += 10
            self.available.notify_all()


class Packer(th.Thread):
    def run(self):
        start.wait()
        while True:
            order = jobs.get()
            try:
                if order is None:
                    return
                number, units = order
                warehouse.reserve(units)
                with benches:
                    time.sleep(0.01 * units)
                    with log_lock:
                        warehouse.packed[number] = units
                        print(self.name, "packed order", number, "units", units)
            finally:
                jobs.task_done()


if __name__ == "__main__":
    warehouse = Warehouse()
    jobs = queue.Queue()
    benches = th.Semaphore(2)
    log_lock = th.Lock()
    start = th.Barrier(4)
    workers = [Packer(name=f"Packer-{i}") for i in range(3)]
    supplier = th.Thread(target=warehouse.replenish, name="Supplier")
    supplier.start()
    for worker in workers:
        worker.start()
    orders = dict(enumerate([2, 3, 1, 2, 1, 2], 1))
    for item in orders.items():
        jobs.put(item)
    for worker in workers:
        jobs.put(None)
    start.wait()
    jobs.join()
    for thread in workers + [supplier]:
        thread.join()
    assert warehouse.packed == orders and warehouse.stock == 1
    print("6 orders packed | 11 units dispatched | 1 left")
