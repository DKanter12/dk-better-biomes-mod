#!/usr/bin/env python3
"""Волна 13: доп. прогон БЕЗ wipe run/world — расширение rocky-окна.

Сервер поднимается на готовом мире (final), /locate biome rocky_mountains из
3 дальних позиций, forceload ±640 вокруг двух найденных массивов, hold,
save-all+stop. Затем w13_falls по run/world.

Запуск: python tools/w13_rockyrun.py [hold]
"""
import os
import re
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(BASE, "run")
TOOLS = os.path.join(BASE, "tools")
sys.path.insert(0, TOOLS)
import w13_rcon  # noqa: E402
from w13_cycle import (FATAL, forceload_tiles_around, kill_stale_java,  # noqa: E402
                       parse_locate, run_server, wait_done)


def rcon(cmd, timeout=150):
    try:
        return w13_rcon.send("127.0.0.1", 25575, "scanpass123", cmd, timeout).strip()
    except OSError as e:
        return "<rcon error: %s>" % e


def main():
    hold = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    logpath = os.path.join(TOOLS, "w13_server_rockyrun.log")
    kill_stale_java()
    print("starting server on existing world...")
    proc, logf = run_server(logpath)
    st = wait_done(logpath, proc)
    print("server status:", st)
    if st != "done":
        print(open(logpath, encoding="utf-8", errors="replace").read()[-3000:])
        return 1
    time.sleep(30)

    pts = []
    for (px, pz) in [(4000, -4000), (-6000, 2500), (7000, 5000), (-2000, -7000)]:
        out = rcon("execute positioned %d 120 %d run locate biome betterbiomes:rocky_mountains"
                   % (px, pz))
        pt = parse_locate(out)
        print("probe (%6d,%6d) -> %s  %s" % (px, pz, pt, out[:80]))
        if pt and pt not in pts and all(abs(pt[0] - q[0]) + abs(pt[1] - q[1]) > 1500 for q in pts):
            pts.append(pt)
        if len(pts) >= 2:
            break

    cmds = []
    for (x, z) in pts:
        cmds += forceload_tiles_around(x, z, 640)
    print("forceload %d tiles around %s" % (len(cmds), pts))
    for c in cmds:
        rcon(c, timeout=30)
    print("hold %ds" % hold)
    time.sleep(hold)
    rcon("save-all flush", timeout=180)
    rcon("stop", timeout=30)
    t0 = time.time()
    while time.time() - t0 < 180 and proc.poll() is None:
        time.sleep(3)
    if proc.poll() is None:
        proc.kill()
    logf.close()
    kill_stale_java()
    print("stopped; analyzing run/world ...")

    with open(os.path.join(TOOLS, "w13_rockyrun_falls.log"), "w",
              encoding="utf-8", errors="replace") as f:
        r = subprocess.run([sys.executable, "-u", os.path.join(TOOLS, "w13_falls.py"),
                            os.path.join(RUN, "world")],
                           stdout=f, stderr=subprocess.STDOUT, cwd=BASE)
    print("falls rc=%d -> tools/w13_rockyrun_falls.log" % r.returncode)
    return 0


if __name__ == "__main__":
    sys.exit(main())
