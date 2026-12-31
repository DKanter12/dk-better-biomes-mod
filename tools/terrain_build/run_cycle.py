#!/usr/bin/env python3
"""Волна 12: полный тест-цикл терраина.

Шаги: level-seed -> rm run/world -> gradlew runServer (фон, лог) -> ждём 'Done (' ->
hold 60s (автосейв спавна) -> rcon forceload add ±320 (генерация горной области) ->
hold N сек -> rcon save-all + stop -> ждём выхода -> world_scan.py + terrain_profile.py.

Запуск: python tools/terrain_build/run_cycle.py <seed> <tag> [hold_sec]
Логи/png: tools/terrain_build/{server_<tag>.log, scan_<tag>.log, profile_<tag>.png, metrics_<tag>.txt}
"""
import os
import re
import shutil
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUN = os.path.join(BASE, "run")
TOOLS = os.path.join(BASE, "tools", "terrain_build")
RCON = os.path.join(BASE, "tools", "rcon_cmd.py")

FATAL = ("Failed to start", "IllegalArgumentException", "Couldn't find registry",
         "Mod resolution failed", "A crash report has been saved", "BUILD FAILED",
         "Failed to load datapacks", "can't proceed with server load",
         "Failed to load registries", "No key ", "Mixin apply failed",
         "Encountered an unexpected exception")


def set_seed(seed):
    p = os.path.join(RUN, "server.properties")
    txt = open(p, encoding="utf-8").read()
    if re.search(r"^level-seed=.*$", txt, re.M):
        txt = re.sub(r"^level-seed=.*$", "level-seed=%s" % seed, txt, flags=re.M)
    else:
        txt += "\nlevel-seed=%s\n" % seed
    open(p, "w", encoding="utf-8").write(txt)
    print("level-seed ->", seed)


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


def rcon(cmd, timeout=20):
    try:
        r = subprocess.run([sys.executable, RCON, cmd], capture_output=True,
                           text=True, timeout=timeout, cwd=BASE)
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return "<rcon timeout>"


def run_server(logpath):
    with open(logpath, "w", encoding="utf-8", errors="replace") as log:
        p = subprocess.Popen(
            [os.path.join(BASE, "gradlew.bat"), "runServer", "--console=plain"],
            cwd=BASE, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    return p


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


def forceload_tiles(half_blocks):
    """forceload ограничен 256 чанками (16x16) на команду — тайлим область.

    half_blocks: половина стороны квадрата вокруг спавна (в блоках).
    Возвращает список команд (блоки выровнены по 256-блочным тайлам).
    """
    tile = 256  # 16 чанков = 256 блоков = 256 чанков (лимит)
    n = (half_blocks + tile - 1) // tile
    cmds = []
    for tx in range(-n, n):
        for tz in range(-n, n):
            x0, z0 = tx * tile, tz * tile
            cmds.append("forceload add %d %d %d %d" % (x0, z0, x0 + tile - 1, z0 + tile - 1))
    return cmds


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    seed, tag = sys.argv[1], sys.argv[2]
    hold = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    half = int(sys.argv[4]) if len(sys.argv) > 4 else 384

    os.makedirs(TOOLS, exist_ok=True)
    logpath = os.path.join(TOOLS, "server_%s.log" % tag)

    kill_stale_java()
    set_seed(seed)
    wipe_world()
    print("starting server... (log %s)" % logpath)
    proc = run_server(logpath)
    st = wait_done(logpath, proc)
    print("server status:", st)
    if st != "done":
        txt = open(logpath, encoding="utf-8", errors="replace").read()
        print(txt[-4000:])
        return 1

    print("hold 60s (spawn autosave)...")
    time.sleep(60)

    tiles = forceload_tiles(half)
    print("forceload %d tiles (%d chunks, half=%d blocks)..." % (len(tiles), len(tiles) * 256, half))
    for c in tiles:
        out = rcon(c, timeout=30)
        if "Too many" in out or "error" in out.lower():
            print("  !!", c, "->", out[:120])
    print("generation hold %ds..." % hold)
    time.sleep(hold)

    print("save-all + stop")
    rcon("save-all flush", timeout=120)
    out = rcon("stop", timeout=30)
    print("  stop:", out[:120])
    t0 = time.time()
    while time.time() - t0 < 180 and proc.poll() is None:
        time.sleep(3)
    if proc.poll() is None:
        print("server did not exit, killing")
        proc.kill()
        time.sleep(5)
    kill_stale_java()
    print("server stopped")

    # СНАПШОТ мира сразу после стопа: параллельные агенты могут перезатереть
    # run/world в любой момент — все анализы идут по immutable-копии.
    snap = os.path.join(TOOLS, "world_%s" % tag)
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

    # ---------------------------------------------------------- анализы
    do_scan = (sys.argv[5] if len(sys.argv) > 5 else "1") != "0"
    if do_scan:
        scan_log = os.path.join(TOOLS, "scan_%s.log" % tag)
        with open(scan_log, "w", encoding="utf-8", errors="replace") as f:
            r = subprocess.run([sys.executable, "-u", os.path.join(BASE, "tools", "world_scan.py"),
                                "96", os.path.join(TOOLS, "world_%s.png" % tag), snap],
                               stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
        print("world_scan rc=%d -> %s" % (r.returncode, scan_log))

    metrics = os.path.join(TOOLS, "metrics_%s.txt" % tag)
    prof_args = [sys.executable, "-u", os.path.join(BASE, "tools", "terrain_profile.py"),
                 os.path.join(TOOLS, "profile_%s.png" % tag), snap]
    if len(sys.argv) > 7:  # фиксированный центр профиля (для сравнимости before/after)
        prof_args += ["256", "3", sys.argv[6], sys.argv[7]]
    with open(metrics, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run(prof_args, stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
    print("terrain_profile rc=%d -> %s" % (r.returncode, metrics))
    print(open(metrics, encoding="utf-8", errors="replace").read())
    return 0


if __name__ == "__main__":
    sys.exit(main())
