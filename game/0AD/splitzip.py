#!/usr/bin/env python3
"""Split a zip archive into several smaller ones.

    splitzip.py <source.zip> <destination directory> [<max bytes per part>]

0 A.D. ships each mod as a single archive; "public.zip" is about 3.5 GB,
more than the file systems AROS is usually installed on can hold in one file.
The engine mounts every *.zip it finds in a mod's directory, so the archive
is split into <name>.zip, <name>-2.zip, ... of at most the given size
(default 1 GiB). Entries are copied as they are stored in the source.

A "mod.json" at the top of the archive is also written next to the parts:
the engine looks for it there first, and otherwise has to search the
archives for it (and tries to write it there) at every start.
"""
import os
import shutil
import sys
import zipfile


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    source, destdir = sys.argv[1], sys.argv[2]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 1 << 30
    base = os.path.splitext(os.path.basename(source))[0]
    os.makedirs(destdir, exist_ok=True)

    part, out, size = 0, None, 0
    with zipfile.ZipFile(source) as src:
        for info in src.infolist():
            # (per entry: local header + name + data + central directory entry)
            need = info.compress_size + 2 * len(info.filename.encode()) + 128
            if out is None or (size and size + need > limit):
                if out is not None:
                    out.close()
                part += 1
                name = base + ('.zip' if part == 1 else '-%d.zip' % part)
                out = zipfile.ZipFile(os.path.join(destdir, name), 'w', allowZip64=True)
                size = 0
            entry = zipfile.ZipInfo(info.filename, info.date_time)
            entry.compress_type = info.compress_type
            entry.external_attr = info.external_attr
            if info.is_dir():
                out.writestr(entry, b'')
            else:
                with src.open(info) as fin, out.open(entry, 'w') as fout:
                    shutil.copyfileobj(fin, fout, 1 << 20)
            size += need
        if 'mod.json' in src.namelist():
            with open(os.path.join(destdir, 'mod.json'), 'wb') as f:
                f.write(src.read('mod.json'))
    if out is not None:
        out.close()
    print('%s: %d part(s)' % (os.path.basename(source), part))


if __name__ == '__main__':
    main()
