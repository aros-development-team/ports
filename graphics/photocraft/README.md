# PhotoCraft for AROS

[PhotoCraft](https://github.com/storytold/photocraft) is an open-source image
editor written in Rust (layers, masks, adjustment layers, layer styles, type,
vectors, brushes, PSD files). This directory builds it for AROS with the Rust
crosstool (`configure --enable-rust`, see `tools/crosstools/rust`) and installs

* `PhotoCraft`, the editor, in `Extras:MultiMedia/Gfx/PhotoCraft`, and
* `photocraft-cli`, the headless command line (convert, info, run engine
  commands, batch, droplets, a JSON-lines automation server on stdin/stdout).

`make ports-graphics-photocraft` builds both; `ports-graphics-photocraft-quick`
rebuilds without re-fetching.

## How it is built

* The upstream source snapshot (`PHOTOCRAFT_REV` in the mmakefile, the commit
  of the release tag) is fetched from GitHub with the AROS fetch macro and
  patched with `photocraft-<version>-aros.diff`.
* The crates.io crates that need AROS changes come from the shared crate
  stores: `libc` (the AROS module), `getrandom` (a `getentropy()` backend)
  and `parking_lot_core` (a realtime-clock condition variable) from
  `tools/crosstools/rust/crates`; `fontique` (reads font files instead of
  memory-mapping them), `rustix` (its file system calls on the AROS C
  library), `errno`, `tokio`, `mio` and `socket2` (for `photocraft-cli`),
  `ring` and the wgpu 30 family from `contrib/development/rust/crates`. Their
  generated cargo configurations replace the crates.io versions.
* `eframe-aros` (this directory) replaces eframe, see below.
* `photocraft-aros` (this directory) is linked into the upstream workspace as
  `apps/photocraft-aros`.
* `cargo fetch` downloads the remaining crates once into the shared cargo
  home (`$(PORTSSOURCEDIR)/cargo-home`): crates.io crates, and the git
  repositories upstream takes its shared libraries and its egui from
  (`storytold/craft-libs`, `storytold/egui`, ...). This is the one step that
  needs network access. Builds then run with `--offline`.
* `cargo build --release` for the target produces both programs, which are
  copied to the contrib directory with the icon from `icons/`.

`ports-graphics-photocraft-create-patch` regenerates the upstream diff from the
patched tree.

## The AROS shell

PhotoCraft's desktop app runs its egui interface on eframe (winit windows, a
wgpu renderer). `photocraft-aros` drives the same interface crate
(`photocraft-ui-egui`) directly. That crate implements `eframe::App` and is
handed an `eframe::Frame`, so the build replaces eframe with `eframe-aros`:
the same `App` trait and a `Frame` with no window system and no wgpu render
state behind it, plus the `egui`, `egui_wgpu` and `wgpu` re-exports. The
interface crate is compiled unchanged against it and, finding no render
state, composites documents with its CPU canvas. The shell calls
`App::raw_input_hook`, `logic` and `ui` once per frame and `on_exit` when it
leaves:

* `c/aros_shell.c` opens an Intuition window on the default public screen,
  turns its IDCMP messages into plain event records (mouse, wheel, raw keys
  mapped through keymap.library), blits the frame with cybergraphics,
  shows asl.library file requesters, reads and writes the FTXT clipboard,
  and sleeps on a timer.device request until egui's next repaint is due.
* `src/raster.rs` rasterizes egui's tessellated output (textured, vertex
  coloured triangles with premultiplied alpha) in software.
* `src/services.rs` provides the platform services the interface asks for
  (file dialogs, atomic saves, preferences, crash recovery), following the
  desktop app's `services.rs`.
* While background work runs (file opens and saves, the font scan) the event
  loop lowers its task priority to -1 so the worker threads, at priority 0,
  get the CPU: a task that keeps rendering is not time-sliced against them
  on every AROS flavour, and the loop only needs to draw when they wait.

Settings, presets, recovery files and logs live in `PROGDIR:PhotoCraftData`
(or `PHOTOCRAFT_CONFIG_DIR`). Fonts for the Type tool come from
`FONTS:TrueType` (and `PHOTOCRAFT_FONT_DIR`).

`PhotoCraft --screenshot <file.png> [--screenshot-frames <n>]` writes the
window's contents after `n` frames (20 by default) and quits, for looking at
the interface on a machine whose display cannot be watched.

## What the upstream patch changes

* `Cargo.toml`: the workspace's `[patch.crates-io]` entry that takes eframe
  from upstream's egui repository is removed, so that the port's cargo
  configuration can name `eframe-aros` instead.
* `crates/automation`: cap-std, which resolves every path with the `*at`
  family of calls, is not used on AROS; `src/plain_dir.rs` provides the part
  of its interface the workspace policy needs over `std::fs`. The same path
  checks run before any access beneath the configured roots; a link below a
  root that points outside it is not caught.
* `crates/format`: files are opened with a plain `open()` on AROS, without
  the non-blocking open and `fcntl(F_SETFL)` used against FIFOs elsewhere.
* `crates/raster`: the thread that releases the idle scratch pool is not
  started on AROS. An AROS program ends when its threads have, and this one
  sleeps in a loop for the life of the process.
* `crates/text`: `FONTS:TrueType` among the system font directories.

## Limitations

* The canvas is composited on the CPU and the interface is rasterized in
  software; there is no GPU path.
* HEIF input is not built. `photocraft-cli` is built without its GPU
  renderer.
* Images are not exchanged with the clipboard (text is); files dropped on the
  window are not received.
