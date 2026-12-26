# Chapter 2 · Threading in a warehouse

Three packers share two benches. The shift starts with two units and six orders requiring eleven. A supplier delivers ten units when the first shortage occurs. Can the team finish without overselling?

## Run independently

Use Python 3.12 in this directory. Run the commands in a terminal with your virtual environment activated. The example supplies its own data.

```bash
python implementation.py
```

## Sample output (excerpt)

```text
6 orders packed | 11 units dispatched | 1 left
```

Worker names and completion order vary. The final check compares each dispatched order with its request and verifies that 2 + 10 − 11 = 1. The sleep represents packing time.

During a demo, trace an order for three units. It signals the supplier and releases the inventory lock while waiting. After delivery, each waiting thread checks stock again before subtracting units. The fixed delivery covers this batch. Larger batches need a matching restock policy.

## How the cookbook examples fit together

| Source files | Role in [implementation.py](implementation.py) |
| --- | --- |
| `Thread_definition.py`, `Thread_name_and_processes.py`, `Thread_determine.py` | Start a named supplier and identify each packer in the log. Join all threads before checking totals. |
| `MyThreadClass.py`, `MyThreadClass_lock.py`, `MyThreadClass_lock_2.py` | Packer subclasses Thread. A mutex protects the dispatch record and its log line. |
| `Barrier.py` | Three packers and the dispatcher start together. |
| `Rlock.py`, `Condition.py` | reserve holds the condition lock while enough acquires it again. wait_for handles repeated checks. |
| `Event.py` | One shortage signal triggers the supplier. |
| `Semaphore.py` | Only two workers can occupy benches. |
| `Threading_with_queue.py` | A FIFO queue assigns jobs. Each worker acknowledges its final stop marker. |

Source material — Packt, [Python Parallel Programming Cookbook, Second Edition · Chapter 2](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition/tree/master/Chapter02). The scenario and test data are original.
