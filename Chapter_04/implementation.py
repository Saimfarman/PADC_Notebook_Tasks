"""Route parcels across a grid of depots and relay local congestion."""
from mpi4py import MPI


def main():
    world = MPI.COMM_WORLD
    n = world.Get_size()
    grid = world.Create_cart(MPI.Compute_dims(n, 2), periods=[True, True])
    rank = grid.Get_rank()
    capacity = grid.bcast(2*n if rank == 0 else None, root=0)
    manifest = None
    if rank == 0:
        manifest = [[1 + (i + 2*j) % 3 for j in range(n)] for i in range(n)]
    outbound = grid.scatter(manifest, root=0)
    inbound = grid.alltoall(outbound)
    load = sum(inbound)

    # Exchange in one operation so every depot can send at once.
    axis = 1 if grid.Get_topo()[0][1] > 1 else 0
    previous, following = grid.Shift(axis, 1)
    neighbor = grid.sendrecv(load, dest=following, source=previous)
    rows = grid.gather((grid.Get_coords(rank), load, neighbor), root=0)
    total = grid.reduce(load, op=MPI.SUM, root=0)
    if rank == 0:
        assert total == sum(map(sum, manifest))
        for i, (position, count, upstream) in enumerate(rows):
            assert count == sum(row[i] for row in manifest)
            print("Depot", i, position, "received", count, "upstream", upstream,
                  "overflow", max(0, count - capacity))
        print("Parcels accounted for:", total)
    grid.Free()


if __name__ == "__main__":
    main()
