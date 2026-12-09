import glob
import os


def sockets(path, proto):
    out = []
    try:
        lines = open(path).read().splitlines()[1:]
    except OSError:
        return out
    for line in lines:
        p = line.split()
        if len(p) < 10:
            continue
        local = p[1]
        state = p[3]
        inode = p[9]
        try:
            port = int(local.split(":")[1], 16)
        except ValueError:
            continue
        if proto == "tcp" and state != "0A":
            continue
        out.append((proto, port, inode))
    return out


socks = []
for path, proto in (
    ("/proc/net/tcp", "tcp"),
    ("/proc/net/tcp6", "tcp"),
    ("/proc/net/udp", "udp"),
    ("/proc/net/udp6", "udp"),
):
    socks.extend(sockets(path, proto))

inode_map = {}
for fd in glob.glob("/proc/[0-9]*/fd/*"):
    try:
        target = os.readlink(fd)
    except OSError:
        continue
    if target.startswith("socket:["):
        ino = target[8:-1]
        pid = fd.split("/")[2]
        inode_map.setdefault(ino, set()).add(pid)

for proto, port, ino in sorted(set(socks)):
    pids = inode_map.get(ino, set())
    names = []
    for pid in pids:
        try:
            cmd = open("/proc/%s/cmdline" % pid, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace").strip()
        except OSError:
            cmd = "?"
        names.append("%s:%s" % (pid, cmd[:140]))
    print("%-4s %-6d %s" % (proto, port, ", ".join(names) if names else "-"))
