#!/bin/bash
# usage: shot.sh ISO OUT.png [wait] [extra qemu args]
set -e
ISO=$1; OUT=$2; WAIT=${3:-25}; shift 3 || true
S=/tmp/tbqmp.$$.sock
nice -n 10 qemu-system-x86_64 -m 256 -cdrom "$ISO" -display none -vga std -qmp unix:$S,server,nowait -no-reboot "$@" &
QP=$!
sleep "$WAIT"
python3 - "$S" "$OUT" <<'PY'
import socket, json, sys, time
s=socket.socket(socket.AF_UNIX); s.connect(sys.argv[1]); f=s.makefile('rw')
def cmd(c, **a):
    f.write(json.dumps({"execute":c, "arguments":a} if a else {"execute":c})+"\n"); f.flush()
    while True:
        r=json.loads(f.readline())
        if "return" in r or "error" in r: return r
f.readline(); print(cmd("qmp_capabilities"))
print(cmd("screendump", filename=sys.argv[2]+".ppm"))
PY
kill $QP || true
convert "$OUT.ppm" "$OUT" && rm -f "$OUT.ppm"
