# Turnip driver for POCO F5 (Adreno 725)

AdrenoTools-compatible Turnip builds for Winlator and emulators. No root needed.

The current build is a baseline: Mesa 26.3.2 with no patches.

## Layout

| Path | Contents |
|---|---|
| `config.env` | Pinned Mesa commit, NDK and Android API level |
| `requirements.txt` | Pinned Python build tools |
| `scripts/build.sh` | Fetch, build, package |
| `scripts/package.py` | Writes the driver ZIP |
| `scripts/verify.py` | Checks the ZIP and library |
| `.github/workflows/build.yml` | GitHub Actions build |
| `docs/` | Install, test and compatibility notes |
| `research/` | Notes on other driver builds |

## Build

On GitHub, open **Actions**, choose **Build Turnip baseline** and press **Run workflow**.
It also runs on every push to `main` that changes the build files.

A successful run has three downloads:

| Artifact | Contents |
|---|---|
| `turnip-26.3.2-baseline.zip` | The driver to install |
| `build-logs` | Build log, meson log, tool versions, checks, SHA-256 |
| `symbols` | Unstripped library for reading crash traces |

The same script runs on x86_64 Linux with `bison`, `flex`, `glslang-tools`, `ninja`,
`pkg-config`, `unzip` and the packages in `requirements.txt`:

```bash
bash scripts/build.sh
```

Mesa, the NDK and the Python packages are pinned. The Ubuntu packages are not; their
versions are recorded in `build-logs`.
