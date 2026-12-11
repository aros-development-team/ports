# llama.cpp

llama.cpp runs large language models in GGUF format on the processor. This directory supplies the integration maintained in AROS Ports.

The [AROS MetaMake recipe](mmakefile.src) fetches upstream release b12973, applies [the AROS changes](llama.cpp-b12973-aros.diff) and builds with upstream's CMake files. It installs three programs under `$(AROS_CONTRIB)/Utilities/Scientific/LlamaCpp`:

- `LlamaCpp` (upstream's `llama-completion`): text completion and chat in a Shell.
- `LlamaServer` (upstream's `llama-server`): the HTTP server with the OpenAI-compatible API. On AROS it is also a commodity and has an ARexx port.
- `llama-bench`: speed measurement.

The programs in the directory itself run on every x86_64 processor. `AVX2/` holds the same programs for processors with AVX2, FMA, F16C and BMI2. The recipe is enabled for x86_64 only.

What the AROS build leaves out: the server's embedded web page (upstream downloads it while building), HTTPS, model download, subprocesses, and the Vulkan backend. Models are read with ordinary file reads; a model larger than 2 GB in `RAM:` needs a ram-handler that answers the 64-bit seek packets.

Stack: the programs need a larger stack than the Shell's default, for example `Stack 8000000`.

Additional package notes: [LEGAL](LEGAL).
