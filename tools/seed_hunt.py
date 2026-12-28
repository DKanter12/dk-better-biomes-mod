"""Подбор сида, где рядом со спавном есть равнины/дубовый лес, с последующим сканом."""
import os
import re
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(BASE, "run")
SEEDS = ["8561757027481944906", "1", "12345", "404", "2", "0", "66", "999", "-4469585311016229681"]


def write_props(seed):
    with open(os.path.join(RUN, "server.properties"), "w", encoding="utf-8") as f:
        f.write("level-name=world\nmotd=bb test\nonline-mode=false\n"
                f"level-seed={seed}\nview-distance=10\n")


def wipe_world():
    w = os.path.join(RUN, "world")
    if os.path.isdir(w):
        import shutil
        shutil.rmtree(w, ignore_errors=True)


def run_server(seed, logpath, timeout=210):
    wipe_world()
    write_props(seed)
    with open(logpath, "w", encoding="utf-8", errors="replace") as log:
        p = subprocess.Popen(
            [os.path.join(BASE, "gradlew.bat"), "runServer", "--console=plain"],
            cwd=BASE, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    t0 = time.time()
    ok = False
    while time.time() - t0 < timeout:
        time.sleep(5)
        try:
            txt = open(logpath, encoding="utf-8", errors="replace").read()
        except OSError:
            txt = ""
        if "Done (" in txt:
            ok = True
            break
        if "FAILED" in txt or "BUILD FAILED" in txt:
            break
    # ждём автосейв чанков на диск (несколько циклов сохранения)
    if ok:
        time.sleep(45)
    subprocess.run(f"taskkill /PID {p.pid} /T /F", shell=True,
                   capture_output=True)
    # дочерний java может остаться — dobьем по cmdline
    subprocess.run(
        'powershell -Command "Get-CimInstance Win32_Process -Filter \\"Name=\'java.exe\'\\" '
        '| Where-Object { $_.CommandLine -match \'devlaunchinjector\' } '
        '| ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"',
        shell=True, capture_output=True)
    return ok


def scan():
    r = subprocess.run([sys.executable, "-u", os.path.join(BASE, "tools", "world_scan.py"), "80"],
                       capture_output=True, text=True, timeout=400, cwd=BASE)
    out = r.stdout + r.stderr
    counts = {}
    for m in re.finditer(r"minecraft:(\w+) (\d+)", out):
        counts[m.group(1)] = int(m.group(2))
    bb = re.findall(r"betterbiomes:(\w+) (\d+)", out)
    trunk = re.search(r"tree trunks \(oak_log run>=4\): (\d+)", out)
    bad = re.search(r"pairs closer than 2.5 blocks: (\d+)", out)
    return counts, bb, out, int(trunk.group(1)) if trunk else -1, int(bad.group(1)) if bad else -1


def main():
    for seed in SEEDS:
        print(f"### seed {seed}", flush=True)
        logp = os.path.join(BASE, "tools", "seedhunt_last.log")
        if not run_server(seed, logp):
            print("   server failed/timeout", flush=True)
            continue
        counts, bb, out, trunks, bad = scan()
        plains = counts.get("plains", 0)
        forest = counts.get("forest", 0)
        print(f"   plains={plains} forest={forest} our_blocks={len(bb)} trunks={trunks} overlapping_pairs={bad}", flush=True)
        if plains + forest >= 800:
            print(f"   === KEEPING seed {seed} ===", flush=True)
            print(out[-2500:], flush=True)
            return 0
    print("no suitable seed found", flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())
