# Unvanquished

[Unvanquished](https://unvanquished.net) is a free first person strategy game:
humans and aliens fight each other while building and defending their bases.
This is the AROS port of release 0.56.2: the Daemon engine and the game logic.

## Building

    make ports-game-unvanquished          the programs
    make ports-game-unvanquished-data     the game data

The first builds and installs, in `Extras/Games/Fps/Unvanquished`:

| Program            | What it is                                          |
|--------------------|-----------------------------------------------------|
| `Unvanquished`     | the game (upstream's `daemon` client)               |
| `daemon-tty`       | the client without graphics, for a shell            |
| `daemonded`        | the dedicated server                                |
| `cgame-native-exe` | client side game logic, started by the engine       |
| `sgame-native-exe` | server side game logic, started by the engine       |

The two game logic programs are not meant to be started by hand.

The data is not part of the default build because of its size: the second
target fetches the release's "universal zip" (630 MB) and copies its packages
(`*.dpk`, 500 MB) to the `pkg` drawer next to the programs. Packages from an
existing 0.56.2 installation on another system can be copied there instead.

The build machine needs Python 3 with PyYAML (the entity code of the game
logic is generated). Jinja2, which the generator also needs, is fetched by the
port.

## Running

Start `Unvanquished` from its drawer, or from a shell. Useful arguments:

    Unvanquished +devmap plat23           start a map directly, with cheats on
    Unvanquished -set r_fullscreen 0      (any engine variable can be set like this)
    daemonded +map plat23                 a dedicated server

The game needs OpenGL 3.2 (core profile), or 2.1 with framebuffer and vertex
array objects.

Settings, logs (`daemon.log`), keys and downloaded packages are kept in the
`home` drawer next to the programs; another place can be given with
`-homepath`. Paths on the command line are written the Unix way:
`/Volume/dir` for `Volume:dir`.

## AROS notes

* The game logic runs as two processes of its own, which the engine starts
  and talks to through message queues and memory blocks that all three share.
  (Elsewhere they run in a Native Client sandbox, or as separate processes
  connected by Unix sockets and shared memory.) A game logic program that
  crashes or hangs can not be removed by the engine: the game then waits for
  an answer that does not come, and has to be ended from outside.
* Networking needs a running TCP/IP stack. Without one the game starts with
  networking off, and local games still work.
* Only one copy of the engine should use a home drawer at a time: nothing
  stops a second one (there are no Unix sockets to find the first through),
  and commands are not forwarded to a running game.
* The shell the game is started from only shows its output; the console is
  the one in the game (Shift-Escape).
* `r_arb_sync` is off by default: with it, the dynamic geometry uses
  persistently mapped buffers, and the world was drawn as noise on the
  software renderer. It can be turned on (`-set r_arb_sync 1`) to try it with
  other drivers.
* The OpenAL of the SDK has no effects extension: there is no reverb.
* Not built: the curses console, the Mumble link, crash dumps, and Native
  Client itself, so game logic downloaded from a server (a "mod" in `.nexe`
  form) can not be run.

## Status

Tested on x86_64 under QEMU with the software renderer: the dedicated server
runs a map, and the client shows the menus, plays the menu music and starts a
local game (`+devmap`). Not tested yet: playing against a network server, and
hardware accelerated drivers.
