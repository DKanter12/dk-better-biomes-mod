#!/usr/bin/env python3
"""Минимальный NBT-ридер: дамп схемы ванильного structure .nbt (gzip)."""
import gzip
import sys


class Reader:
    def __init__(self, data):
        self.d = data
        self.i = 0

    def u8(self):
        v = self.d[self.i]
        self.i += 1
        return v

    def i16(self):
        v = int.from_bytes(self.d[self.i:self.i + 2], "big", signed=True)
        self.i += 2
        return v

    def i32(self):
        v = int.from_bytes(self.d[self.i:self.i + 4], "big", signed=True)
        self.i += 4
        return v

    def i64(self):
        v = int.from_bytes(self.d[self.i:self.i + 8], "big", signed=True)
        self.i += 8
        return v

    def f32(self):
        import struct
        v = struct.unpack(">f", self.d[self.i:self.i + 4])[0]
        self.i += 4
        return v

    def f64(self):
        import struct
        v = struct.unpack(">d", self.d[self.i:self.i + 8])[0]
        self.i += 8
        return v

    def string(self):
        n = self.i16()
        s = self.d[self.i:self.i + n].decode("utf-8")
        self.i += n
        return s

    def payload(self, t):
        if t == 1:
            return self.d[self.i:self.i + 1], 1
        if t == 2:
            return self.i16(), 2
        if t == 3:
            return self.i32(), 4
        if t == 4:
            return self.i64(), 8
        if t == 5:
            return self.f32(), 4
        if t == 6:
            return self.f64(), 8
        if t == 7:
            n = self.i32()
            v = self.d[self.i:self.i + n]
            self.i += n
            return f"<byte[{n}]>", 0
        if t == 8:
            return self.string(), 0
        if t == 9:
            et = self.u8()
            n = self.i32()
            items = []
            for _ in range(n):
                items.append(self.payload(et))
            return [f"List<{et}>[{n}]", items], 0
        if t == 10:
            return self.compound(), 0
        if t == 11:
            n = self.i32()
            v = [self.i32() for _ in range(n)]
            return v, 0
        if t == 12:
            n = self.i32()
            v = [self.i64() for _ in range(n)]
            return v, 0
        raise ValueError(f"tag {t}")

    def compound(self):
        out = {}
        while True:
            t = self.u8()
            if t == 0:
                return out
            name = self.string()
            out[name] = self.payload(t)


def dump(obj, indent=0, maxlen=200):
    pad = "  " * indent
    if isinstance(obj, dict):
        for k, v in obj.items():
            print(f"{pad}{k}:")
            dump(v, indent + 1)
    elif isinstance(obj, list) and obj and isinstance(obj[0], str) and obj[0].startswith("List<"):
        print(f"{pad}{obj[0]}")
        for it in obj[1]:
            dump(it, indent + 1)
    else:
        s = repr(obj)
        if len(s) > maxlen:
            s = s[:maxlen] + "..."
        print(f"{pad}{s}")


if __name__ == "__main__":
    path = sys.argv[1]
    with gzip.open(path, "rb") as f:
        data = f.read()
    r = Reader(data)
    root_type = r.u8()
    root_name = r.string()
    print(f"root type={root_type} name={root_name!r}")
    dump(r.compound())
