# stable-diffusion.cpp

stable-diffusion.cpp makes pictures from text with Stable Diffusion and related models, on the processor or a graphics card. This directory supplies the integration maintained in AROS Ports.

The [AROS MetaMake recipe](mmakefile.src) fetches upstream release master-1218-1f84309 and the commits of ggml, libwebp and libwebm that release pins (upstream takes them as git submodules, which a release archive does not carry), applies the AROS changes to [stable-diffusion.cpp](stable-diffusion.cpp-master-1218-1f84309-aros.diff), [ggml](ggml-5db9ef67837ac4595b7d1470ef8070bf6c69b0f3-aros.diff) and [libwebp](libwebp-0c9546f7efc61eac7f79ae115c3f99c91c21c443-aros.diff) and builds with upstream's CMake files. It installs two programs, each with an icon, under `$(AROS_CONTRIB)/MultiMedia/Gfx/StableDiffusionCpp`:

- `StableDiffusionCpp` (upstream's `sd-cli`): generates pictures from a Shell.
- `SDServer` (upstream's `sd-server`): an HTTP server with the `/sdapi/v1` and OpenAI-style picture APIs. On AROS it is also a commodity and has an ARexx port.

## Variants

The programs in the directory itself run on every x86_64 processor. `AVX2/` holds the same programs for processors with AVX2, FMA, F16C and BMI2. `Vulkan/` holds the AVX2 programs with the Vulkan backend, for a graphics card with a Vulkan driver (`vulkan.library`); `--backend vulkan0` selects the card. The recipe is enabled for x86_64 only.

## What the build needs

- OpenSSL from contrib (`contrib-openssl`), for HTTPS.
- For `Vulkan/`: `glslc` (shaderc) on the build machine, as the shaders are compiled while building. Without one the recipe leaves `Vulkan/` out. The recipe fetches the Khronos Vulkan-Headers 1.4.354 and SPIRV-Headers releases for this variant, as the AROS SDK's C++ Vulkan headers are not of the version of its C ones.

## Use

The programs need a larger stack than the Shell's default, for example `Stack 8000000`.

Both programs run in the C library's POSIX path mode, as upstream's file handling is built on `std::filesystem`: `/RAM/sd/model.safetensors` is `RAM:sd/model.safetensors`. A file given the AROS way still opens; where a path is checked or completed (the server's model directory, downloads) the POSIX form is needed. A model larger than 2 GB in `RAM:` needs a ram-handler that answers the 64-bit seek packets.

Pictures are written as PNG, JPEG or WebP, by the extension of the output name; upstream's animation formats (animated WebP, WebM, AVI) are built in. libwebp's worker threads use AROS's pthread library.

Model download (`--autodl on` with a script that names its model sources) works over HTTPS, one connection at a time. OpenSSL finds the certificates of the authorities through the `SSL_CERT_FILE` variable, which names a PEM bundle; without one a download fails at the certificate check.

`SDServer` started from Workbench takes its options from the `ARGS` tool type of its icon, written as on a command line; the icon comes with an example in parentheses. It is listed in Exchange and stops on a Ctrl-C break or when Exchange removes it. A picture that is being made is finished first.

### ARexx

The server's ARexx port is `SDSERVER` (`SDSERVER.2` and so on for further servers). The commands:

| Command | Result |
| --- | --- |
| `IMAGE <file> <prompt>` | one picture written to `<file>` as PNG; the result is `<file>` |
| `SIZE [<w>x<h>]`, `STEPS [n]`, `SEED [n]`, `NEGATIVE [text]` | set what `IMAGE` asks for; without argument, the server's default |
| `GET <path>` | the reply body, e.g. `GET /v1/models` |
| `POST <path> <json>` | the reply body |
| `GETFILE <file> <path>`, `POSTFILE <file> <path> <json>` | the reply body is written to `<file>`; the result is its length |
| `STATUS` | address, port name and state |
| `QUIT` | stops the server |

`<file>` is an AROS path, best with a volume; a name with spaces goes in double quotes. Return codes: 0 done (for `GET` and `POST` any reply of the server, also an error reply). 5 no picture, a file that could not be written, or a reply longer than an ARexx string holds (65535 bytes; the secondary code is its length; picture replies are: use `IMAGE`, or `POSTFILE` for the whole reply). 10 unknown command or missing argument. 20 the server did not reply.

## What the AROS build leaves out

- The server's web frontend, which upstream builds with pnpm from another submodule.
- Downloading over several connections at once.

Additional package notes: [LEGAL](LEGAL).
