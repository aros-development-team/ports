#!/usr/bin/env python3
# Copyright (C) 2026, The AROS Development Team. All rights reserved.
#
# checkgot.py FILE [-v]: exit 1 if the ELF64 file has relocations against a global
# offset table (the AROS loader has none: such a program is "not executable").
# The same as "readelf -r FILE | grep -E 'GOT|PLTOFF'", which takes a quarter
# of an hour on a program of this size.

import struct
import sys

GOT_TYPES = {
    62: {3, 9, 22, 25, 26, 27, 28, 29, 30, 31, 41, 42},   # EM_X86_64
    243: {20, 21, 22},                                    # EM_RISCV
    183: set(range(300, 314)) | {539, 540, 541, 542},     # EM_AARCH64
}

def main(name):
    with open(name, "rb") as f:
        head = f.read(64)
        if head[:4] != b"\x7fELF" or head[4] != 2:
            sys.exit("%s: not an ELF64 file" % name)
        end = "<" if head[5] == 1 else ">"
        machine, = struct.unpack_from(end + "H", head, 18)
        shoff, = struct.unpack_from(end + "Q", head, 40)
        shentsize, shnum = struct.unpack_from(end + "HH", head, 58)
        got = GOT_TYPES.get(machine)
        if got is None:
            sys.exit("%s: unknown machine %d" % (name, machine))
        if shnum == 0:      # more than 65279 sections: the count is in section 0
            f.seek(shoff + 32)
            shnum, = struct.unpack(end + "Q", f.read(8))
        f.seek(shoff)
        sections = f.read(shentsize * shnum)
        relocations = 0
        bad = 0
        for i in range(shnum):
            kind, = struct.unpack_from(end + "I", sections, i * shentsize + 4)
            offset, size = struct.unpack_from(end + "QQ", sections, i * shentsize + 24)
            if kind != 4:       # SHT_RELA
                continue
            f.seek(offset)
            data = f.read(size)
            relocations += size // 24
            for (info,) in struct.iter_unpack(end + "8xQ8x", data):
                if (info & 0xffffffff) in got:
                    bad += 1
    if bad:
        print("%s: %d GOT relocations" % (name, bad))
        sys.exit(1)
    if len(sys.argv) > 2:
        print("%s: %d relocations, none against a GOT" % (name, relocations))

if __name__ == "__main__":
    main(sys.argv[1])
