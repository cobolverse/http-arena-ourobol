#!/usr/bin/env python3
"""Send requests a benchmark never sends (split over reads, pipelined, odd and broken) and
print how each connection ends and what came back, so two pots can be compared.

    edge.py [port]
"""
import hashlib
import socket
import sys
import time
P=int(sys.argv[1]) if len(sys.argv)>1 else 8080
def talk(chunks,wait=.15,n=1):
    s=socket.create_connection(("127.0.0.1",P)); s.settimeout(wait+.25); out=b""
    for c in chunks: s.sendall(c); time.sleep(.004 if len(chunks)>1 else 0)
    end="open"
    try:
        while True:
            d=s.recv(65536)
            if not d: end="closed"; break
            out+=d
    except socket.timeout: pass
    except ConnectionError: end="reset"
    s.close(); return end,out
def r(t="/pot-3",h=(),b=b"start",m=b"BREW",cl=None):
    return m+b" "+t.encode()+b" HTTP/1.1\r\nHost: localhost:8080\r\n"+b"".join(x+b"\r\n" for x in h)+b"Content-Length: "+str(len(b) if cl is None else cl).encode()+b"\r\n\r\n"+b
A=b"Accept-Additions: "
base=r(h=[b"Content-Type: message/coffeepot",A+b"Skim;q=0.5, Whisky, Vanilla;q=0.8"])
C=[("every-split-%d"%i,[base[:i],base[i:]]) for i in range(1,len(base),3)]
C+=[("bytes",[base[i:i+1] for i in range(len(base))]),("pipe2",[base+r("/pot-0")]),("pipe300",[(base+r("/pot-0")+r(h=[A+b"Sugar"]))*100]),
 ("pipe-split",[base*3+base[:50],base[50:]+base]),("close",[r(h=[b"Connection: close"])]),("close-lower",[r(h=[b"connection:close"])+base]),
 ("keep",[r(h=[b"Connection: keep-alive"])]),("bad-target",[r("/tea")]),("bad-then-good",[r("/tea")+base]),("pot-x",[r("/pot-")]),("pot-3x",[r("/pot-3x")]),
 ("pot-10",[r("/pot-10")]),("pot-00",[r("/pot-00")]),("pot-05",[r("/pot-05")]),("garbage",[b"hello\r\n\r\n"]),("empty-line",[b"\r\n"]),("nl",[b"\n\n"]),
 ("lf-only",[base.replace(b"\r\n",b"\n")]),("scheme",[r("koffie://h/pot-3")]),("scheme-bad",[r("tea://h/pot-3")]),("scheme-teapot",[r("%E3%82%B3%E3%83%BC%E3%83%92%E3%83%BC://h:1/pot-0")]),
 ("scheme-nohost",[r("koffie:///pot-3")]),("scheme-nopath",[r("koffie://h")]),("scheme-short",[r("koffie:/h/pot-3")]),("caps",[r("KOFFIE://h/pot-3")]),
 ("hdr-upper",[r(h=[b"ACCEPT-ADDITIONS: Rum"])]),("hdr-lower",[r(h=[b"accept-additions:Rum;Q=0.25,Cream"])]),("cl-lower",[base.replace(b"Content-Length: ",b"content-length:")]),
 ("cl-spaces",[base.replace(b"Content-Length: ",b"Content-Length:   ")]),("cl-10",[r(b=b"start12345")]),("cl-0",[r(b=b"")]),("stop",[r(b=b"stop",h=[A+b"Rum"])]),("stopper",[r(b=b"stopper")]),("body-split",[base[:-2],base[-2:]+base]),
 ("big-cl",[r(cl=99999999999)]),("long-body",[r(b=b"x"*3000)]),("head-long",[r(h=[b"X-A: "+b"y"*600])]),("empty-add",[r(h=[A])]),("commas",[r(h=[A+b",, ,Rum,,"])]),
 ("tabs",[r(h=[A+b"Rum\t;\tq\t=\t0.5\t,\tSkim"])]),("q0",[r(h=[A+b"Rum;q=0,Skim;q=0.000"])]),("q-long",[r(h=[A+b"Rum;q=0.12345,Skim;q=0.124"])]),("q1.0",[r(h=[A+b"Rum;q=1.0,Skim;q=1.000,Cream"])]),
 ("q.",[r(h=[A+b"Rum;q=.5,Skim;q=0.6"])]),("param",[r(h=[A+b"Rum;x=1;q=0.5,Skim;q=0.6;y"])]),("noval",[r(h=[A+b"Rum;q,Skim;"])]),("ctl",[r(h=[A+b"Rum\x01"])]),("hi",[r(h=[A+b"\xff\xfe\xfd\xfc"])]),("two",[r(h=[A+b"Rum Skim"])]),
 ("near",[r(h=[A+b"Rim"])]),("near2",[r(h=[A+b"Chocolats"])]),("near3",[r(h=[A+b"chocolate"])]),("near4",[r(h=[A+b"Half-and+half"])]),("all",[r(h=[A+b", ".join(m.encode() for m in "Cream Half-and-half Whole-milk Part-Skim Skim Non-Dairy Vanilla Almond Raspberry Chocolate Whisky Rum Kahlua Aquavit".split())])]),
 ("thirty",[r(h=[A+b",".join([b"Rum;q=0.%d"%(i%10) for i in range(30)])])]),("post",[r(m=b"POST")]),("method-odd",[r(m=b"BREWX")]),("no-headers",[b"BREW /pot-1 HTTP/1.1\r\n\r\n"])]
for n,c in C:
    e,o=talk(c,.05)
    print(n,e,len(o),hashlib.md5(o).hexdigest()[:8],repr(o[-90:]))
