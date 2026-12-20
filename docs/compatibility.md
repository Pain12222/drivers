# Compatibility report

Measured 2026-12-16.

## Device

| Item | Value | Source |
|---|---|---|
| Phone | POCO F5 (`23049PCD8I`), Android 15, HyperOS | Owner |
| GPU | Adreno (TM) 725 | Vulkan Hardware Capability Viewer |
| `deviceID` | `0x07030002` | Vulkan Hardware Capability Viewer |
| System driver | Qualcomm `512.615.95`, Vulkan 1.1 | Vulkan Hardware Capability Viewer, FauxVkTest |

## Status

| Check | Status |
|---|---|
| `0x07030002` listed as `FD725` in Mesa 26.3.2 | Confirmed in source |
| Build for Android arm64 and package checks | Pass |
| Driver loads on the phone | Confirmed, Turnip `Mesa 26.3.2`, Vulkan 1.4 |
| Winlator, emulators, games | Not tested |

## FauxVkTest checks

| Driver | Passed | Check runs | App version |
|---|---|---|---|
| System | 75 of 106 | 1 | 1.36 |
| Turnip, unpatched | 106 or 107 of 114 | 10 | 1.38 |
| `fixed-v4` | 110 of 114 | 1 | 1.38 |
| `fixed-v5` | 111 of 114 | 1 | 1.38 |

The system driver run used an older app version, so it has eight checks fewer.

Not passing on `fixed-v5`:

| Check | Result | Note |
|---|---|---|
| `atomic.int64_buffer`, `depth.bias_float`, `wsi.present_wait` | Unsupported | Feature not offered |

`core.copy_wide_row_length` fails on `fixed-v4`, unpatched Turnip and the system driver, and
passes on `fixed-v5`.

`stress.tess_mixed_levels` passed in that run but fails now and then. It failed in 2 of 10
runs on unpatched Turnip.

`next` passed 111 of 114 in one FauxVkTest check run, before `noscalarpred` and `lightsmall`.
A later run of the build with both (117 checks, newer app) reported no problems: 32 features
passed, 53 are not checked by the app.

## Vulkan CTS

Run with DriverLab 0.3.0 and vulkan-cts 1.4.7.1. These are selections, not a conformance run.

| Selection | Driver | Passed | Failed | Crashed | Not supported |
|---|---|---|---|---|---|
| Rendering basics, 16,300 tests | `fixed` | 9967 | 0 | 0 | 6333 |
| Rendering basics, 16,300 tests | `next` | 9967 | 0 | 0 | 6333 |
| Dynamic state, fragment operations, geometry, memory, multiview, tessellation, UBO: 22,578 tests | `next` | 16452 | 0 | 1 | 6125 |
| Rendering basics, 16,300 tests | `next` with `noscalarpred` | 9967 | 0 | 0 | 6333 |
| Compute, GLSL, GraphicsFuzz, clipping, conditional rendering, depth, descriptor indexing, dynamic state, fragment operations, geometry, image processing: 100,734 tests | `next` with `noscalarpred` | 25126 | 0 | 0 | 75608 |
| Rendering basics, 16,300 tests | `next` with `lightsmall` | 9967 | 0 | 0 | 6333 |
| Render passes and rasterization: 96,706 tests | `next` with `noscalarpred` and with `lightsmall` | 53768 | 201 | 22 | 42715 |

The crash is `memory.device_memory_report.external_memory.import_and_unimport_android_hardware_buffer`.
It also ends with SIGKILL on the system driver, `fixed` and WinNative.

The `samplers_199` descriptor limit tests (fast linked library, monolithic compute, pipeline
library) fail on `fixed` and pass on `next`.

The 201 failures and 22 GPU hangs (device lost) are all in `fragment_density_map` (172 failed, 22 lost),
`custom_resolve` (28) and one `local_read` test. Both builds give the same counts. The old `fixed` build
fails the same 72 and hangs on the same 8 in the 2,777 tests of those areas, so they were there before
`noscalarpred` and `lightsmall`. Which tests hang or fail inside a hang changes between runs.

The `fixed` driver used in DriverLab was not identified by version. The 22,578 test run was
before `noscalarpred`; the runs after it used builds with an identical library.

## DriverLab speed test

Three rounds per scene, one driver against another in the same run.

| Scene | `next` before `noscalarpred` | with `noscalarpred` | `next` with early preambles off |
|---|---|---|---|
| Compute maths | 34.6 fps | 49.3 fps | 34.6 fps |
| Many triangles | 121 fps | 118 fps | 131 fps against 134 |

With `lightsmall`, many triangles ran at about 287 fps against about 140 fps for `noscalarpred` in
back to back runs, and 243 against 118 in the full 10 scene test. The cause was `tunesmall`: the
autotuner picked tiled rendering for a one draw pass of a million triangles, which shades every
vertex twice. Forcing system memory (`TU_DEBUG=sysmem`) gave 223 fps and turning off `tune_small`
gave 198 fps. The HDR scene stayed at 30 fps (33.0 ms) and the other FauxVkTest scenes did not change.

Draw calls, shader setup and the picture check did not change. WinNative 1.19-b measured
49.3 fps in compute maths in an earlier run and the system driver 79.8 fps. In many triangles
WinNative was ahead of `next` by about 56% and the system driver by 83%; that gap is open.

In one Switch emulator game, the overlay showed about 1.2 to 1.3 GB of RAM with
`noscalarpred` and 1.5 to 2 GB without, with similar performance. This is one reading by hand
and the cause is not known.

## FauxVkTest benchmark

Frames per second, from the typical frame time of three rounds.

| Scene | System | Unpatched | `fixed-v4` |
|---|---|---|---|
| HDR, 3840x2160 | 36.5 | 21.4 | 30.4 |
| Order-independent transparency | 30.0 | 30.1 | 30.1 |
| Subpasses | 70 | 118 | 118 |
| Pipeline barriers | 118 | 118 | 118 |
| Compute N-body | 84 | 63 | 76 |

- About 118 fps and 89 fps are screen refresh pacing, not GPU speed.
- N-body swings between about 55 and 90 fps on the same driver. Do not compare it.
- The `fixed-v4` column was measured on a build with an identical library.
- `fixed-v5` adds only the wide row copy change.
- `next` and `fixed-v5` run back to back gave the same result in every scene: HDR 30.2 to
  30.4 fps, transparency 28.7 to 28.9 fps, subpasses and pipeline barriers 118 fps.

## Limits

- `tunesmall` does not affect DXVK or VKD3D-Proton, so those games should not expect the
  step from 27 to 30 fps measured in the HDR scene.
- Only apps that load custom drivers can use the package. Normal Android games cannot.
- The library is built for Android API 35.
- Winlator variants that run a glibc userspace need a different build of Turnip.
- Only the Adreno 725 has been tested.
- `submit` can split a submission inside a suspended render pass when it has more than
  512 IBs. This has not been tested.
- `widerow` also changes image-to-buffer copies with rows of 4 MiB or more. No check covers
  that direction.
