#!/usr/bin/env python3
"""Гращеная остановка dev-сервера по RCON (save-all + stop).

Использование: python tools/rcon_stop.py [command]
Порт/пароль: run/server.properties (rcon.port / rcon.password).
"""
import socket
import struct
import sys

HOST, PORT = "127.0.0.1", 25575
PASSWORD = "scanpass123"


def packet(sid, ptype, body):
    payload = struct.pack("<ii", sid, ptype) + body.encode("utf-8") + b"\x00\x00"
    return struct.pack("<i", len(payload)) + payload


def recv_full(sock):
    hdr = b""
    while len(hdr) < 4:
        chunk = sock.recv(4 - len(hdr))
        if not chunk:
            return None
        hdr += chunk
    (ln,) = struct.unpack("<i", hdr)
    data = b""
    while len(data) < ln:
        chunk = sock.recv(ln - len(data))
        if not chunk:
            return None
        data += chunk
    sid, ptype = struct.unpack("<ii", data[:8])
    return sid, ptype, data[8:-2].decode("utf-8", "replace")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "stop"
    with socket.create_connection((HOST, PORT), timeout=10) as s:
        s.sendall(packet(1, 3, PASSWORD))
        sid, _, _ = recv_full(s)
        if sid == -1:
            print("auth FAILED")
            sys.exit(1)
        s.sendall(packet(2, 2, cmd))
        out = []
        try:
            s.settimeout(60 if cmd == "stop" else 10)
            while True:
                r = recv_full(s)
                if r is None:
                    break
                out.append(r)
                if r[0] == 2:
                    break
        except socket.timeout:
            pass
        print("sent '%s'; responses: %d" % (cmd, len(out)))
        for sid, ptype, body in out[:3]:
            if body.strip():
                print(" ", body.strip()[:200])


if __name__ == "__main__":
    main()
