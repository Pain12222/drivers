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
- `fixed-v5` adds only the wide row copy change and has not been benchmarked.

## Limits

- Only apps that load custom drivers can use the package. Normal Android games cannot.
- The library is built for Android API 35.
- Winlator variants that run a glibc userspace need a different build of Turnip.
- Only the Adreno 725 has been tested.
- `submit` can split a submission inside a suspended render pass when it has more than
  512 IBs. This has not been tested.
- `widerow` also changes image-to-buffer copies with rows of 4 MiB or more. No check covers
  that direction.
