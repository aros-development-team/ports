# llama.cpp

llama.cpp runs large language models in GGUF format on the processor or a graphics card. This directory supplies the integration maintained in AROS Ports.

The [AROS MetaMake recipe](mmakefile.src) fetches upstream release b12973, applies [the AROS changes](llama.cpp-b12973-aros.diff) and builds with upstream's CMake files. It installs three programs, each with an icon, under `$(AROS_CONTRIB)/Utilities/Scientific/LlamaCpp`:

- `LlamaCpp` (upstream's `llama-completion`): text completion and chat in a Shell.
- `LlamaServer` (upstream's `llama-server`): the HTTP server with the OpenAI-compatible API and upstream's chat web page. On AROS it is also a commodity and has an ARexx port.
- `llama-bench`: speed measurement.

## Variants

The programs in the directory itself run on every x86_64 processor. `AVX2/` holds the same programs for processors with AVX2, FMA, F16C and BMI2. `Vulkan/` holds the AVX2 programs with ggml's Vulkan backend, for a graphics card with a Vulkan driver (`vulkan.library`); `-ngl 99` puts all layers of a model on the card. The recipe is enabled for x86_64 only.

## What the build needs

- OpenSSL from contrib (`contrib-openssl`), for HTTPS.
- For `Vulkan/`: `glslc` (shaderc) on the build machine, as the shaders are compiled while building. Without one the recipe leaves `Vulkan/` out. The recipe fetches the Khronos Vulkan-Headers 1.4.354 and SPIRV-Headers releases for this variant, as the AROS SDK's C++ Vulkan headers are not of the version of its C ones.
- For the chat web page: upstream's build downloads the prebuilt page from its Hugging Face bucket while building, and builds the server without the page when that is not reachable. The page is served compressed: a client has to accept gzip, as browsers do.

## Use

The programs need a larger stack than the Shell's default, for example `Stack 8000000`.

Models are read with ordinary file reads; a model of 2 GiB or more opens only from a filesystem that answers the 64-bit seek packets (`RAM:` with ram-handler 1.14 does, SFS does not).

Model download (`-mu <url>`, `--hf-repo` and `--hf-file`, `-hf`) works over HTTPS. OpenSSL finds the certificates of the authorities through the `SSL_CERT_FILE` variable, which names a PEM bundle; without one a download fails at the certificate check. Several files are fetched one after the other. `LLAMA_CACHE` names the directory downloads are kept in.

`LlamaServer` started from Workbench takes its options from the `ARGS` tool type of its icon, written as on a command line; the icon comes with an example in parentheses. It is listed in Exchange and stops on a Ctrl-C break or when Exchange removes it.

### ARexx

The server's ARexx port is `LLAMASERVER` (`LLAMASERVER.2` and so on for further servers). The commands:

| Command | Result |
| --- | --- |
| `CHAT <text>` | the answer to one question |
| `SYSTEM [text]` | sets the system message `CHAT` sends first; without text, none |
| `GET <path>` | the reply body, e.g. `GET /v1/models` |
| `POST <path> <json>` | the reply body, e.g. `POST /v1/chat/completions {"messages":[...]}` |
| `GETFILE <file> <path>`, `POSTFILE <file> <path> <json>` | the reply body is written to `<file>`; the result is its length |
| `STATUS` | address, port name and state |
| `QUIT` | stops the server |

Return codes: 0 done (for `GET` and `POST` any reply of the server, also an error reply). 5 no answer text, a file that could not be written, or a result longer than an ARexx string holds (65535 bytes; the secondary code is its length, `GETFILE` and `POSTFILE` take such replies). 10 unknown command or missing argument. 20 the server did not reply.

## What the AROS build leaves out

- Subprocesses: the server's tools that run programs, its router mode and video input.
- Serving HTTPS (`--ssl-key-file`) while contrib's OpenSSL is built without thread support: the server says so and does not start. Built against an OpenSSL with thread support it serves HTTPS.

Additional package notes: [LEGAL](LEGAL).
