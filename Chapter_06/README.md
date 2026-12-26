# Chapter 6 · Distributed services for a print shop

A customer submits a three-page proof. The shop transfers the file, calculates a price and checks a five-dollar budget before queueing the job.

## Run independently

Use Python 3.12 in this directory. Run the commands in a terminal with your virtual environment activated. The example supplies its own data.

```bash
python -m pip install celery==5.7.0 Pyro4==4.82
python implementation.py
```

## Sample output (excerpt)

```text
3 pages | 275 cents | Intake -> Budget -> Queued
```

The UTC timestamp changes. The program verifies the downloaded bytes, the quote (3 × 75 + 50 cents) and the approval path. For a rejection demonstration, call approve(501) from a Python shell after importing it from implementation.

This single-machine demo uses TCP and Pyro4 on loopback with ephemeral ports. A Celery worker runs in the same process with an in-memory broker and result backend. Jobs disappear on exit. Separate machines would require a shared broker, reachable services and secure access controls.

## How the cookbook examples fit together

| Source files                                                                                                   | Role in [implementation.py](implementation.py)                                                                                                      |
| -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `server.py`, `client.py`, `server2.py`, `client2.py`                                                   | One TCP request returns a timestamp line followed by file bytes until connection close.                                                            |
| `mytext.txt`, `received.txt`                                                                               | A temporary proof and its downloaded copy exercise file transfer without leaving artifacts.                                                        |
| `addTask.py`, `addTask_main.py`                                                                            | Both socket and Celery folders contain task examples. The quote task and its caller submit work with delay and retrieve the result with a timeout. |
| `pyro_server.py`, `pyro_client.py`                                                                         | An exposed object accepts a remote call through a proxy.                                                                                           |
| `chainTopology.py`, `server_chain_1.py`, `server_chain_2.py`, `server_chain_3.py`, `client_chain.py` | Three objects share one daemon. Intake calls Budget, which can stop the chain before Queued.                                                       |

Source material — Packt, [Python Parallel Programming Cookbook, Second Edition · Chapter 6](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition/tree/master/Chapter06). The scenario and test data are original.
