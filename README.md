# http-arena-ourobol

An entry for the [HTTP Arena](https://http-arena.com) December Hackathon, built with
**ourobol**. Private until the hackathon's results are out.

The server is an HTCPCP ([RFC 2324](https://www.rfc-editor.org/rfc/rfc2324)) coffee pot on
port 8080, written in COBOL: [`pot.cbl`](pot.cbl). Every cobolverse entry carries the same
`pot.cbl`, so the compilers race on equal code.

## Status

Not yet: ourobol has no `CALL`, so it can't reach the C library's sockets. See *What the compiler still needs*.

## How it works

- One fixed-format COBOL source, no `ALLOCATE`, no `ADDRESS OF`, no intrinsic functions, so
  every compiler in cobolverse can aim at it.
- The system calls are static `CALL`s of C library functions: `socket`, `setsockopt`,
  `bind`, `listen`, `epoll_create1`, `epoll_ctl`, `epoll_wait`, `accept4`, `recv`, `send`,
  `close`, `fork`, `sched_getaffinity`.
- One process per CPU in the affinity mask, each with its own `SO_REUSEPORT` listener and
  level-triggered epoll loop. Keep-alive and pipelining; a request split over reads is kept
  until the rest arrives.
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

Locally: `tests/check.sh Dockerfile pot-entry entry.txt` (needs Docker and Python 3).

## Submitting

Not submitted. The hackathon takes a folder `frameworks/<name>/` in a pull request to
[http-arena/HttpArena](https://github.com/http-arena/HttpArena) with this `Dockerfile`,
`pot.cbl` and [`meta.json`](meta.json), before 2026-12-31 18:00 UTC. A pull request is
public; to keep the code private until the results, the rules allow a Dockerfile that is one
`FROM` line naming a public image pinned by digest, with the source made public by
2027-01-01.

## What the compiler still needs

- `CALL "name" USING BY VALUE ... BY REFERENCE ... RETURNING ...` of a C function (static, like `cobc -fstatic-call`). ourobol already writes C, so this is a direct C call with each argument as a 64-bit integer or an address in working storage. Its ROADMAP lists `CALL` as missing.
- `BINARY-CHAR UNSIGNED` and `BINARY-LONG UNSIGNED` (the epoll event mask and the CPU mask), if they are not already in.
