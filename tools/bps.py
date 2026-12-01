#!/usr/bin/env python3
"""
Minimal BPS patch tool (no dependencies).

  Apply a patch:   python3 tools/bps.py apply  <source.md> <patch.bps> <output.md>
  Create a patch:  python3 tools/bps.py create <source.md> <target.md> <patch.bps>

BPS stores CRC32 checksums of the source, target and patch, so applying a patch
to the wrong base ROM is detected and refused.
"""

import sys
import zlib

SOURCE_READ, TARGET_READ, SOURCE_COPY, TARGET_COPY = range(4)


def _enc(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return bytes(out)
        out.append(x)
        n -= 1


def _dec(buf, pos):
    data, shift = 0, 1
    while True:
        x = buf[pos]
        pos += 1
        data += (x & 0x7F) * shift
        if x & 0x80:
            return data, pos
        shift <<= 7
        data += shift


def _crc(b):
    return zlib.crc32(b) & 0xFFFFFFFF


def create(src, dst, min_match=4):
    """Linear BPS: SourceRead where bytes are unchanged, TargetRead elsewhere."""
    out = bytearray(b"BPS1")
    out += _enc(len(src)) + _enc(len(dst)) + _enc(0)
    n, i = len(dst), 0

    def same(k):
        return k < len(src) and src[k] == dst[k]

    while i < n:
        if same(i):
            j = i
            while j < n and same(j):
                j += 1
            out += _enc(((j - i - 1) << 2) | SOURCE_READ)
            out += b""  # SourceRead carries no payload
            i = j
        else:
            j = i
            while j < n:
                if same(j):
                    # stop only if the unchanged run is long enough to be worth it
                    k = j
                    while k < n and same(k) and k - j < min_match:
                        k += 1
                    if k - j >= min_match or k == n:
                        break
                    j = k
                else:
                    j += 1
            out += _enc(((j - i - 1) << 2) | TARGET_READ) + dst[i:j]
            i = j
    out += _crc(src).to_bytes(4, "little") + _crc(dst).to_bytes(4, "little")
    out += _crc(bytes(out)).to_bytes(4, "little")
    return bytes(out)


def apply(src, patch):
    if patch[:4] != b"BPS1":
        raise ValueError("Not a BPS patch")
    if _crc(patch[:-4]) != int.from_bytes(patch[-4:], "little"):
        raise ValueError("Patch file is corrupted (patch CRC mismatch)")
    src_crc = int.from_bytes(patch[-12:-8], "little")
    dst_crc = int.from_bytes(patch[-8:-4], "little")
    if _crc(src) != src_crc:
        raise ValueError(
            "Wrong base ROM: CRC32 is %08X, expected %08X" % (_crc(src), src_crc)
        )
    pos = 4
    src_size, pos = _dec(patch, pos)
    dst_size, pos = _dec(patch, pos)
    meta, pos = _dec(patch, pos)
    pos += meta
    out = bytearray(dst_size)
    o = src_rel = dst_rel = 0
    end = len(patch) - 12
    while pos < end:
        d, pos = _dec(patch, pos)
        cmd, length = d & 3, (d >> 2) + 1
        if cmd == SOURCE_READ:
            out[o:o + length] = src[o:o + length]
            o += length
        elif cmd == TARGET_READ:
            out[o:o + length] = patch[pos:pos + length]
            pos += length
            o += length
        else:
            off, pos = _dec(patch, pos)
            off = (-1 if off & 1 else 1) * (off >> 1)
            if cmd == SOURCE_COPY:
                src_rel += off
                out[o:o + length] = src[src_rel:src_rel + length]
                src_rel += length
                o += length
            else:
                dst_rel += off
                for _ in range(length):
                    out[o] = out[dst_rel]
                    o += 1
                    dst_rel += 1
    if _crc(bytes(out)) != dst_crc:
        raise ValueError("Output CRC mismatch - patching failed")
    return bytes(out)


def main(argv):
    if len(argv) != 5 or argv[1] not in ("apply", "create"):
        print(__doc__)
        return 1
    read = lambda p: open(p, "rb").read()
    try:
        if argv[1] == "apply":
            result = apply(read(argv[2]), read(argv[3]))
        else:
            result = create(read(argv[2]), read(argv[3]))
    except ValueError as e:
        print("Error:", e)
        return 2
    with open(argv[4], "wb") as f:
        f.write(result)
    print("OK ->", argv[4], "(%d bytes, CRC32 %08X)" % (len(result), _crc(result)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
