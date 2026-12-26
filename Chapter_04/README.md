# Chapter 4 · MPI parcel routing

Each depot sends parcels to every destination, including its own local counter. Depots have capacity for twice the number of ranks. Each depot also needs the load of its upstream neighbor. Install Open MPI and its development headers or an equivalent MPI runtime first.

## Run independently

Use Python 3.12 in this directory. Run the commands in a terminal with your virtual environment activated. The example supplies its own data.

```bash
python -m pip install mpi4py==4.1.2
winget install --id Microsoft.msmpi -e --accept-package-agreements --accept-source-agreements
$env:Path += ";C:\Program Files\Microsoft MPI\Bin"
mpiexec -n 4 python implementation.py
```

## Sample output (excerpt)

```text
Depot 1 [0, 1] received 9 upstream 7 overflow 1
Parcels accounted for: 31
```

For four ranks the grid is 2 × 2. Depot 1 receives 3 + 1 + 2 + 3 = 9 parcels against capacity 8. The program checks every destination column and the global total. Try two ranks to see the topology and manifest change. Open MPI users with fewer than four slots can add --oversubscribe after mpiexec.

## How the cookbook examples fit together

| Source files                                              | Role in [implementation.py](implementation.py)                                        |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `helloworld_MPI.py`, `virtualTopology.py`             | Ranks identify depots on a periodic Cartesian grid.                                  |
| `broadcast.py`, `scatter.py`                          | Rank zero shares capacity and distributes one manifest row per rank.                 |
| `alltoall.py`                                           | Exchange one count per destination to turn outbound rows into inbound columns.       |
| `pointToPointCommunication.py`, `deadLockProblems.py` | Shift finds neighbors. sendrecv pairs the send and receive to avoid a circular wait. |
| `gather.py`, `reduction.py`                           | Gather preserves depot detail while SUM reduces all loads to one total.              |

Source material — Packt, [Python Parallel Programming Cookbook, Second Edition · Chapter 4](https://github.com/PacktPublishing/Python-Parallel-Programming-Cookbook-Second-Edition/tree/master/Chapter04). The scenario and test data are original.
