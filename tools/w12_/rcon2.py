#!/usr/bin/env python3
"""RCON на изолированный w12-сервер (порт 25576)."""
import sys

sys.path.insert(0, r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\tools")
from rcon_cmd import send  # noqa: E402

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    print(send("127.0.0.1", 25576, "scanpass123", cmd))
