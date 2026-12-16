import json
import os
import re
import struct
import sys
import zipfile

LIBRARY = "libvulkan_freedreno.so"
ALLOWED_DEPENDENCIES = {
    "libc.so",
    "libcutils.so",
    "libdl.so",
    "libhardware.so",
    "liblog.so",
    "libm.so",
    "libnativewindow.so",
    "libsync.so",
    "libz.so",
}
REQUIRED_META = (
    "schemaVersion",
    "name",
    "author",
    "packageVersion",
    "vendor",
    "driverVersion",
    "minApi",
    "libraryName",
)
SHT_DYNAMIC = 6
SHT_DYNSYM = 11
DT_NEEDED = 1
DT_SONAME = 14


def parse_elf(data):
    if data[:6] != b"\x7fELF\x02\x01":
        raise SystemExit("FAIL: not a 64-bit little-endian ELF file")
    file_type, machine = struct.unpack_from("<HH", data, 16)
    offset, = struct.unpack_from("<Q", data, 40)
    size, count = struct.unpack_from("<HH", data, 58)
    sections = [struct.unpack_from("<IIQQQQIIQQ", data, offset + i * size) for i in range(count)]

    def string(table, index):
        start = sections[table][4] + index
        return data[start:data.index(b"\0", start)].decode()

    needed, soname, exports = [], None, set()
    for _, kind, _, _, start, length, link, _, _, _ in sections:
        if kind == SHT_DYNAMIC:
            for pos in range(start, start + length, 16):
                tag, value = struct.unpack_from("<qQ", data, pos)
                if tag == DT_NEEDED:
                    needed.append(string(link, value))
                elif tag == DT_SONAME:
                    soname = string(link, value)
        elif kind == SHT_DYNSYM:
            for pos in range(start, start + length, 24):
                name, _, _, section = struct.unpack_from("<IBBH", data, pos)
                if name and section:
                    exports.add(string(link, name))
    return file_type, machine, needed, soname, exports


def main(zip_path):
    env = os.environ
    failures = []

    def check(passed, text):
        print(f"{'PASS' if passed else 'FAIL'}: {text}")
        if not passed:
            failures.append(text)

    with zipfile.ZipFile(zip_path) as archive:
        check(sorted(archive.namelist()) == sorted(["meta.json", LIBRARY]),
              f"ZIP root holds only meta.json and {LIBRARY}")
        meta = json.loads(archive.read("meta.json"))
        library = archive.read(LIBRARY)

    missing = [key for key in REQUIRED_META if key not in meta]
    check(not missing, f"meta.json has all required fields {missing or ''}".rstrip())
    check(meta.get("libraryName") == LIBRARY, "meta.json names the library in the ZIP")
    check(bool(re.fullmatch(r"\d+\.\d+\.\d+(-.+)?", meta.get("driverVersion", ""))),
          f"driverVersion format: {meta.get('driverVersion')}")

    file_type, machine, needed, soname, exports = parse_elf(library)
    check(file_type == 3 and machine == 183, "library is an AArch64 shared object")
    check(soname == LIBRARY, f"SONAME: {soname}")
    unexpected = sorted(set(needed) - ALLOWED_DEPENDENCIES)
    check(not unexpected, f"dependencies: {', '.join(needed)}")
    check("HMI" in exports, "exports the Android Vulkan HAL symbol HMI")

    version = f"Mesa {env['MESA_VERSION']} (git-{env['MESA_COMMIT'][:10]})"
    check(version.encode() in library, f"library reports {version}")
    check(b"FD725\0" in library, "library contains the FD725 device entry")

    if failures:
        raise SystemExit(f"{len(failures)} check(s) failed")


if __name__ == "__main__":
    main(*sys.argv[1:])
