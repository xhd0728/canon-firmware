#!/usr/bin/env bash
# Compile the 60D.111 Film OS module and wrap it in the official SD-card ZIP.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
build="$here/out/zh-cn"
mkdir -p "$build"

platform=60D.111
version=0.2.4
ml_commit=ed3e7c0dfacfdeaf3349dee73edf9e3621217462
font_commit=a85815a42757630ce188fdad368c2dfc444d4773
stock_name="M-Film-$version-camera-$platform.zip"
stock="$build/$stock_name"
ml_src="$build/magiclantern"
mod_src="$ml_src/modules/filmos"
font_url="https://raw.githubusercontent.com/google/fonts/$font_commit/ofl/notosanssc"
python="$(command -v "${PYTHON3:-python3}")"
arm_bin="${ARM_BINPATH:-$(dirname "$(command -v arm-none-eabi-gcc)")}"
arm_bin="$(cd "$arm_bin" && pwd)"
export PATH="$(dirname "$python"):$arm_bin:$PATH"
jobs="${JOBS:-4}"

download() {
    if [ ! -f "$2" ]; then
        curl -fsSL --retry 2 "$1" -o "$2.tmp"
        mv "$2.tmp" "$2"
    fi
}

check_hash() {
    local sum
    sum="$("$python" -c 'from hashlib import sha256; import sys; print(sha256(open(sys.argv[1], "rb").read()).hexdigest())' "$2")"
    if [ "$sum" != "$1" ]; then
        echo "unexpected SHA-256 for $2" >&2
        exit 1
    fi
}

test "$(tr -d ' \r\n' < "$here/../VERSION")" = "$version"
"$python" -c 'import docutils, fontTools, PIL; from distutils.spawn import find_executable'
download "https://github.com/HNGSeries/mfilm-canon-film-simulation/releases/download/v$version/$stock_name" "$stock"
download "$font_url/NotoSansSC%5Bwght%5D.ttf" "$build/NotoSansSC.ttf"
download "$font_url/OFL.txt" "$build/NOTO-SANS-SC-OFL.txt"
check_hash 26ab56faeb07122cfaf4fa071b11155085a34f4bd5e41bd2593be5967931f089 "$stock"
check_hash a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da "$build/NotoSansSC.ttf"
check_hash 1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9 "$build/NOTO-SANS-SC-OFL.txt"

if [ ! -d "$ml_src/.git" ]; then
    git init -q "$ml_src"
    git -C "$ml_src" remote add origin https://github.com/reticulatedpines/magiclantern_simplified.git
    git -C "$ml_src" fetch -q --depth=1 origin "$ml_commit"
    git -C "$ml_src" checkout -q --detach FETCH_HEAD
fi
test "$(git -C "$ml_src" rev-parse HEAD)" = "$ml_commit"

cp "$here"/fork/src/filmroll.{c,h} "$here/fork/src/filmhook.c" "$here"/filmos/fos*.{c,h} "$ml_src/src/"
printf '#define MFILM_VERSION "%s-zh-CN"\n' "$version" > "$ml_src/src/fos_version.h"
"$python" "$here/fork/apply_fork.py" "$ml_src" "$platform" --module

make_args=(-j"$jobs" FATAL_WARNINGS=y "ARM_BINPATH=$arm_bin" "READELF=$arm_bin/arm-none-eabi-readelf"
    "PYTHON=$python" "PYTHON3=$python")
if [ "$(uname -s)" = Darwin ]; then
    make_args+=("STAT_CMD=stat -f %N:%z")
fi
if ! make -C "$ml_src/platform/$platform" "${make_args[@]}" build/newlib-libm.a build/gcc-libgcc.a \
    > "$build/ml-libraries.log" 2>&1; then
    tail -50 "$build/ml-libraries.log" >&2
    exit 1
fi

mkdir -p "$mod_src"
cp "$here"/fork/module/{Makefile,README.rst} "$here"/fork/src/{filmroll.c,filmroll.h,filmos_mod.h} \
    "$here"/filmos/fos*.{c,h} "$ml_src/src/fos_version.h" "$mod_src/"
objects="filmroll.o fos_gfx.o fos_film.o fos_ui.o fos_shelf.o fos_pages.o fos_hud.o fos_print.o"
objects="$objects fos_dark.o fos_dev.o fos_lab.o fos_looks.o fos_jpeg.o"
if ! make -C "$mod_src" "${make_args[@]}" "FILMOS_PLATFORM=$platform" "FILMOS_OBJS=$objects" \
    > "$build/filmos-build.log" 2>&1; then
    tail -60 "$build/filmos-build.log" >&2
    exit 1
fi

module="$build/filmos.mo"
cp "$mod_src/build/filmos.mo" "$module"
arm-none-eabi-objcopy --wildcard --keep-global-symbol='__module_*' \
    --keep-global-symbol=filmos_key_used --keep-global-symbol=filmos_menu_open \
    --keep-global-symbol=filmos_overlays "$module"
arm-none-eabi-objcopy --wildcard --remove-section='.ARM.exidx*' --remove-section='.rel.ARM.exidx*' \
    --remove-section='.ARM.extab*' --remove-section='.rel.ARM.extab*' "$module"

unzip -p "$stock" ML/data/FOSFONT.BIN > "$build/FOSFONT-stock.BIN"
unzip -p "$stock" ML/data/FOSFILMS.BIN > "$build/FOSFILMS-stock.BIN"
"$python" "$here/filmos/tools/mkfont_zh.py" "$build/FOSFONT-stock.BIN" "$build/NotoSansSC.ttf" "$build/FOSFONT.BIN"
"$python" "$here/filmos/tools/catalog_zh.py" "$build/FOSFILMS-stock.BIN" "$build/FOSFILMS.BIN"

out="${1:-$here/../out/M-Film-$version-camera-$platform-zh-CN.zip}"
mkdir -p "$(dirname "$out")"
"$python" "$here/filmos/tools/package_60d_zh.py" "$stock" "$module" "$build/FOSFONT.BIN" \
    "$build/FOSFILMS.BIN" "$build/NOTO-SANS-SC-OFL.txt" "$here/CAMERA-README.zh-CN.txt" "$out"
