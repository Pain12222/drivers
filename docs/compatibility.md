# Compatibility report

## Device

| Item | Value | Source |
|---|---|---|
| Phone | POCO F5 (`23049PCD8I`), Android 15, HyperOS | Owner |
| GPU | Adreno (TM) 725 | Vulkan Hardware Capability Viewer |
| `deviceID` | `0x07030002` | Vulkan Hardware Capability Viewer |
| System driver | Qualcomm `512.615.95` | Vulkan Hardware Capability Viewer |

## Mesa 26.3.2 (`959338a325`)

| Check | Status |
|---|---|
| `0x07030002` listed as `FD725` in `freedreno_devices.py` | Confirmed in source |
| Build for Android arm64 | Not run yet |
| Package checks (`scripts/verify.py`) | Not run yet |
| Driver loads on the phone | Not tested |
| Rendering and performance | Not tested |

A source entry means Mesa knows the GPU. It does not show that games render correctly.

## Limits

- Only apps that load custom drivers can use the package. Normal Android games cannot.
- The library is built for Android API 35.
- Winlator variants that run a glibc userspace need a different build of Turnip.
