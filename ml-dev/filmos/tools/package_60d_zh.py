"""Make the EOS 60D Chinese ZIP from a verified v0.2.4 camera release."""

import argparse
import copy
import hashlib
import re
import subprocess
import zipfile
from pathlib import Path


STOCK_SHA256 = "26ab56faeb07122cfaf4fa071b11155085a34f4bd5e41bd2593be5967931f089"
MODULE = "ML/modules/filmos.mo"
SYMBOLS = "ML/modules/60D_111.sym"
FONT = "ML/data/FOSFONT.BIN"
CATALOGUE = "ML/data/FOSFILMS.BIN"


def inspect_module(readelf, module, symbols):
    details = subprocess.check_output([readelf, "-hSWAs", module], text=True)
    if not re.search(r"Type:\s+REL\b", details) or not re.search(r"Machine:\s+ARM\b", details):
        raise ValueError("expected a relocatable ARM module")
    if re.search(r"\.ARM\.ex(?:idx|tab)", details):
        raise ValueError("unwind sections are unsupported by the camera loader")
    if not re.search(r"Tag_CPU_arch:\s+v5TE\b", details):
        raise ValueError("expected ARMv5TE")

    core = {line.split()[1] for line in symbols.decode("ascii").splitlines() if line.strip()}
    undefined = set()
    defined = set()
    for line in details.splitlines():
        fields = line.split()
        if len(fields) >= 8 and fields[0].endswith(":") and fields[0][:-1].isdigit():
            if fields[4] in ("GLOBAL", "WEAK"):
                (undefined if fields[6] == "UND" else defined).add(fields[7])
    expected = {"__module_info_filmos", "filmos_key_used", "filmos_menu_open", "filmos_overlays"}
    if not expected <= defined or undefined - core or defined & core:
        raise ValueError(f"module exports missing {sorted(expected - defined)}, "
                         f"imports missing {sorted(undefined - core)}, "
                         f"conflicting symbols {sorted(defined & core)}")
    print(f"{len(undefined)} module imports resolve to the official 60D symbol table")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path)
    parser.add_argument("module", type=Path)
    parser.add_argument("font", type=Path)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("font_license", type=Path)
    parser.add_argument("chinese_readme", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--readelf", default="arm-none-eabi-readelf")
    args = parser.parse_args()
    if hashlib.sha256(args.stock.read_bytes()).hexdigest() != STOCK_SHA256:
        parser.error("the input ZIP is not the official v0.2.4 EOS 60D 1.1.1 package")

    changes = {MODULE: args.module, FONT: args.font, CATALOGUE: args.catalogue}
    additions = {
        "M-FILM-README.zh-CN.txt": args.chinese_readme,
        "NOTO-SANS-SC-OFL.txt": args.font_license,
    }
    temporary = args.output.with_suffix(".zip.tmp")
    with zipfile.ZipFile(args.stock) as source:
        inspect_module(args.readelf, args.module, source.read(SYMBOLS))
        if not (set(changes) <= set(source.namelist()) and not (set(additions) & set(source.namelist()))):
            raise ValueError("unexpected paths in the stock archive")
        font = args.font.read_bytes()
        stock_font = source.read(FONT)
        if not font.startswith(stock_font + b"FOSC"):
            raise ValueError("expected the stock font with a Chinese glyph trailer")
        try:
            with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as output:
                for item in source.infolist():
                    data = changes[item.filename].read_bytes() if item.filename in changes else source.read(item)
                    output.writestr(copy.copy(item), data)
                for name, path in additions.items():
                    output.writestr(name, path.read_bytes())
            with zipfile.ZipFile(temporary) as output:
                bad = output.testzip()
                if bad:
                    raise ValueError(f"corrupt ZIP member {bad}")
                for name in set(source.namelist()) - set(changes):
                    if output.read(name) != source.read(name):
                        raise ValueError(f"unchanged asset differs: {name}")
            temporary.replace(args.output)
        finally:
            temporary.unlink(missing_ok=True)
    print(f"{args.output}  SHA-256 {hashlib.sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
