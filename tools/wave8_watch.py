#!/usr/bin/env python3
"""Волна 8: блокирующий watch-цикл dev-сервера.

Ждёт в tools/wave8_server.log строку 'Done (' (или фатальные маркеры),
затем держит сервер 60 секунд (прогрузка/тики декорации) и шлёт rcon stop.
"""
import os
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(BASE, "tools", "wave8_server.log")

FATAL = ("Failed to start", "IllegalArgumentException", "Couldn't find registry",
         "Mod resolution failed", "A crash report has been saved")


def main():
    t0 = time.time()
    status = None
    while time.time() - t0 < 720:
        if os.path.exists(LOG):
            with open(LOG, "r", encoding="utf-8", errors="replace") as f:
                c = f.read()
            if "Done (" in c:
                status = "done"
                break
            for m in FATAL:
                if m in c:
                    status = "fatal:" + m
                    break
            if status:
                break
        time.sleep(3)
    if status != "done":
        print("NO DONE /", status)
        if os.path.exists(LOG):
            with open(LOG, "r", encoding="utf-8", errors="replace") as f:
                print(f.read()[-3000:])
        return 1
    print("SERVER DONE, hold 60s...")
    time.sleep(60)
    out = subprocess.run([sys.executable, os.path.join(BASE, "tools", "rcon_cmd.py"), "stop"],
                         capture_output=True, text=True, timeout=60)
    print("STOP SENT:", (out.stdout + out.stderr)[:300])
    # ждём фактической остановки сервера (или таймаут)
    t1 = time.time()
    while time.time() - t1 < 90:
        with open(LOG, "r", encoding="utf-8", errors="replace") as f:
            c = f.read()
        if "Stopping server" in c and ("Server stopped" in c or "Saving chunks" in c):
            break
        time.sleep(2)
    print("watch finished")
    return 0


if __name__ == "__main__":
    sys.exit(main())
