"""Audit electric meter readings from two substations."""
import multiprocessing as mp
import time


class Reader(mp.Process):
    def __init__(self, name, readings, gate, output, lock):
        super().__init__(name=name)
        self.readings, self.gate = readings, gate
        self.output, self.lock = output, lock

    def run(self):
        self.gate.wait(timeout=15)
        with self.lock:
            print(self.name, "uploaded", len(self.readings), "readings", flush=True)
        self.output.put((self.name, self.readings))


def rms(values):
    return (sum(x*x for x in values) / len(values)) ** 0.5


def report(channel, results):
    with channel:
        channel.send(sorted(name for name, voltage in results if voltage > 240))


def watchdog():
    # An isolated timer owns no shared resources when cancelled.
    time.sleep(60)
    print("Audit exceeded one minute", flush=True)


def main():
    timer = mp.Process(target=watchdog, daemon=True, name="Deadline")
    timer.start()
    try:
        batches = {"North": [230, -230], "South": [250, -250]}
        gate, output, lock = mp.Barrier(2), mp.Queue(), mp.Lock()
        readers = [Reader(k, v, gate, output, lock) for k, v in batches.items()]
        for reader in readers:
            reader.start()
        data = dict(output.get(timeout=30) for _ in readers)
        for reader in readers:
            reader.join()
            assert reader.exitcode == 0
        output.close()
        with mp.Pool(2) as pool:
            results = list(zip(data, pool.map(rms, data.values())))
        receive, send = mp.Pipe(duplex=False)
        auditor = mp.Process(target=report, args=(send, results), name="Auditor")
        auditor.start()
        send.close()
        with receive:
            alerts = receive.recv()
        auditor.join()
        assert auditor.exitcode == 0 and alerts == ["South"]
        for name, voltage in sorted(results):
            print(name, voltage, "V RMS")
        print("Overvoltage:", *alerts)
    finally:
        timer.terminate()
        timer.join()


if __name__ == "__main__":
    mp.set_start_method("spawn")
    main()
