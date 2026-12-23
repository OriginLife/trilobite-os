#!/usr/bin/env python3
"""Boot Trilobite OS in QEMU and drive it: root shell, mouse, keyboard, screenshots.

QEMU keeps running between calls, so every command below is one short invocation.
State (sockets, disk, snapshot, screenshots) lives in $TRILO_VM, default /tmp/trilobite-vm.

  boot [--iso F] [--fresh] [--uefi | --secure-boot] [--usb] [--menu] [--mem MB]
                          start the VM and wait for the desktop; later boots of the same ISO
                          resume a snapshot in seconds (--fresh forces a cold boot)
                          --usb: as a USB stick instead of a DVD
                          --menu: return at once, so you can work the GRUB menu yourself
  wait-desktop [SECS]     block until the desktop is drawn
  boot-disk [--uefi | --secure-boot]   start the VM from its hard disk (after an install), no ISO
  sh [-t SECS] CMD        run CMD as root in the guest; prints output, exits with its status
  user CMD                same, as the desktop user inside the X session (DISPLAY, D-Bus set)
  push FILE...            copy host files to /tmp/ in the guest
  pull GUESTFILE HOSTFILE copy one file out of the guest
  ss [NAME]               screenshot -> $TRILO_VM/shots/NAME.png (prints the path)
  click X Y [left|right|middle] [--double]    move X Y    scroll X Y up|down [N]
  drag X1 Y1 X2 Y2        press at the first point, release at the second
  key COMBO...            e.g. key ret   key ctrl-alt-t   key super   (QEMU qcodes)
  type TEXT               type on a US keyboard
  windows                 list open windows (from the X server)
  wait-window TEXT [SECS] wait until a window title contains TEXT
  status | quit
"""
import argparse, base64, hashlib, json, os, re, shlex, shutil, socket, subprocess, sys, time

VM = os.environ.get("TRILO_VM", "/tmp/trilobite-vm")
P = lambda n: os.path.join(VM, n)
GUEST_USER = "user"
# Secure Boot firmware with Microsoft's keys, like a Windows PC
OVMF_SB = "/usr/share/OVMF/OVMF_CODE_4M.ms.fd", "/usr/share/OVMF/OVMF_VARS_4M.ms.fd"
OVMF_CODE, OVMF_VARS = "/usr/share/OVMF/OVMF_CODE_4M.fd", "/usr/share/OVMF/OVMF_VARS_4M.fd"


def die(m):
    print("error: " + m, file=sys.stderr)
    sys.exit(1)


def pid():
    try:
        p = int(open(P("pid")).read())
        return p if b"qemu" in open(f"/proc/{p}/cmdline", "rb").read() else None
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- QMP
class QMP:
    def __init__(self):
        if not pid():
            die("VM is not running (use: boot)")
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(300)
        self.s.connect(P("qmp"))
        self.f = self.s.makefile("rw")
        self.f.readline()
        self("qmp_capabilities")

    def __call__(self, cmd, **args):
        self.f.write(json.dumps({"execute": cmd, "arguments": args}) + "\n")
        self.f.flush()
        while True:
            line = self.f.readline()
            if not line:
                die("QEMU closed the control socket")
            r = json.loads(line)
            if "return" in r:
                return r["return"]
            if "error" in r:
                die(f"QMP {cmd}: {r['error']['desc']}")

    def hmp(self, line):
        out = self("human-monitor-command", **{"command-line": line})
        if "Error" in out:
            die(out.strip())
        return out

    def events(self, *ev):
        self("input-send-event", events=list(ev))


def png_size(path):
    with open(path, "rb") as f:
        h = f.read(24)
    return int.from_bytes(h[16:20], "big"), int.from_bytes(h[20:24], "big")


def shot(q, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    q("screendump", filename=path, format="png")
    return path


def move_events(q, x, y):
    w, h = png_size(shot(q, P("shots/.size.png")))
    if not (0 <= x < w and 0 <= y < h):
        die(f"{x},{y} is outside the {w}x{h} screen")
    # absolute axes run 0..32767; aim at the middle of the pixel
    return [{"type": "abs", "data": {"axis": a, "value": int((v + .5) * 32768 / n)}}
            for a, v, n in (("x", x, w), ("y", y, h))]


def btn(b, down):
    return {"type": "btn", "data": {"button": b, "down": down}}


def click(q, x, y, b="left", n=1):
    q.events(*move_events(q, x, y))
    time.sleep(.25)
    for _ in range(n):
        q.events(btn(b, True))
        time.sleep(.06)
        q.events(btn(b, False))
        time.sleep(.06)


ALIAS = {"super": "meta_l", "enter": "ret", "space": "spc", "del": "delete", "pageup": "pgup", "pagedown": "pgdn"}


def press(q, *codes):
    codes = [ALIAS.get(c, c) for c in codes]
    for c in codes:
        q.events({"type": "key", "data": {"down": True, "key": {"type": "qcode", "data": c}}})
        time.sleep(.03)
    for c in reversed(codes):
        q.events({"type": "key", "data": {"down": False, "key": {"type": "qcode", "data": c}}})
        time.sleep(.03)


PLAIN = {" ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal", "[": "bracket_left", "]": "bracket_right",
         ";": "semicolon", "'": "apostrophe", "`": "grave_accent", "\\": "backslash", ",": "comma", ".": "dot", "/": "slash"}
SHIFT = dict(zip('!@#$%^&*()_+{}:"~|<>?', "1234567890-=[];'`\\,./"))


def type_text(q, text):
    for ch in text:
        shift = ch in SHIFT or ch.isupper()
        base = SHIFT.get(ch, ch.lower())
        code = PLAIN.get(base, base)
        if len(code) == 1 and not (code.isascii() and code.isalnum()):
            die(f"can't type {ch!r} on a US keyboard")
        press(q, *(["shift"] if shift else []), code)


# ---------------------------------------------------------------- root shell
# The image is not modified. A tiny command loop is handed to the guest's systemd as an
# SMBIOS credential (systemd >= 256 turns systemd.extra-unit.* into a unit), and it listens
# on the second serial port. It works for the live ISO and for an installed disk alike.
AGENT = r"""
stty raw -echo
while read -r id secs b64; do
  echo "$b64" | base64 -d > /run/trilo-cmd.sh
  setsid timeout -k 5 "$secs" bash /run/trilo-cmd.sh > /run/trilo-out 2>&1 < /dev/null
  r=$?
  echo "BEGIN $id $r $(base64 -w0 /run/trilo-out) END"
done
"""


def smbios_args():
    b = lambda t: base64.b64encode(t.encode()).decode()
    unit = f"""[Unit]
Description=Trilobite test driver shell
[Service]
ExecStart=/bin/bash -c 'eval "$$(echo {b(AGENT)} | base64 -d)"'
StandardInput=tty-force
StandardOutput=tty
StandardError=null
TTYPath=/dev/ttyS1
KillMode=process
Restart=always
Environment=HOME=/root TERM=dumb LANG=C.UTF-8
"""
    out = []
    for name, text in (("systemd.extra-unit.trilo-shell.service", unit),
                       ("systemd.unit-dropin.multi-user.target", "[Unit]\nWants=trilo-shell.service\n")):
        out += ["-smbios", f"type=11,value=io.systemd.credential.binary:{name}={b(text)}"]
    return out


def sh(cmd, timeout=120, check=False):
    """Run cmd with bash as root in the guest. Returns (status, output); status None = no answer."""
    if not pid():
        die("VM is not running (use: boot)")
    tag = f"{time.time_ns():x}"
    buf, end = b"", time.time() + timeout + 10
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(P("shell"))
        s.sendall(f"{tag} {timeout} {base64.b64encode(cmd.encode()).decode()}\n".encode())
        pat = re.compile(rb"BEGIN %s (\d+) (\S*) ?END" % tag.encode())
        while time.time() < end:
            s.settimeout(max(.1, end - time.time()))
            try:
                d = s.recv(65536)
            except TimeoutError:
                break
            if not d:
                break
            buf += d
            m = pat.search(buf) if b"END" in buf[-len(d) - 4:] else None
            if m:
                st, out = int(m[1]), base64.b64decode(m[2]).decode(errors="replace")
                if check and st:
                    die(f"guest command failed ({st}): {cmd}\n{out}")
                return st, out
    if check:
        die(f"no answer from the guest shell within {timeout}s: {cmd}")
    return None, ""


def as_user(cmd):
    """Wrap cmd so that it runs as the desktop user, with the session's own environment."""
    inner = base64.b64encode(cmd.encode()).decode()
    return f"""p=$(pgrep -o -x xfce4-session) || {{ echo 'no desktop session is running'; exit 1; }}
u=$(stat -c %U /proc/$p); mapfile -d '' -t e < /proc/$p/environ
cd "$(getent passwd $u | cut -d: -f6)"
exec runuser -u $u -- env -i "${{e[@]}}" bash -c "$(echo {inner} | base64 -d)" """


# no xdotool/wmctrl/xprop in the image, so ask the X server through libX11
WINDOWS = r"""
import ctypes as c
X=c.CDLL("libX11.so.6"); L=c.c_ulong
X.XOpenDisplay.restype=c.c_void_p; X.XDefaultRootWindow.restype=L; X.XInternAtom.restype=L
X.XOpenDisplay.argtypes=[c.c_char_p]; X.XDefaultRootWindow.argtypes=[c.c_void_p]
X.XInternAtom.argtypes=[c.c_void_p,c.c_char_p,c.c_int]
d=X.XOpenDisplay(None); root=X.XDefaultRootWindow(d)
EH=c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)(lambda *a:0); X.XSetErrorHandler(EH)
def prop(w,n):
    t,f,k,a,p=L(),c.c_int(),L(),L(),c.c_void_p()
    if X.XGetWindowProperty(c.c_void_p(d),L(w),L(X.XInternAtom(d,n,0)),c.c_long(0),c.c_long(4096),0,L(0),c.byref(t),c.byref(f),c.byref(k),c.byref(a),c.byref(p)) or not p.value: return None
    return list(c.cast(p,c.POINTER(L))[:k.value]) if f.value==32 else c.string_at(p,k.value)
act=(prop(root,b"_NET_ACTIVE_WINDOW") or [0])[0]
for w in prop(root,b"_NET_CLIENT_LIST_STACKING") or []:
    r=L(); g=[c.c_int(),c.c_int()]+[c.c_uint() for _ in range(4)]; x,y=c.c_int(),c.c_int(); ch=L()
    if not X.XGetGeometry(c.c_void_p(d),L(w),c.byref(r),*[c.byref(i) for i in g]): continue
    X.XTranslateCoordinates(c.c_void_p(d),L(w),L(root),0,0,c.byref(x),c.byref(y),c.byref(ch))
    n=prop(w,b"_NET_WM_NAME") or prop(w,b"WM_NAME") or b"?"; k=(prop(w,b"WM_CLASS") or b"?").split(b"\0")[0]
    print(f"{g[2].value}x{g[3].value}+{x.value}+{y.value}\t{k.decode()}\t{n.decode(errors='replace')}{'  *active*' if w==act else ''}")
"""


def windows():
    return sh(as_user("python3 - <<'PYEOF'\n" + WINDOWS + "\nPYEOF"), 60)


# ---------------------------------------------------------------- file copy, over QEMU's user network
def transfer(files=(), pull=None):
    import http.server, threading
    done = {}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_GET(self):
            f = files[int(self.path[1:])]
            self.send_response(200)
            self.send_header("Content-Length", str(os.path.getsize(f)))
            self.end_headers()
            with open(f, "rb") as h:
                shutil.copyfileobj(h, self.wfile)

        def do_PUT(self):
            n = int(self.headers["Content-Length"])
            with open(pull[1], "wb") as h:
                while n:
                    b = self.rfile.read(min(n, 1 << 20))
                    if not b:
                        break
                    h.write(b)
                    n -= len(b)
            done["ok"] = n == 0
            self.send_response(200)
            self.end_headers()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://10.0.2.2:{srv.server_port}"
    if pull:
        sh(f"curl -fsS --noproxy '*' -H Expect: -T {shlex.quote(pull[0])} {url}/f", 600, check=True)
        if not done.get("ok"):
            die("copy was cut short")
        print(pull[1])
    for i, f in enumerate(files):
        dst = "/tmp/" + os.path.basename(f)
        sh(f"curl -fsS --noproxy '*' -o {shlex.quote(dst)} {url}/{i}", 600, check=True)
        print(dst)


# ---------------------------------------------------------------- start / stop
def qemu(args, uefi, iso=None, loadvm=False):
    kvm = os.access("/dev/kvm", os.W_OK)
    for n in ("qmp", "shell", "pid"):
        if os.path.exists(P(n)):
            os.unlink(P(n))
    c = ["qemu-system-x86_64", "-name", "trilobite", "-m", str(args.mem), "-smp", "4", "-daemonize", "-pidfile", P("pid"),
         "-machine", "q35,accel=" + ("kvm" if kvm else "tcg") + (",smm=on" if args.secure_boot else ""), "-cpu", "host" if kvm else "max",
         "-display", "none", "-vga", "std", "-device", "qemu-xhci", "-device", "usb-tablet",
         "-audiodev", "none,id=a", "-device", "intel-hda", "-device", "hda-duplex,audiodev=a",
         "-nic", "user,model=virtio-net-pci",
         "-qmp", f"unix:{P('qmp')},server=on,wait=off",
         "-serial", f"file:{P('serial.log')}", "-serial", f"unix:{P('shell')},server=on,wait=off",
         "-drive", f"file={P('disk.qcow2')},if=virtio,format=qcow2,cache=unsafe"] + smbios_args()
    if uefi:
        c += ["-drive", f"if=pflash,unit=0,format=raw,readonly=on,file={OVMF_SB[0] if args.secure_boot else OVMF_CODE}",
              "-drive", f"if=pflash,unit=1,format=qcow2,file={P('vars.qcow2')}"]
    if args.secure_boot:
        c += ["-global", "driver=cfi.pflash01,property=secure,value=on"]
    if iso and args.usb:
        c += ["-drive", f"if=none,id=stick,format=raw,readonly=on,file={iso}", "-device", "usb-storage,drive=stick,bootindex=0"]
    elif iso:
        c += ["-cdrom", iso, "-boot", "d"]
    if loadvm:
        c += ["-loadvm", "desktop"]
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode:
        die("QEMU did not start:\n" + r.stderr)


def painted(q):
    """(hash, True if there is a picture above the panel). The desktop window exists for a while before
    the wallpaper is drawn, and an all-black screen is just as 'stable' as a finished one."""
    q("screendump", filename=P("shots/.wait.ppm"))
    data = open(P("shots/.wait.ppm"), "rb").read()
    px = data[-(len(data) // 2):-(len(data) // 8)]
    return hashlib.sha1(data).hexdigest(), len({px[i:i + 3] for i in range(0, len(px) - 3, 3 * 997)}) > 20


def wait_desktop(limit):
    """Up = panel and desktop run, the wallpaper is drawn, and three looks 3 s apart are identical."""
    t0, last, same, q = time.time(), None, 0, None
    while time.time() - t0 < limit:
        if not pid():
            die("QEMU exited while booting")
        st, _ = sh("pgrep -x xfdesktop && pgrep -x xfce4-panel", 15)
        if st == 0:
            q = q or QMP()
            h, ok = painted(q)
            same = same + 1 if ok and h == last else 0
            last = h
            if same == 2:
                return round(time.time() - t0)
        time.sleep(3)
    die(f"no finished desktop after {limit}s, see {shot(QMP(), P('shots/boot.png'))}")


def fresh_disk(uefi, secure=False):
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", P("disk.qcow2"), "12G"], check=True)
    if uefi:
        subprocess.run(["qemu-img", "convert", "-O", "qcow2", OVMF_SB[1] if secure else OVMF_VARS, P("vars.qcow2")], check=True)


def cmd_boot(a):
    if pid():
        die("VM is already running (use: quit)")
    if not a.iso or not os.path.isfile(a.iso):
        die("no ISO: pass --iso FILE or set TRILO_ISO")
    iso = os.path.realpath(a.iso)
    os.makedirs(P("shots"), exist_ok=True)
    st = os.stat(iso)
    key = json.dumps([iso, st.st_size, st.st_mtime_ns, a.uefi, a.secure_boot, a.usb, a.mem])
    snap = P("snapshot.json")
    if not a.fresh and not a.menu and os.path.exists(snap) and open(snap).read() == key:
        qemu(a, a.uefi, iso, loadvm=True)
        sh("date -s @%d >/dev/null" % time.time(), 60, check=True)
        print("desktop is up (resumed from the snapshot)")
        return
    if os.path.exists(snap):
        os.unlink(snap)
    fresh_disk(a.uefi, a.secure_boot)
    qemu(a, a.uefi, iso)
    if a.menu:
        print("started; the GRUB menu shows for 10 s. Use ss and key, then wait-desktop")
        return
    print(f"desktop is up after {wait_desktop(a.limit)} s")
    QMP().hmp("savevm desktop")
    open(snap, "w").write(key)


def cmd_boot_disk(a):
    if pid():
        die("VM is already running (use: quit)")
    if not os.path.exists(P("disk.qcow2")):
        die("no disk yet: boot the ISO and install first")
    if os.path.exists(P("snapshot.json")):
        os.unlink(P("snapshot.json"))   # the snapshot no longer matches the disk
    qemu(a, a.uefi)
    print("started from disk; it stops at the login screen (user/password chosen at install)")


def cmd_quit():
    p = pid()
    if not p:
        print("not running")
        return
    QMP()("quit")
    for _ in range(100):
        if not pid():
            break
        time.sleep(.1)
    print("stopped")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="c", required=True, metavar="COMMAND")
    for n in ("boot", "boot-disk"):
        p = sp.add_parser(n)
        p.add_argument("--uefi", action="store_true")
        p.add_argument("--secure-boot", action="store_true")
        p.add_argument("--mem", type=int, default=3072)
        if n == "boot":
            p.add_argument("--iso", default=os.environ.get("TRILO_ISO"))
            p.add_argument("--fresh", action="store_true")
            p.add_argument("--usb", action="store_true")
            p.add_argument("--menu", action="store_true")
            p.add_argument("--limit", type=int, default=560)
    p = sp.add_parser("wait-desktop"); p.add_argument("limit", type=int, nargs="?", default=560)
    for n in ("sh", "user"):
        p = sp.add_parser(n); p.add_argument("-t", type=int, default=120); p.add_argument("cmd", nargs=argparse.REMAINDER)
    p = sp.add_parser("push"); p.add_argument("files", nargs="+")
    p = sp.add_parser("pull"); p.add_argument("src"); p.add_argument("dst")
    p = sp.add_parser("ss"); p.add_argument("name", nargs="?", default="screen")
    p = sp.add_parser("click"); p.add_argument("x", type=int); p.add_argument("y", type=int)
    p.add_argument("button", nargs="?", default="left", choices=["left", "right", "middle"]); p.add_argument("--double", action="store_true")
    p = sp.add_parser("move"); p.add_argument("x", type=int); p.add_argument("y", type=int)
    p = sp.add_parser("scroll"); p.add_argument("x", type=int); p.add_argument("y", type=int)
    p.add_argument("dir", choices=["up", "down"]); p.add_argument("n", type=int, nargs="?", default=3)
    p = sp.add_parser("drag"); [p.add_argument(k, type=int) for k in ("x1", "y1", "x2", "y2")]
    p = sp.add_parser("key"); p.add_argument("combo", nargs="+")
    p = sp.add_parser("type"); p.add_argument("text")
    p = sp.add_parser("wait-window"); p.add_argument("text"); p.add_argument("limit", type=int, nargs="?", default=120)
    for n in ("windows", "status", "quit"):
        sp.add_parser(n)
    a = ap.parse_args()
    if getattr(a, "secure_boot", False):
        a.uefi = True

    if a.c == "boot": cmd_boot(a)
    elif a.c == "boot-disk": cmd_boot_disk(a)
    elif a.c == "wait-desktop": print(f"desktop is up after {wait_desktop(a.limit)} s")
    elif a.c in ("sh", "user"):
        cmd = " ".join(a.cmd)
        st, out = sh(as_user(cmd) if a.c == "user" else cmd, a.t)
        sys.stdout.write(out)
        if st is None:
            die("no answer from the guest shell")
        sys.exit(st)
    elif a.c == "push": transfer(files=a.files)
    elif a.c == "pull": transfer(pull=(a.src, a.dst))
    elif a.c == "ss": print(shot(QMP(), P(f"shots/{a.name}.png")))
    elif a.c == "click": click(QMP(), a.x, a.y, a.button, 2 if a.double else 1)
    elif a.c == "move":
        q = QMP(); q.events(*move_events(q, a.x, a.y))
    elif a.c == "scroll":
        q = QMP(); q.events(*move_events(q, a.x, a.y)); time.sleep(.2)
        for _ in range(a.n):
            q.events(btn("wheel-" + a.dir, True)); q.events(btn("wheel-" + a.dir, False)); time.sleep(.1)
    elif a.c == "drag":
        q = QMP(); q.events(*move_events(q, a.x1, a.y1)); time.sleep(.3); q.events(btn("left", True))
        for i in range(1, 11):
            time.sleep(.1)
            q.events(*move_events(q, a.x1 + (a.x2 - a.x1) * i // 10, a.y1 + (a.y2 - a.y1) * i // 10))
        time.sleep(.2); q.events(btn("left", False))
    elif a.c == "key":
        q = QMP()
        for k in a.combo:
            press(q, *k.split("-")); time.sleep(.1)
    elif a.c == "type": type_text(QMP(), a.text)
    elif a.c == "windows":
        st, out = windows(); sys.stdout.write(out); sys.exit(st or 0)
    elif a.c == "wait-window":
        end = time.time() + a.limit
        while time.time() < end:
            for l in windows()[1].splitlines():
                if a.text.lower() in l.split("\t")[-1].lower():
                    print(l); return
            time.sleep(1)
        die(f"no window titled {a.text!r} after {a.limit}s")
    elif a.c == "status": print(f"running, pid {pid()}" if pid() else "not running")
    elif a.c == "quit": cmd_quit()


if __name__ == "__main__":
    main()
