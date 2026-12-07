# OpenCode for AROS

OpenCode for AROS is a native AROS client for OpenCode (https://opencode.ai), the
open source AI coding agent. The agent runs as `opencode serve` on another
computer (Linux, macOS, a box on the network or a cloud server); AROS gets three
programs written in C:

- **OpenCode**: a Zune desktop app with sessions, streaming replies, tool calls,
  permission questions, changes with revert, a file browser and the ARexx port
  `OPENCODE.1`. Catalogs: deutsch, nederlands.
- **ocworker**: makes this AROS machine a "machine" of the OpenCode server, so the
  agent can read and write files and run AmigaShell commands here.
- **OCUpdate**: the update tool. Update checks are off in this build
  (`OC_UPDATE_CHECK=0`), since AROS updates it; `check=1` in
  `ENVARC:OpenCode/update` turns them on.

`OpenCode.guide` (AmigaGuide) is the user guide.

## Build

The [AROS MetaMake recipe](mmakefile.src) fetches the project's release source
archive (hash in [SHA256SUMS](SHA256SUMS)) and builds it against Contrib's curl,
openssl and jansson. With this tree at `ports` and Contrib at `contrib`:

```
make ports-network-opencode
```

It installs into `$(AROS_CONTRIB)/Networking/Apps/OpenCode`. Only x86-64 is
enabled. The guide is made from the source's `docs/OpenCode.md` with its
`tools/docgen.py` (Python 3, standard library only).

## Use

Start the server on the host, for example
`OPENCODE_PASSWORD=pw opencode serve --hostname 0.0.0.0 --port 4096`, then
double-click OpenCode and enter the server's address and password. A TCP/IP
stack must be running. To start the worker at boot, see `ocworker-autostart`
in the guide; pass `PROG=` with this drawer.

Additional package notes: [LEGAL](LEGAL).
