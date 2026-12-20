#!/usr/bin/env python3
"""Send the same random HTCPCP requests to a running pot and print every raw answer,
one per line, so two pots (an entry and the GnuCOBOL reference) can be compared byte
for byte.

    record.py [--port 8080] [--seed 7] [--count 2000]
"""
import argparse
import random
import socket
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import htcpcp  # noqa: E402


def read_answer(sock, buf):
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(65536)
        if not chunk:
            raise ConnectionError("closed before the head")
        buf += chunk
    head, _, rest = buf.partition(b"\r\n\r\n")
    length = 0
    for line in head.split(b"\r\n")[1:]:
        k, _, v = line.partition(b":")
        if k.strip().lower() == b"content-length":
            length = int(v.strip())
    while len(rest) < length:
        chunk = sock.recv(65536)
        if not chunk:
            raise ConnectionError("closed before the body")
        rest += chunk
    return head + b"\r\n\r\n" + rest[:length], rest[length:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--count", type=int, default=2000)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    kinds = htcpcp.kinds(8)
    sock = socket.create_connection(("127.0.0.1", a.port), timeout=5)
    buf = b""
    out = sys.stdout
    for i in range(a.count):
        raw, _ = htcpcp.concrete(rnd, rnd.choice(kinds))
        # every 25th request opens a new connection, as gcannon does
        if i and i % 25 == 0:
            sock.close()
            sock = socket.create_connection(("127.0.0.1", a.port), timeout=5)
            buf = b""
        sock.sendall(raw)
        answer, buf = read_answer(sock, buf)
        out.write(repr(answer)[2:-1] + "\n")
    # a few pipelined requests in one write
    raws = [htcpcp.concrete(rnd, rnd.choice(kinds))[0] for _ in range(10)]
    sock.sendall(b"".join(raws))
    for _ in raws:
        answer, buf = read_answer(sock, buf)
        out.write(repr(answer)[2:-1] + "\n")
    sock.close()


if __name__ == "__main__":
    main()
