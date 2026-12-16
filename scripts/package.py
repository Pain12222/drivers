import json
import os
import sys
import time
import zipfile

LIBRARY = "libvulkan_freedreno.so"


def main(library_path, zip_path):
    env = os.environ
    version, variant = env["MESA_VERSION"], env["VARIANT"]
    source = f"Mesa {version} ({env['MESA_COMMIT'][:10]})"
    meta = {
        "schemaVersion": 1,
        "name": f"Turnip {version} {variant}",
        "description": f"Unmodified {source}" if variant == "baseline" else f"{source} plus {variant} patches",
        "author": "Pain12222",
        "packageVersion": env["PACKAGE_VERSION"],
        "vendor": "Mesa",
        "driverVersion": version,
        "minApi": int(env["ANDROID_API"]),
        "libraryName": LIBRARY,
    }
    with open(library_path, "rb") as f:
        library = f.read()

    date = time.gmtime(int(env["SOURCE_DATE_EPOCH"]))[:6]
    with zipfile.ZipFile(zip_path, "w") as archive:
        for name, data in (("meta.json", json.dumps(meta, indent=2) + "\n"), (LIBRARY, library)):
            info = zipfile.ZipInfo(name, date)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data, compresslevel=9)


if __name__ == "__main__":
    main(*sys.argv[1:])
