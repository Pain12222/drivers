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

## `next`: commits taken from Mesa `main`

Applied on top of the `fixed` sets, in merge order. "Adjusted" means edited by hand to apply
to 26.3.2.

| Commit | Change |
|---|---|
| `45abb7cedbf` | util: add util_set_current_thread_full_affinity |
| `afe1e0d5026` | vulkan: don't let the queue submit thread inherit a pinned affinity |
| `af60682ce52` | tu: modify hull shader programming |
| `9bcbe597503` | driconf: Allow ranges to match a single value |
| `d964945505d` | driconf: Support "application_versions" attribute on <engine> |
| `a799b0baca9` | tu: Apply tu_enable_ssbo_emulation workaround to all UE5 games |
| `a1e9f888421` | tu/kgsl: Fix BDA capture/replay failures due to deferred VA frees |
| `f0bc8697b53` | tu: Mark signed 4x8 integer dot products as accelerated |
| `e14789a70e3` | tu: Report unsigned and mixed 4x8 dot acceleration with dp4acc |
| `2fae1d0db80` | tu: Add QCTDD08049535_numnonposvar_alignment for a7xx gen1/gen2 |
| `8a494f248a7` | tu: Emit pending flushes when ending a command buffer in a s/r chain |
| `5c5c6eeca9b` | freedreno/fdl: Name the descriptor dwords used by texel/ssbo emulation |
| `a84e5bacf90` | tu: Read SSBO and texel buffer sizes from descriptor memory without resbase |
| `73196ec50b0` | tu: Allow texel buffer and SSBO emulation on a6xx |
| `cc656a6ce1e` | tu: Avoid 32B rollover only for BOs which may be submitted as IB1 |
| `df911094d36` | tu/kgsl: Actually pass KGSL_MEMFLAGS_FORCE_32BIT to the kernel |
| `650e49e4f5f` | tu: Enable uniformAndStorageBuffer{8,16}BitAccess when supported |
| `55cfd6e78cb` | tu, ir3: Enable storagePushConstant{8,16} |
| `39ab13b6159` | tu: make all descriptor sets available to vkd3d-proton |
| `2860cb49867` | ir3: don't align preamble allocs to const_upload_unit |
| `b10b47de3d9` | tu/kgsl: Fall back to a 256 GiB VA size without KGSL_PROP_GPU_VA64_SIZE |
| `8d91b02391e` | ir3: Set the descriptor prefetch limit per GPU and per stage (adjusted) |
| `a22d259f797` | vulkan/queue: use COMMAND scope for single-batch submits without waits |
| `a58e5881f5c` | tu: Enable SSBO emulation for Memories in Orbit and Uncharted 4 |
| `0bcc50d880b` | tu: Emit GPU-patched vis stream packets into IB2s |
| `9f257897587` | tu,freedreno: Move CS workgroup tile height to an ir3 helper |
| `38c71656bed` | tu,freedreno: Speed up 3D image writes in CS by disabling Z-first |
| `be1c90639d6` | tu,freedreno: Align compute workgroup tiles to UBWC macrotiles |
| `cd5f847eca2` | freedreno/ir3: use disk_cache_get_function_identifier |
| `c8135a28a45` | tu: Actually advertise VK_EXT_pipeline_robustness |
| `c6032750c90` | ir3/a7xx: Add and handle QCTDD11168486_ep_ldc_k_sync quirk (adjusted) |
| `905c83903d3` | ir3: only fuse imad24 if the imul24 is only used by iadd |
| `35043582a93` | ir3: fuse umad24 |
| `7a43431e65f` | tu: Enable generic clear on all A7XX |
| `71b1ea63617` | ir3/cf: only fold when all uses convert to the same size |
| `51310ddae8b` | ir3: Implement QCTDD07824087 quirk on a7xx gen1 |
| `34ac5bb887d` | tu: Always use linear fragment shading rate attachments on a7xx gen1 |
| `b3068ad7f04` | tu: Use SUBPASS_FENCE only on a7xx gen2+ |
| `c0eb605afdf` | ir3/sched: order kills after bary.f's with DAG edges (adjusted) |
| `7578f49e1fd` | ir3: allow (ei) in non-start blocks in uniform control flow |
| `f657bc3863a` | tu: Lower optimalBufferCopy{Offset,RowPitch}Alignment |
| `fed7931e682` | vulkan: Insert missing free() calls when some build stages fail |
| `d1ceff6dccc` | ir3: Add missing icsel_eqz to lower_bit_size. |
| `38c54aa8e5b` | vulkan/runtime: Fix missing init/cleanup for swapchain_name_mtx |
| `7b1b1c65dbb` | vulkan/runtime: Move mutex inits after vk_device_memory_report_init failure point |
| `f84b957e776` | vulkan/runtime: Check hash table creation in vk_meta_device_init |
| `a1715ff7609` | tu: Skip dynamic descriptor copies on purely static binds |
| `cc3586074d5` | tu/lrz: Disable LRZ write when FS reads input attachments |

Also in `next`: `noscalarpred` sets `has_scalar_predicates = False` for A7xx gen1. WinNative does the
same and reports glitches and compute hangs without it; on this phone it moved compute maths
from 34.6 to 49.3 fps.

Also in `next`: `lightsmall` counts the vertices of each render pass and, together with `tunesmall`, only
lets the autotuner judge small passes of 4096 vertices or fewer. Instances are not counted.

Left out: `dbb6d6d963c`, `d30ddc5d29a` and `4381ad6ffc6` need newer NIR compiler options,
`9e285a37f99` needs a newer ir3 scheduler, and `c3e169feaed` only changes the msm DRM path.

## Tried and not used

| Change | Result |
|---|---|
| Compressed swapchain usage bit | No change in HDR or pipeline barriers |
| Autotuner GMEM cost factor 11 to 10 | No change in HDR |
| `TU_DEBUG=sysmem` | No change in HDR |
| `TU_DEBUG=gmem` | HDR 21.4 to 24.0 fps unpatched, 27.3 to 30.3 fps with `wave128`; not forced, to leave other render passes alone |
| 6 texture fetches in flight instead of 8 | HDR GPU passes about 1 ms slower, two runs against one |
| Early preamble off for A7xx gen1 | No change in compute maths or many triangles |

## HDR scene analysis

GPU trace at 3840x2160: scene pass about 4 ms, two fullscreen blur passes about 20 ms
each before `wave128` and about 15 ms with `wave128` and `tunesmall`. The blur shaders use
13 full registers and 25 texture samples.

## Open ideas, untested

1. Mesa MR 45752, A7xx gen1 fixes.
2. Count instances in `lightsmall`.
3. KGSL maximum power constraint.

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
