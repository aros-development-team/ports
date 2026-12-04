# 0 A.D. for AROS

Port of [0 A.D.](https://play0ad.com) 0.28.0 ("Boiorix"), the free historical
real-time strategy game by Wildfire Games, and its engine Pyrogenesis.

## Building

    make ports-game-0ad

The tree needs the Rust crosstool (`configure --enable-rust`): the game's
script engine, SpiderMonkey, has parts written in Rust. The first build
downloads the engine source (160 MB) and the game data (1.4 GB) from
releases.wildfiregames.com and takes a while; the installed game is 3.6 GB.

The game is installed in `Extras/Games/Strategy/0AD`:

    0AD            the program (upstream's "pyrogenesis")
    data/config    default settings
    data/mods      the game data: mods "mod" and "public"
    data/l10n      (empty; has to exist)

## Running

Start `0AD` from its drawer or from the shell. It needs a 3D-accelerated
OpenGL driver to be playable: with the software renderer everything is drawn
correctly, but a match runs at about one frame every four seconds.

Everything the game writes - settings, saved games, screenshots, replays, the
shader and texture cache, logs - goes to the drawer `user` next to the
program. If that cannot be created (read-only volume, e.g. a live CD), `T:0AD`
is used instead and lasts until the next reboot. `user/logs/mainlog.html` and
`interestinglog.html` are the first place to look when something goes wrong.

Command line options are upstream's, e.g.
`-autostart=skirmishes/acropolis_bay_2p` or `-conf=shadows:false`.

## What is different on AROS

- **public.zip is split.** Upstream ships the game data as one archive of
  3.5 GB, more than a single file can be on the file systems AROS uses. The
  build splits it into `public.zip`, `public-2.zip`, ... of 1 GB each
  (`splitzip.py`); the engine reads all archives it finds in a mod's drawer.
  Mods from other sources that are larger than the file system allows have
  to be split the same way.
- **The script engine's JIT compilers are on** (x86_64 and riscv64), without
  WebAssembly. Their code lives in one 140 MB block of memory that is
  allocated when the game starts.
- **No multiplayer lobby, no Atlas editor**, no UPnP port forwarding, no
  run-time conversion of COLLADA models and PNG textures (the release data
  has both converted already; some third-party mods ship unconverted files).
- **The built-in web servers are off**: the profiler's HTTP interface and the
  reinforcement learning interface.
- **Multiplayer** (hosting and joining by address) needs a TCP/IP stack
  whose bsdsocket.library can share a base among the threads of a program
  (`SBTC_CAN_SHARE_LIBRARY_BASES`), as the engine creates its network host
  in the main thread and services it in a worker thread. Tested over the
  loopback interface only.
- Paths: the game's drawer is found through `PROGDIR:`; there are no per-user
  directories.

## Notes for maintainers

- The engine is built the way upstream builds it: the bundled premake5 is
  built for the host and generates makefiles (`--os=linux --aros`), which are
  run with the AROS cross compiler. `build/premake/premake5.lua` and
  `extern_libs5.lua` have an AROS mode: headers and libraries come from the
  SDK through `CXXFLAGS`/`LDFLAGS`, and `--aros-libs` gives the libraries to
  link, in order.
- The AROS system layer is `source/lib/sysdep/os/aros` (anonymous `mmap()`
  emulated on the heap, CPU/memory queries, error requester, URL opening);
  the generic Unix code in `source/lib/sysdep/os/unix` is used for the rest.
- Libraries added for this port: `contrib/development/libs/mozjs`
  (SpiderMonkey 128), `fmt`, `enet` and `libsodium`.
- `make ports-game-0ad-create-patch` regenerates the patch from the source
  tree in the build directory.
