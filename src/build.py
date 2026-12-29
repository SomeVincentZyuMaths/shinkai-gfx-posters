"""Recreate selected V3 PSDs and PNGs, checking the entire composite against each export."""

import argparse
import importlib
import json
import os
import subprocess
from contextlib import chdir
from pathlib import Path

from gallery import FILENAME, gallery
from verify import digest, scripts, verify

SOURCE = Path(__file__).resolve().parent
COMPOSER = SOURCE / "compose.cjs"
POSTERS = {
    "01": "twilight.taki",
    "02": "twilight.encounter",
    "03": "twilight.mitsuha",
    "04": "clearing.hina",
    "05": "clearing.after_rain",
    "06": "poster.make",
    "07": "gates.suzume",
    "08": "gates.doorway",
    "09": "gates.souta",
}


def check_inputs(folder, numbers):
    source = json.loads((SOURCE / "sources.json").read_text("utf-8"))
    errors = []
    for name in sorted({key for n in numbers for key in source["posters"][n]}):
        path = folder / name
        if not path.is_file():
            errors.append(f"Missing {path}")
        elif digest(path) != source["inputs"][name]["sha256"]:
            errors.append(f"SHA-256 mismatch for {path}")
    if errors:
        raise SystemExit("\n".join(errors))


def build(inputs, output, numbers):
    inputs, output = inputs.resolve(), output.resolve()
    check_inputs(inputs, numbers)
    gfx = scripts()
    for required in (
        COMPOSER,
        gfx / "studio.cjs",
        gfx / "verify.cjs",
        gfx / "psd_info.py",
        gfx / "proof.py",
    ):
        if not required.is_file():
            raise SystemExit(f"Missing {required}")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise SystemExit(f"Use a new or empty output directory to preserve existing files: {output}")
    os.environ["PROOF_SIZE"] = "2160"
    reports = output / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    env = dict(
        os.environ, ARTOUT=str(output), LAYERROOT=str(output / "layers"), GFX_SCRIPTS=str(gfx), DRAFT="0"
    )
    for n in numbers:
        module, attr = POSTERS[n].split(".")
        render = getattr(importlib.import_module(module), attr)
        layers = output / "layers" / n
        with chdir(inputs):
            render(layers)
        layout = layers / "layout.json"
        title = json.loads(layout.read_text("utf-8"))["title"]
        if not title.startswith(n + " "):
            raise ValueError(f"Expected {n}, got {title}")
        subprocess.run(["node", COMPOSER, n], env=env, cwd=output, check=True)
        report = verify(output / f"{title}.psd", output / f"{title}.png", layout)
        result = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        (reports / f"{n}.json").write_text(result, encoding="utf-8")
        if list(numbers) == ["06"]:
            (output / "report.json").write_text(result, encoding="utf-8")
        print(f"Verified {title} / {report['allPixels']['pixels']:,} pixels", flush=True)
    if set(numbers) == set(POSTERS):
        gallery(output, output / FILENAME)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Local files from src/sources.json")
    parser.add_argument("output", type=Path, help="New or empty build directory")
    parser.add_argument(
        "posters",
        nargs="*",
        help="Numbers 01–09. Default 06 for compatibility. Use all to build the series.",
    )
    args = parser.parse_args()
    numbers = list(POSTERS) if args.posters == ["all"] else list(dict.fromkeys(args.posters or ["06"]))
    if set(numbers) - set(POSTERS):
        parser.error("Expected 01 through 09, or all")
    build(args.inputs, args.output, numbers)
