import json
import os
import sys
import time
import zipfile

LIBRARY = "libvulkan_freedreno.so"


def main(library_path, zip_path):
    env = os.environ
    meta = {
        "schemaVersion": 1,
        "name": f"Turnip {env['MESA_VERSION']} baseline",
        "description": f"Unmodified Mesa {env['MESA_VERSION']} ({env['MESA_COMMIT'][:10]})",
        "author": "Mesa",
        "packageVersion": env["PACKAGE_VERSION"],
        "vendor": "Mesa",
        "driverVersion": env["MESA_VERSION"],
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
