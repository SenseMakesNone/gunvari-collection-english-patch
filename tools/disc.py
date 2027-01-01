"""Read-only ISO9660 reader for 2048-byte ISOs and 2352-byte raw PS1 BINs.

usage: disc.py list IMAGE
       disc.py extract IMAGE OUTDIR [MAX_FILE_BYTES]
"""
import os
import struct
import sys


class Disc:
    def __init__(self, path):
        self.f = open(path, "rb")
        self.size = os.path.getsize(path)
        head = self.f.read(12)
        self.raw = head == b"\x00" + b"\xff" * 10 + b"\x00"
        self.sector_size = 2352 if self.raw else 2048

    def read(self, lba, length):
        if not self.raw:
            self.f.seek(lba * 2048)
            return self.f.read(length)
        out = bytearray()
        count = (length + 2047) // 2048
        self.f.seek(lba * 2352)
        blob = self.f.read(count * 2352)
        for i in range(0, len(blob), 2352):
            s = blob[i:i + 2352]
            start = 24 if len(s) > 15 and s[15] == 2 else 16
            out += s[start:start + 2048]
        return bytes(out[:length])

    def walk(self):
        pvd = self.read(16, 2048)
        if pvd[1:6] != b"CD001":
            raise ValueError("no ISO9660 volume descriptor")
        lba, = struct.unpack_from("<I", pvd, 156 + 2)
        size, = struct.unpack_from("<I", pvd, 156 + 10)
        yield from self._dir(lba, size, "", set())

    def _dir(self, lba, size, prefix, seen):
        if lba in seen:
            return
        seen.add(lba)
        data = self.read(lba, size)
        pos = 0
        while pos < len(data):
            n = data[pos]
            if n == 0:
                pos = (pos // 2048 + 1) * 2048
                continue
            r = data[pos:pos + n]
            pos += n
            name = r[33:33 + r[32]]
            if name in (b"\x00", b"\x01"):
                continue
            flba, = struct.unpack_from("<I", r, 2)
            fsize, = struct.unpack_from("<I", r, 10)
            name = name.decode("ascii", "replace").split(";")[0]
            full = prefix + name
            if r[25] & 2:
                yield from self._dir(flba, fsize, full + "/", seen)
            else:
                yield full, flba, fsize


def main():
    cmd, image = sys.argv[1:3]
    d = Disc(image)
    if cmd == "list":
        print("raw2352" if d.raw else "iso2048", d.size)
        for name, lba, size in d.walk():
            print(f"{lba:9d} {size:12d}  {name}")
    elif cmd == "extract":
        out = os.path.realpath(sys.argv[3])
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else None
        for name, lba, size in d.walk():
            if limit is not None and size > limit:
                print("skipped (large):", name, size)
                continue
            dest = os.path.realpath(os.path.join(out, name))
            if os.path.commonpath([out, dest]) != out:
                raise ValueError("unsafe path in image: " + name)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as o:
                done = 0
                while done < size:
                    n = min(size - done, 2048 * 4096)
                    chunk = d.read(lba + done // 2048, n)
                    if not chunk:
                        print("truncated:", name)
                        break
                    o.write(chunk)
                    done += len(chunk)


if __name__ == "__main__":
    main()
