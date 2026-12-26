# Chapter 3 · Multiprocessing for a voltage audit

Two substations upload signed voltage samples. The audit flags any station whose root mean square (RMS) voltage exceeds 240 V. Averaging signed readings directly would hide both signals.

## Run independently

Use Python 3.12 in this directory. Run the commands in a terminal with your virtual environment activated. The example supplies its own data.

```bash
python implementation.py
```

## Sample output (excerpt)

```text
North 230.0 V RMS
South 250.0 V RMS
Overvoltage: South
```

The reader logs can arrive in either order. For South, square both samples, average the squares and take the square root to get 250 V. The parent verifies the alert list and process exit codes. With only four samples, process startup can dominate the arithmetic.

## How the cookbook examples fit together

| Source files | Role in [implementation.py](implementation.py) |
| --- | --- |
| `spawning_processes.py`, `spawning_processes_namespace.py`, `myFunc.py` | The guarded entry point uses spawn. Module-level targets remain importable in the single-file layout. |
| `process_in_subclass.py`, `naming_processes.py` | Each Reader process uses the station name. |
| `processes_barrier.py` | Readers rendezvous before uploading. A lock serializes logs while the timer runs independently. |
| `communicating_with_queue.py` | The parent drains both station batches before joining readers. |
| `process_pool.py` | Pool.map computes RMS across independent batches. |
| `communicating_with_pipe.py` | A one-way pipe carries the auditor’s alert list. |
| `run_background_processes.py`, `run_background_processes_no_daemons.py`, `killing_processes.py` | Readers and auditor finish normally. The parent terminates and joins the isolated daemon timer in finally. |

Source material — Packt, [Python Parallel Programming Cookbook, Second Edition · Chapter 3](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition/tree/master/Chapter03). The scenario and test data are original.
