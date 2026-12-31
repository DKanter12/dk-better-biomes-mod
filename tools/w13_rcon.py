#!/usr/bin/env python3
"""Волна 13: RCON-клиент с ДЛИННЫМ recv-таймаутом.

tools/rcon_cmd.py ждёт ответ 3с — /locate biome редкого биома выполняется на
сервер-треде 4–10с, ответ теряется. Этот клиент ждёт до timeout (по умолч. 90с).

Формат пакетов — «как в Minecraft»: в теле один null-terminated payload.
Запуск: python tools/w13_rcon.py "<команда>" [timeout_sec]
"""
import socket
import struct
import sys


def send(host, port, password, command, timeout=90.0):
    def pkt(i, t, body):
        b = struct.pack("<ii", i, t) + body.encode("utf-8") + b"\x00"
        return struct.pack("<i", len(b)) + b

    so = socket.create_connection((host, port), timeout=timeout)
    so.sendall(pkt(1, 3, password))  # LOGIN
    so.settimeout(10.0)
    try:
        so.recv(4096)  # AUTH_RESPONSE
    except socket.timeout:
        pass
    out = b""
    if command:
        so.sendall(pkt(2, 2, command))  # EXEC_COMMAND
        so.settimeout(timeout)
        data = b""
        try:
            while True:
                chunk = so.recv(65536)
                if not chunk:
                    break
                data += chunk
                ln = struct.unpack("<i", data[:4])[0] if len(data) >= 4 else None
                if ln and len(data) >= ln + 4:
                    break
        except socket.timeout:
            pass
        while len(data) >= 12:
            ln = struct.unpack("<i", data[:4])[0]
            out += data[12:4 + ln - 2]
            data = data[4 + ln:]
    so.close()
    return out.decode("utf-8", "replace")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    tmo = float(sys.argv[2]) if len(sys.argv) > 2 else 90.0
    print(send("127.0.0.1", 25575, "scanpass123", cmd, tmo))
