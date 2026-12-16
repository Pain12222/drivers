# Driver research

Inspected 2026-12-16. "Not checked" means unknown.

## This project: `fixed-v5`

Base: Mesa 26.3.2 (`959338a325`), NDK r29, API 35, KGSL.

| Patch set | Source | Area | Measured |
|---|---|---|---|
| `udiv` | Upstream `fa252c1c966`, `6259aefccde` (MR 44365) | NIR, IR3 | `core.compute_udiv` passes |
| `submit` | This repository | KGSL submission | `stress.many_command_buffers_one_submit` passes |
| `nestedmap` | This repository | Memory mapping | `compat.nested_map` passes |
| `wave128` | This repository | IR3 thread size, A7xx gen1 | HDR 21.4 to 27.5 fps |
| `tunesmall` | This repository | GMEM/SYSMEM autotuner, chip `0x07030002` | HDR 27.3 to 30.4 fps |
| `widerow` | This repository | Buffer and image copies | `core.copy_wide_row_length` passes |

No patch changes the list of Vulkan extensions.

## Tried and not used

| Change | Result |
|---|---|
| Compressed swapchain usage bit | No change in HDR or pipeline barriers |
| Autotuner GMEM cost factor 11 to 10 | No change in HDR |
| `TU_DEBUG=sysmem` | No change in HDR |
| `TU_DEBUG=gmem` | HDR 21.4 to 24.0 fps unpatched, 27.3 to 30.3 fps with `wave128`; not forced, to leave other render passes alone |
| 6 texture fetches in flight instead of 8 | HDR GPU passes about 1 ms slower, two runs against one |

## HDR scene analysis

GPU trace at 3840x2160: scene pass about 4 ms, two fullscreen blur passes about 20 ms
each before `wave128` and about 15 ms with `wave128` and `tunesmall`. The blur shaders use
13 full registers and 25 texture samples.

## Open ideas, untested

1. Mesa MR 45752, A7xx gen1 fixes.
2. Early preamble off for A7xx gen1.
3. Scalar predicates off for A7xx gen1.
4. Mesa `8d91b02391e`, descriptor prefetch limit per GPU.
5. KGSL maximum power constraint.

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
| Checks | 106 of 114; fails 32-bit and 16-bit division and the 4096 command buffer check |
| Known crashes | Compute N-body scene crashed in 3 of 3 rounds |
| Benchmarks | HDR 21.5 fps. Pipeline barriers 266 fps, with frames queued past screen refresh |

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
