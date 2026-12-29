"""Recompose every PSD pixel, check the embedded preview and verify the layer inventory."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def scripts():
    if not os.environ.get("GFX_SCRIPTS"):
        raise SystemExit("Set GFX_SCRIPTS to the GFX Studio scripts directory.")
    return Path(os.environ["GFX_SCRIPTS"]).resolve()


def run_json(*args):
    return json.loads(subprocess.check_output(args, encoding="utf-8"))


def verify(psd, png, layout):
    gfx = scripts()
    spec = json.loads(layout.read_text(encoding="utf-8"))
    entries = spec["layers"]
    width, height = spec["width"], spec["height"]
    with Image.open(png) as picture:
        if picture.size != (width, height) or picture.convert("RGBA").getchannel("A").getextrema() != (
            255,
            255,
        ):
            raise ValueError("PNG dimensions or opacity do not match the poster.")
    info = run_json(sys.executable, gfx / "psd_info.py", "--summary", psd)[0]
    expected = {
        "width": width,
        "height": height,
        "depth": 8,
        "color_mode": 3,
        "layers": len(entries) + 1,  # GFX adds a bottom layer.
        "groups": len({item["group"] for item in entries}),
        "group_names": list(dict.fromkeys(item["group"] for item in reversed(entries))),
        "warnings": [],
    }
    for key, value in expected.items():
        if info[key] != value:
            raise ValueError(f"PSD {key} = {info[key]!r}, expected {value!r}")
    types = info["types"]
    if types["smart"] != sum(item["smart"] for item in entries):
        raise ValueError("Smart object count differs from the layout.")
    if types["mask_record"] != sum(bool(item["mask"]) for item in entries):
        raise ValueError("Layer mask count differs from the layout.")

    preview = run_json(sys.executable, gfx / "proof.py", psd, "--preview", png)
    proof = run_json("node", gfx / "verify.cjs", psd, "1")
    if not preview["preview"]["match"] or proof["pixels"] != width * height:
        raise ValueError("Preview mismatch or incomplete pixel coverage.")
    if proof["step"] != 1 or proof["max"] != 0 or proof["nonIdenticalChannels"] != 0:
        raise ValueError("The layer composite differs from the PSD preview.")
    return {
        "metadata": info,
        "preview": preview,
        "allPixels": proof,
        "sha256": {item.name: digest(item) for item in (psd, png)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("psd", type=Path)
    parser.add_argument("png", type=Path)
    parser.add_argument("--layout", type=Path, default=Path(__file__).with_name("layout.json"))
    args = parser.parse_args()
    print(json.dumps(verify(args.psd, args.png, args.layout), ensure_ascii=False, indent=2))
