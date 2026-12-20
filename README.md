# Turnip driver for POCO F5 (Adreno 725)

Unofficial AdrenoTools-compatible builds of Mesa's Turnip Vulkan driver for Winlator and
emulators. No root needed. Not affiliated with or endorsed by the Mesa project.

Download the driver from [Releases](https://github.com/Pain12222/drivers/releases).
Only apps that load custom drivers can use it.

## `next`, the latest release

`next` is `fixed-v5` plus 48 commits from Mesa `main` (the `upstream` set) and four small
changes: `polish` (the larger thread size now stops at 16 registers instead of 24, and
buffer copies use 64-bit layer sizes) and `noscalarpred` (scalar predicates off for A7xx
gen1, compute maths 34.6 to 49.3 fps) and `lightsmall` (small render passes with more than
4096 vertices stay in system memory, many triangles about 140 to 287 fps). Five commits that need work not in 26.3.2 were left
out. See [research/drivers.md](research/drivers.md).

`tunesmall` has no effect on DXVK and VKD3D-Proton games, because Mesa always renders
those in system memory.

## What `fixed-v5` changes

Base: Mesa 26.3.2 (`959338a325`).

| Patch set | Change | Effect on a POCO F5 |
|---|---|---|
| `udiv` | Upstream fp32 correction for 32-bit division | Fixes a wrong quotient |
| `submit` | Splits KGSL submissions with many IBs | Fixes device lost with 4096 command buffers |
| `nestedmap` | Keeps memory mapped until the last unmap | Fixes a crash after nested `vkMapMemory` |
| `wave128` | Larger thread size for more fragment shaders | HDR scene 21 to 27.5 fps |
| `tunesmall` | Autotuner also judges small render passes, A725 only | HDR scene 27 to 30 fps |
| `widerow` | Copies buffer rows one at a time when the pitch does not fit | Fixes wrong data with rows of 2 MiB or more |

Measured with one test app, FauxVkTest. No game or emulator has been tested yet.
Full numbers are in [docs/compatibility.md](docs/compatibility.md).

## Layout

| Path | Contents |
|---|---|
| `config.env` | Pinned Mesa commit, NDK, Android API level, patch sets in `fixed` and `next` |
| `requirements.txt` | Pinned Python build tools |
| `patches/` | One folder per patch set |
| `scripts/build.sh` | Fetch, patch, build, package |
| `scripts/package.py` | Writes the driver ZIP |
| `scripts/verify.py` | Checks the ZIP and library |
| `.github/workflows/build.yml` | GitHub Actions build |
| `docs/` | Install, test and compatibility notes |
| `research/` | Patch research and notes on other driver builds |

## Build

On GitHub, open **Actions**, choose **Build Turnip** and press **Run workflow**.
It also runs on every push to `main` that changes the build files or patches.

| Artifact | Contents |
|---|---|
| `turnip-26.3.2-baseline.zip` | Unpatched Mesa |
| `turnip-26.3.2-fixed.zip` | Mesa with every patch set in `FIXED_PATCH_SETS` |
| `turnip-26.3.2-next.zip` | The `fixed` sets plus every set in `NEXT_PATCH_SETS` |
| `details-baseline`, `details-fixed`, `details-next` | Build logs, checks, SHA-256, unstripped library |

The same script runs on x86_64 Linux with `bison`, `flex`, `glslang-tools`, `ninja`,
`pkg-config`, `unzip` and the packages in `requirements.txt`:

```bash
bash scripts/build.sh
VARIANT=fixed bash scripts/build.sh
```

`VARIANT` can also name one folder in `patches/`, or `try-<folder>` to add a folder on top
of the `fixed` set.

Mesa, the NDK and the Python packages are pinned. The Ubuntu packages are not; their
versions are recorded in the details artifact.

Mesa is distributed under the [MIT license](https://docs.mesa3d.org/license.html).
