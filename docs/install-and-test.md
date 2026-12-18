# Install and test on the POCO F5

## Install

1. Download `turnip-26.3.2-next.zip` from
   [Releases](https://github.com/Pain12222/drivers/releases). Do not extract it.
2. Copy it to the phone.
3. In an app that supports custom drivers, open its GPU driver settings and import the ZIP.
   In Winlator builds that support it: container settings, Graphics Driver, import driver.
4. Select the imported driver for one container or game.

If a game misbehaves with `next`, use `next-v1` or `fixed-v5` from the same page and report which game.

This changes only that app. HyperOS system libraries are not touched. To go back,
select the system driver again.

## Confirm the driver is in use

An app silently falling back to the system driver looks like a working install, so check:

- Winlator: add the environment variable `DXVK_HUD=devinfo,fps`. The overlay must show
  a Turnip driver with Mesa 26.3.2, not Qualcomm `512.615`.
- Emulators: check the driver name and version shown in the GPU driver screen or log.

## Test

For each app, compare the system driver with this build:

1. Use the same game, scene and settings.
2. Let the phone cool between runs and keep the charger state the same.
3. Run three times and record every result.

Record:

| App and version | Game or test | Driver | Run 1 | Run 2 | Run 3 | Visual problems |
|---|---|---|---|---|---|---|
| | | | | | | |

For a crash or black screen, also note the app, the game and the last thing on screen.

## Change Turnip settings for a test

With USB debugging on, settings can be changed from a PC without rebuilding:

```bash
adb shell setprop debug.mesa.tu.debug gmem,startup
adb shell am force-stop <app package>
adb logcat -s TU
```

Clear it afterwards with `adb shell "setprop debug.mesa.tu.debug ''"`.
