# Driver research

Inspected 2026-12-16. Nothing here is merged. "Not checked" means unknown.

## WinNative Turnip 1.19-b

| Field | Value |
|---|---|
| Source | https://github.com/WinNative-Emu/Drivers (`c71f600`) |
| Mesa | `30da39187d`, 26.3.0-devel; already contained in 26.3.2 |
| NDK | r26d, `minApi` 29 |
| ZIP SHA-256 | `1a4fbae36c0062826b93179e99be00b3679b945dcd7fc7b062ba1db54e3cf55c` |
| GPU targets | A6xx, A7xx, A8xx |
| IR3 | A7xx gen1 (A725): early preamble and scalar predicates off |
| GMEM/SYSMEM | Autotuner bandwidth factor 11 changed to 10 |
| Android | AIMapper gralloc, UBWC swapchain usage bit, UBWC detection without `gmsm` |
| Memory, Vulkan extensions | Not checked beyond the scripts above |
| Known rendering bugs | Not checked |
| Benchmarks | Owner saw a better score in some tests; numbers not recorded yet |

## StevenMXZ Adreno-Tools-Drivers (A7xx variant)

| Field | Value |
|---|---|
| Source | https://github.com/StevenMXZ/Adreno-Tools-Drivers (`1d4a3f2`) |
| Mesa | Latest `main` unless `MESA_COMMIT` is set |
| NDK | r29, `minApi` 28 |
| IR3 | Mesa MR 45752: A7xx gen1 descriptor prefetch, QCTDD07073560, `alias.tex` GPR fixes |
| Vulkan | Experimental RE Engine workarounds for A6xx and A7xx gen1 |
| Android | Same three gralloc and UBWC changes as above |
| Benchmarks | None recorded |

MR 45752: https://gitlab.freedesktop.org/mesa/mesa/-/merge_requests/45752.
Its commits were not found in Mesa `main` (`c13ab2b3e7`).

## Other sources

| Source | State |
|---|---|
| Palazos/Adreno-Tools-Custom-Drivers | No source in the repository; release ZIPs 26.2.0 and 25.1.0 not inspected |
| K11MCH1/AdrenoToolsDrivers | Emulator usage guides; binaries not inspected |
| bylaws/AdrenoToolsDrivers | Repository not found |

## Candidate patches, to build one at a time

1. MR 45752.
2. Early preamble off for A7xx gen1.
3. Scalar predicates off for A7xx gen1.
4. UBWC swapchain usage bit.
5. Autotuner bandwidth factor.
