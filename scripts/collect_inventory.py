import os
import sys
import json
import stat

MODE = os.environ.get("MODE", "apps")

CODE_EXTS = {
    ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx",
    ".html", ".htm", ".css", ".scss", ".less",
    ".json", ".qml", ".xml", ".svg", ".service",
    ".sh", ".py", ".lua", ".conf", ".ini", ".properties",
}
ASSET_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico",
    ".mp4", ".webm", ".mkv", ".mov", ".mp3", ".wav", ".ogg",
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    ".bin", ".dat", ".pak", ".zip", ".gz", ".xz", ".so",
}


def safe_stat(path):
    try:
        return os.stat(path)
    except OSError:
        return None


def app_summary(base, folder):
    path = os.path.join(base, folder)
    st = safe_stat(path)
    if not st or not stat.S_ISDIR(st.st_mode):
        return None
    info = {}
    for name in ("appinfo.json", "package.json", "services.json"):
        p = os.path.join(path, name)
        if os.path.isfile(p):
            try:
                with open(p, "r", encoding="utf-8", errors="replace") as f:
                    info[name] = json.load(f)
            except Exception as exc:
                info[name] = {"_error": str(exc)}
    total = code = assets = files = 0
    ext_bytes = {}
    entries = []
    try:
        entries = sorted(os.listdir(path))[:40]
    except OSError:
        pass
    for dp, dns, fns in os.walk(path):
        for fn in fns:
            p = os.path.join(dp, fn)
            s = safe_stat(p)
            if not s or not stat.S_ISREG(s.st_mode):
                continue
            size = s.st_size
            total += size
            files += 1
            ext = os.path.splitext(fn)[1].lower()
            ext_bytes[ext] = ext_bytes.get(ext, 0) + size
            if ext in CODE_EXTS:
                code += size
            elif ext in ASSET_EXTS:
                assets += size
    appinfo = info.get("appinfo.json", {}) or {}
    package = info.get("package.json", {}) or {}
    return {
        "base": base,
        "folder": folder,
        "id": appinfo.get("id") or package.get("name"),
        "version": appinfo.get("version") or package.get("version"),
        "type": appinfo.get("type"),
        "title": appinfo.get("title"),
        "vendor": appinfo.get("vendor"),
        "main": appinfo.get("main"),
        "icon": appinfo.get("icon"),
        "total_bytes": total,
        "code_bytes": code,
        "asset_bytes": assets,
        "file_count": files,
        "entries": entries,
        "ext_bytes": dict(sorted(ext_bytes.items(), key=lambda kv: -kv[1])[:30]),
        "appinfo": appinfo,
        "package": package,
        "services": info.get("services.json"),
    }


def apps():
    roots = [
        "/usr/palm/applications",
        "/media/developer/apps/usr/palm/applications",
    ]
    out = []
    for base in roots:
        if not os.path.isdir(base):
            continue
        for folder in sorted(os.listdir(base)):
            rec = app_summary(base, folder)
            if rec:
                out.append(rec)
    print(json.dumps({"mode": "apps", "apps": out}, ensure_ascii=False))


def services():
    roots = [
        "/usr/palm/services",
        "/media/developer/apps/usr/palm/services",
    ]
    out = []
    for base in roots:
        if not os.path.isdir(base):
            continue
        for folder in sorted(os.listdir(base)):
            path = os.path.join(base, folder)
            st = safe_stat(path)
            if not st or not stat.S_ISDIR(st.st_mode):
                continue
            info = {}
            for name in ("package.json", "services.json"):
                p = os.path.join(path, name)
                if os.path.isfile(p):
                    try:
                        with open(p, "r", encoding="utf-8", errors="replace") as f:
                            info[name] = json.load(f)
                    except Exception as exc:
                        info[name] = {"_error": str(exc)}
            total = files = 0
            for dp, dns, fns in os.walk(path):
                for fn in fns:
                    p = os.path.join(dp, fn)
                    s = safe_stat(p)
                    if s and stat.S_ISREG(s.st_mode):
                        total += s.st_size
                        files += 1
            out.append({
                "base": base,
                "folder": folder,
                "total_bytes": total,
                "file_count": files,
                "package": info.get("package.json"),
                "services": info.get("services.json"),
            })
    print(json.dumps({"mode": "services", "services": out}, ensure_ascii=False))


MACHINES = {
    0: "none", 3: "x86", 8: "MIPS", 20: "PowerPC", 21: "PowerPC64",
    40: "ARM", 62: "x86-64", 183: "AArch64", 243: "RISC-V",
}


def binaries():
    roots = ["/usr/bin", "/usr/sbin", "/usr/lib", "/lib", "/usr/libexec", "/sbin", "/bin"]
    records = []
    summary = {"roots": roots, "files": 0, "elf": 0, "non_elf": 0, "bytes": 0,
               "by_machine": {}, "by_type": {}, "root_totals": {}}
    for base in roots:
        if not os.path.isdir(base):
            continue
        rt = {"files": 0, "elf": 0, "bytes": 0}
        for dp, dns, fns in os.walk(base):
            for fn in fns:
                p = os.path.join(dp, fn)
                s = safe_stat(p)
                if not s or not stat.S_ISREG(s.st_mode):
                    continue
                size = s.st_size
                summary["files"] += 1
                summary["bytes"] += size
                rt["files"] += 1
                rt["bytes"] += size
                try:
                    with open(p, "rb") as f:
                        hdr = f.read(20)
                except OSError:
                    continue
                if len(hdr) >= 20 and hdr[:4] == b"\x7fELF":
                    summary["elf"] += 1
                    rt["elf"] += 1
                    cls = "ELF64" if hdr[4] == 2 else "ELF32" if hdr[4] == 1 else "?"
                    endian = "LE" if hdr[5] == 1 else "BE" if hdr[5] == 2 else "?"
                    try:
                        e_type = int.from_bytes(hdr[16:18], "little" if endian == "LE" else "big")
                        e_machine = int.from_bytes(hdr[18:20], "little" if endian == "LE" else "big")
                    except Exception:
                        e_type = e_machine = -1
                    mname = MACHINES.get(e_machine, str(e_machine))
                    summary["by_machine"][mname] = summary["by_machine"].get(mname, 0) + 1
                    tname = {1: "rel", 2: "exec", 3: "dyn", 4: "core"}.get(e_type, str(e_type))
                    summary["by_type"][tname] = summary["by_type"].get(tname, 0) + 1
                    records.append({
                        "path": p, "size": size, "mode": oct(s.st_mode & 0o7777),
                        "class": cls, "endian": endian, "type": tname,
                        "machine": mname, "bytes": size,
                    })
                else:
                    summary["non_elf"] += 1
        summary["root_totals"][base] = rt
    print(json.dumps({"mode": "binaries", "summary": summary, "files": records},
                     ensure_ascii=False))


if MODE == "apps":
    apps()
elif MODE == "services":
    services()
elif MODE == "binaries":
    binaries()
else:
    raise SystemExit("unknown MODE")
