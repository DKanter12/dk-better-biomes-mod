#!/usr/bin/env python3
"""Волна 13: тест-цикл для собственных горных биомов.

Шаги: wipe run/world -> gradlew runServer (фон) -> Done -> hold 60s ->
rcon /locate biome betterbiomes:{green,rocky,snowy,volcanic}_mountains
(при «не найдено» — поиск кольцом через /execute positioned) ->
forceload: квадрат ±512 у спавна + ±256 вокруг каждой найденной точки ->
hold -> save-all flush + stop -> снапшот regions -> world_scan + w12_check +
terrain_profile (центр — locate-точка rocky/snowy).

Запуск: python tools/w13_cycle.py <tag> [hold_sec] [half_blocks]
Артефакты: tools/w13_{server,scan,check,profile_<tag>}.{log,txt,png}, tools/w13_world_<tag>/
"""
import os
import re
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(BASE, "run")
TOOLS = os.path.join(BASE, "tools")
sys.path.insert(0, TOOLS)
import w13_rcon  # noqa: E402  — клиент с длинным recv-таймаутом (locate редких биомов 4-10с)

OUR_BIOMES = ["green_mountains", "rocky_mountains", "snowy_mountains",
              "volcanic_mountains"]

FATAL = ("Failed to start", "IllegalArgumentException", "Couldn't find registry",
         "Mod resolution failed", "A crash report has been saved", "BUILD FAILED",
         "Failed to load datapacks", "can't proceed with server load",
         "Failed to load registries", "No key ", "Mixin apply failed",
         "Encountered an unexpected exception")
# НЕ включать "Failed to parse": безобидный WARN "Failed to parse level-type"
# печатается при каждом старте dev-сервера.


def wipe_world():
    w = os.path.join(RUN, "world")
    if os.path.isdir(w):
        shutil.rmtree(w, ignore_errors=True)
    print("run/world wiped")


def kill_stale_java():
    subprocess.run(
        'powershell -Command "Get-CimInstance Win32_Process -Filter \\"Name=\'java.exe\'\\" '
        '| Where-Object { $_.CommandLine -match \'devlaunchinjector|GradleDaemon\' } '
        '| ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"',
        shell=True, capture_output=True)


def rcon(cmd, timeout=90):
    try:
        return w13_rcon.send("127.0.0.1", 25575, "scanpass123", cmd, timeout).strip()
    except OSError as e:
        return "<rcon error: %s>" % e


RAWLOG = None


def log_raw(what, out):
    if RAWLOG:
        RAWLOG.write("### %s -> %r\n" % (what, out))
        RAWLOG.flush()


def run_server(logpath):
    log = open(logpath, "w", encoding="utf-8", errors="replace")
    return subprocess.Popen(
        [os.path.join(BASE, "gradlew.bat"), "runServer", "--console=plain"],
        cwd=BASE, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL), log


def wait_done(logpath, proc, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc.poll() is not None:
            return "exit:%d" % proc.returncode
        try:
            txt = open(logpath, encoding="utf-8", errors="replace").read()
        except OSError:
            txt = ""
        if "Done (" in txt:
            return "done"
        for m in FATAL:
            if m in txt:
                return "fatal:" + m
        time.sleep(4)
    return "timeout"


def locate_once(cmd, tries=2, pause=8):
    """locate с ретраями: длинный recv-таймаут ловит медленные ответы; ретрай —
    на случай очереди команд на занятом сервер-треде."""
    out = ""
    for k in range(tries):
        out = rcon(cmd, timeout=150)
        log_raw(cmd, out)
        if out and not out.startswith("<rcon"):
            return out
        time.sleep(pause)
    return out


def parse_locate(out):
    m = re.search(r"\[(-?\d+),\s*(-?\d+),\s*(-?\d+)\]", out)
    return (int(m.group(1)), int(m.group(3))) if m else None


def locate_biome(biome):
    """/locate biome из спавна; если не найден — кольцо поиска до 12000 блоков."""
    out = locate_once("locate biome betterbiomes:%s" % biome)
    pt = parse_locate(out)
    if pt:
        return pt, out
    ring = [(-4000, 0), (4000, 0), (0, -4000), (0, 4000), (-8000, -8000),
            (8000, 8000), (-8000, 8000), (8000, -8000), (0, -12000), (0, 12000)]
    for (x, z) in ring:
        out = locate_once("execute positioned %d 120 %d run locate biome betterbiomes:%s"
                          % (x, z, biome), tries=1, pause=5)
        pt = parse_locate(out)
        if pt:
            return pt, out
        if "Could not find" in out:
            continue  # честный отрицательный ответ — следующая точка
    return None, out


def forceload_tiles_around(cx, cz, half=256):
    tile = 256
    x0 = (cx - half) // tile * tile
    x1 = (cx + half) // tile * tile
    z0 = (cz - half) // tile * tile
    z1 = (cz + half) // tile * tile
    cmds = []
    for tx in range(x0, x1 + tile, tile):
        for tz in range(z0, z1 + tile, tile):
            cmds.append("forceload add %d %d %d %d" % (tx, tz, tx + tile - 1, tz + tile - 1))
    return cmds


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "iter1"
    hold = int(sys.argv[2]) if len(sys.argv) > 2 else 360
    half = int(sys.argv[3]) if len(sys.argv) > 3 else 512

    logpath = os.path.join(TOOLS, "w13_server_%s.log" % tag)
    kill_stale_java()
    wipe_world()
    print("starting server... (log %s)" % logpath)
    proc, logf = run_server(logpath)
    st = wait_done(logpath, proc)
    print("server status:", st)
    if st != "done":
        txt = open(logpath, encoding="utf-8", errors="replace").read()
        print(txt[-4000:])
        return 1

    print("hold 120s (spawn gen settles, server idle for rcon)...")
    time.sleep(120)

    global RAWLOG
    RAWLOG = open(os.path.join(TOOLS, "w13_rcon_%s.log" % tag), "w",
                  encoding="utf-8", errors="replace")

    # /locate biome x4
    located = {}
    for b in OUR_BIOMES:
        pt, out = locate_biome(b)
        located[b] = pt
        print("locate %-20s -> %s   (%s)" % (b, pt, out[:110].replace("\n", " ")),
              flush=True)

    # forceload: спавн-квадрат + точки locate
    cmds = forceload_tiles_around(0, 0, half)
    for b, pt in located.items():
        if pt:
            cmds += forceload_tiles_around(pt[0], pt[1], 256)
    print("forceload %d tiles..." % len(cmds))
    for c in cmds:
        out = rcon(c, timeout=30)
        if "Too many" in out or "error" in out.lower():
            print("  !!", c, "->", out[:120])
    print("generation hold %ds..." % hold)
    time.sleep(hold)

    print("save-all + stop")
    rcon("save-all flush", timeout=180)
    out = rcon("stop", timeout=30)
    print("  stop:", out[:120])
    t0 = time.time()
    while time.time() - t0 < 180 and proc.poll() is None:
        time.sleep(3)
    if proc.poll() is None:
        print("server did not exit, killing")
        proc.kill()
        time.sleep(5)
    logf.close()
    kill_stale_java()
    print("server stopped")

    # снапшот
    snap = os.path.join(TOOLS, "w13_world_%s" % tag)
    if os.path.isdir(snap):
        shutil.rmtree(snap, ignore_errors=True)
    os.makedirs(os.path.join(snap, "region"))
    shutil.copy2(os.path.join(RUN, "world", "level.dat"), os.path.join(snap, "level.dat"))
    nreg = 0
    for f in os.listdir(os.path.join(RUN, "world", "region")):
        if f.endswith(".mca") and os.path.getsize(os.path.join(RUN, "world", "region", f)) > 8192:
            shutil.copy2(os.path.join(RUN, "world", "region", f),
                         os.path.join(snap, "region", f))
            nreg += 1
    print("snapshot -> %s (%d regions)" % (snap, nreg))

    with open(os.path.join(TOOLS, "w13_locate_%s.txt" % tag), "w", encoding="utf-8") as f:
        for b, pt in located.items():
            f.write("%s %s\n" % (b, pt))

    # world_scan
    scan_log = os.path.join(TOOLS, "w13_scan_%s.log" % tag)
    with open(scan_log, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run([sys.executable, "-u", os.path.join(TOOLS, "world_scan.py"),
                            "96", os.path.join(TOOLS, "w13_world_%s.png" % tag), snap],
                           stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
    print("world_scan rc=%d -> %s" % (r.returncode, scan_log))

    # w12_check (водопады/вулканы, детектор расширен нашими биомами)
    check_log = os.path.join(TOOLS, "w13_check_%s.log" % tag)
    with open(check_log, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run([sys.executable, "-u", os.path.join(TOOLS, "w12_check.py"), snap],
                           stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
    print("w12_check rc=%d -> %s" % (r.returncode, check_log))

    # terrain_profile — центр в нашем биоме (rocky, fallback snowy)
    center = located.get("rocky_mountains") or located.get("snowy_mountains")
    prof_args = [sys.executable, "-u", os.path.join(TOOLS, "terrain_profile.py"),
                 os.path.join(TOOLS, "w13_guide_profile.png"), snap, "256", "3"]
    if center:
        prof_args += [str(center[0]), str(center[1])]
    metrics = os.path.join(TOOLS, "w13_profile_%s.txt" % tag)
    with open(metrics, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run(prof_args, stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
    print("terrain_profile rc=%d -> %s" % (r.returncode, metrics))
    return 0


if __name__ == "__main__":
    sys.exit(main())
