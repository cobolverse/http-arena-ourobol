# http-arena-ourobol

An entry for the [HTTP Arena](https://http-arena.com) December Hackathon, built with
**ourobol**. Private until the hackathon's results are out.

The server is an HTCPCP ([RFC 2324](https://www.rfc-editor.org/rfc/rfc2324)) coffee pot on
port 8080, written in COBOL: [`pot.cbl`](pot.cbl). Every cobolverse entry carries the same
`pot.cbl`, so the compilers race on equal code.

## Status

Builds with ourobol from the branch of [cobolverse/ourobol#16](https://github.com/cobolverse/ourobol/pull/16), which adds `CALL` of C functions. Once it merges, pin `OUROBOL_REV` to a commit on main.

## How it works

- One fixed-format COBOL source, no `ALLOCATE`, no `ADDRESS OF`, no intrinsic functions, so
  every compiler in cobolverse can aim at it.
- The system calls are static `CALL`s of C library functions: `socket`, `setsockopt`,
  `bind`, `listen`, `epoll_create1`, `epoll_ctl`, `epoll_wait`, `accept4`, `recv`, `send`,
  `shutdown`, `close`, `fork`, `sched_getaffinity`, `syscall` (for io_uring) and `strtol`.
- One process per CPU in the affinity mask, each with its own `SO_REUSEPORT` listener.
  Keep-alive and pipelining; a request split over reads is kept until the rest arrives.
- Each process waits with io_uring where the kernel allows it (Linux 6.5 or later, and a
  seccomp profile that lets io_uring through, as the bench host's `seccomp=unconfined`
  does): one multishot accept, one multishot receive per connection into a ring of 256
  buffers, and answers sent with `send`. That is about one system call per request instead
  of two. The rings sit in the pot's own storage (`IORING_SETUP_NO_MMAP`), so COBOL reads
  them without pointers. Where io_uring is not there, the same process falls back to a
  level-triggered epoll loop; the answers are the same either way. The log's first line
  says which: `pot: io_uring` or `pot: epoll`.
- Every answer is computed for its request: the pot from the target (`/pot-N` or one of the
  RFC's 23 coffee schemes), `Accept-Additions` with q weights in thousandths, a stable
  insertion sort, and the `Safe` header.

## Checks

`.github/workflows/ci.yml` runs on every push:

1. builds the GnuCOBOL 3.2 reference (`reference/Dockerfile`) and runs the hackathon's own
   validator (`tests/htcpcp.py`, vendored from HttpArena) against it;
2. builds this entry (`Dockerfile`) and runs the same validator;
3. sends both pots the same 2,010 requests (`tests/record.py`, some pipelined) and diffs the
   answers byte for byte;
4. times both with wrk for 10 seconds (`tests/bench.sh`), a rough comparison on a shared
   4-CPU runner, shown in the run's summary.

Locally: `tests/check.sh Dockerfile pot-entry entry.txt` (needs Docker and Python 3). Both
scripts run the container with `--security-opt seccomp=unconfined --ulimit memlock=-1:-1`,
as the HttpArena bench host does; with Docker's default seccomp profile the pot uses epoll.

## Submitting

Not submitted. The hackathon takes a folder `frameworks/<name>/` in a pull request to
[http-arena/HttpArena](https://github.com/http-arena/HttpArena) with this `Dockerfile`,
`pot.cbl` and [`meta.json`](meta.json), before 2026-12-31 18:00 UTC. A pull request is
public; to keep the code private until the results, the rules allow a Dockerfile that is one
`FROM` line naming a public image pinned by digest, with the source made public by
2027-01-01.
