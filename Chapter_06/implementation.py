"""Price a print job sent over TCP, then route it for approval."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import socket
from tempfile import TemporaryDirectory

from celery import Celery
from celery.contrib.testing.worker import start_worker
import Pyro4

app = Celery("printing", broker="memory://", backend="cache+memory://")
Pyro4.config.COMMTIMEOUT = 5


@app.task
def quote(pages, rate):
    return pages * rate + 50  # cents including binding


def serve(listener, document):
    conn, _ = listener.accept()
    with conn, conn.makefile("rb") as stream:
        conn.settimeout(5)
        if stream.readline(64) == b"GET proof\n":
            conn.sendall(datetime.now(timezone.utc).isoformat().encode() + b"\n")
            conn.sendall(document.read_bytes())


@Pyro4.expose
class Stage:
    def __init__(self, label, next_uri):
        self.label = label
        self.next_uri = next_uri

    def process(self, cents):
        if self.label == "Budget" and cents > 500:
            return ["Budget rejected"]
        if not self.next_uri:
            return [self.label]
        with Pyro4.Proxy(self.next_uri) as following:
            return [self.label] + following.process(cents)


def approve(price):
    with Pyro4.Daemon(host="127.0.0.1") as daemon, ThreadPoolExecutor(1) as pool:
        uri = None
        for label in ("Queued", "Budget", "Intake"):
            uri = str(daemon.register(Stage(label, uri)))
        loop = pool.submit(daemon.requestLoop)
        try:
            with Pyro4.Proxy(uri) as intake:
                return intake.process(price)
        finally:
            daemon.shutdown()
            loop.result()


def main():
    with TemporaryDirectory() as folder, socket.socket() as listener:
        original = Path(folder) / "proof.txt"
        original.write_bytes(b"Cover\fReport\fNotes")
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(5)
        with ThreadPoolExecutor(1) as pool:
            server = pool.submit(serve, listener, original)
            with socket.create_connection(listener.getsockname(), 5) as client:
                client.sendall(b"GET proof\n")
                with client.makefile("rb") as stream:
                    print("UTC receipt", stream.readline().decode().strip())
                    copy = Path(folder) / "received.txt"
                    copy.write_bytes(stream.read())
            server.result()
        assert copy.read_bytes() == original.read_bytes()
        pages = len(copy.read_bytes().split(b"\f"))
    with start_worker(app, pool="solo", perform_ping_check=False):
        price = quote.delay(pages, 75).get(timeout=10)
    path = approve(price)
    assert price == 275 and path == ["Intake", "Budget", "Queued"]
    print(pages, "pages |", price, "cents |", " -> ".join(path))


if __name__ == "__main__":
    main()
