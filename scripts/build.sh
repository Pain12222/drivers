#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
set -a
source "$root/config.env"
set +a
export VARIANT="${VARIANT:-baseline}"
DRIVER_ZIP="turnip-$MESA_VERSION-$VARIANT.zip"

work="$root/work"
out="$root/out"
rm -rf "$out" "$work/mesa" "$work/build"
mkdir -p "$out/logs" "$out/symbols" "$work/pkgconfig"

ndk="$work/android-ndk-$NDK_VERSION"
if [ ! -d "$ndk" ]; then
    archive="$work/android-ndk-$NDK_VERSION-linux.zip"
    curl -fsSL --retry 4 -o "$archive" \
        "https://dl.google.com/android/repository/android-ndk-$NDK_VERSION-linux.zip"
    echo "$NDK_SHA1  $archive" | sha1sum -c -
    unzip -q "$archive" -d "$work"
    rm "$archive"
fi
toolchain="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin"

git init -q "$work/mesa"
git -C "$work/mesa" fetch -q --depth=1 "$MESA_REPO" "$MESA_COMMIT"
git -C "$work/mesa" checkout -q --detach FETCH_HEAD
test "$(git -C "$work/mesa" rev-parse HEAD)" = "$MESA_COMMIT"
test "$(cat "$work/mesa/VERSION")" = "$MESA_VERSION"
grep -q "chip_id=$GPU_CHIP_ID" "$work/mesa/src/freedreno/common/freedreno_devices.py"
SOURCE_DATE_EPOCH="$(git -C "$work/mesa" log -1 --format=%ct)"
export SOURCE_DATE_EPOCH

if [ "$VARIANT" != baseline ]; then
    case "$VARIANT" in
        fixed) patch_sets="$FIXED_PATCH_SETS" ;;
        next) patch_sets="$FIXED_PATCH_SETS $NEXT_PATCH_SETS" ;;
        try-*) patch_sets="$FIXED_PATCH_SETS $NEXT_PATCH_SETS ${VARIANT#try-}" ;;
        *) patch_sets="$VARIANT" ;;
    esac
    for patch_set in $patch_sets; do
        for patch in "$root/patches/$patch_set"/*.patch; do
            git -C "$work/mesa" apply --verbose "$patch"
            sha256sum "$patch" | sed "s|$root/||" >> "$out/logs/patches.txt"
        done
    done
fi

cat > "$work/pkgconfig/zlib.pc" <<EOF
Name: zlib
Description: zlib from the Android NDK
Version: 1.2.3
Libs: -lz
EOF

cat > "$work/android-aarch64.ini" <<EOF
[binaries]
ar = '$toolchain/llvm-ar'
c = ['$toolchain/aarch64-linux-android$ANDROID_API-clang']
cpp = ['$toolchain/aarch64-linux-android$ANDROID_API-clang++', '-fno-exceptions', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables', '--start-no-unused-arguments', '-static-libstdc++', '--end-no-unused-arguments']
c_ld = 'lld'
cpp_ld = 'lld'
strip = '$toolchain/llvm-strip'
pkg-config = ['env', 'PKG_CONFIG_LIBDIR=$work/pkgconfig', 'pkg-config']

[host_machine]
system = 'android'
cpu_family = 'aarch64'
cpu = 'armv8'
endian = 'little'
EOF

{
    echo "meson $(meson --version)"
    echo "ninja $(ninja --version)"
    echo "flex $(flex --version)"
    bison --version | sed -n 1p
    glslangValidator --version | sed -n 1p
    "$toolchain/aarch64-linux-android$ANDROID_API-clang" --version | sed -n 1p
} > "$out/logs/tools.txt"

trap 'cp "$work/build/meson-logs/meson-log.txt" "$out/logs/" 2>/dev/null || true' EXIT

meson setup "$work/build" "$work/mesa" \
    --cross-file "$work/android-aarch64.ini" \
    --wrap-mode=nodownload \
    -Dbuildtype=release \
    -Dplatforms=android \
    -Dplatform-sdk-version="$ANDROID_API" \
    -Dandroid-stub=true \
    -Dandroid-libbacktrace=disabled \
    -Degl=disabled \
    -Dgallium-drivers= \
    -Dvulkan-drivers=freedreno \
    -Dfreedreno-kmds=kgsl

meson compile -C "$work/build" --ninja-args=-k0

built="$work/build/src/freedreno/vulkan/libvulkan_freedreno.so"
cp "$built" "$out/symbols/libvulkan_freedreno.so"
"$toolchain/llvm-strip" --strip-unneeded -o "$out/libvulkan_freedreno.so" "$built"

python3 "$root/scripts/package.py" "$out/libvulkan_freedreno.so" "$out/$DRIVER_ZIP"
python3 "$root/scripts/verify.py" "$out/$DRIVER_ZIP" | tee "$out/logs/verify.txt"
(cd "$out" && sha256sum "$DRIVER_ZIP" libvulkan_freedreno.so) > "$out/logs/sha256.txt"
cp "$root/config.env" "$root/requirements.txt" "$out/logs/"
