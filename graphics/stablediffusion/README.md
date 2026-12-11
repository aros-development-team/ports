# stable-diffusion.cpp

stable-diffusion.cpp makes pictures from text with Stable Diffusion and related models, on the processor. This directory supplies the integration maintained in AROS Ports.

The [AROS MetaMake recipe](mmakefile.src) fetches upstream release master-1218-1f84309 and the ggml commit that release pins (upstream takes ggml as a git submodule, which a release archive does not carry), applies the AROS changes to [both](stable-diffusion.cpp-master-1218-1f84309-aros.diff) [archives](ggml-5db9ef67837ac4595b7d1470ef8070bf6c69b0f3-aros.diff) and builds with upstream's CMake files. It installs two programs under `$(AROS_CONTRIB)/MultiMedia/Gfx/StableDiffusionCpp`:

- `StableDiffusionCpp` (upstream's `sd-cli`): generates pictures from a Shell.
- `SDServer` (upstream's `sd-server`): an HTTP server with the `/sdapi/v1` and OpenAI-style picture APIs. It is also a commodity. It takes paths in POSIX form: `/RAM/sd/model.safetensors` for `RAM:sd/model.safetensors`.

The programs in the directory itself run on every x86_64 processor. `AVX2/` holds the same programs for processors with AVX2, FMA, F16C and BMI2. The recipe is enabled for x86_64 only.

What the AROS build leaves out: the server's web frontend, HTTPS, model download, WebP and WebM, and the Vulkan backend. A model larger than 2 GB in `RAM:` needs a ram-handler that answers the 64-bit seek packets.

Stack: the programs need a larger stack than the Shell's default, for example `Stack 8000000`.

Additional package notes: [LEGAL](LEGAL).
