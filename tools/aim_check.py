#!/usr/bin/env python3
"""Run the AIM installer's own checks against the Bulgarian mod package.

AIM is a separate checkout. Its command-line tool validates a mod folder
without touching the game: manifest, seam anchor matching, skip checks, strict
GML lints, and a GML compile check, plus a seam-catalog check against a pristine
archive.

Usage:
    python tools/aim_check.py                 # lint + seam-check with auto-detected paths
    python tools/aim_check.py --lint-only
    python tools/aim_check.py --aim-cli <path> --pristine <path> --game <path>

Exit code 0 means every check passed. Exit code 3 means AIM was not found, so
nothing was checked.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "mods/bulgarian-localization/package"
DEFAULT_GAME = pathlib.Path(r"C:\Program Files (x86)\Steam\steamapps\common\Fields of Mistria")
AIM_WORKFLOW = pathlib.Path(r"C:\WebStuff\AIM-develop-workflow")
CLI_CANDIDATES = (
    AIM_WORKFLOW / "ModsOfMistriaCommandLine/bin/Release/net10.0/win-x64/AIM-cli.exe",
    AIM_WORKFLOW / "ModsOfMistriaCommandLine/bin/Debug/net10.0/win-x64/AIM-cli.exe",
)


def find_cli(explicit: str | None) -> pathlib.Path | None:
    if explicit:
        path = pathlib.Path(explicit)
        return path if path.exists() else None
    import os

    if os.environ.get("AIM_CLI"):
        path = pathlib.Path(os.environ["AIM_CLI"])
        if path.exists():
            return path
    for candidate in CLI_CANDIDATES:
        if candidate.exists():
            return candidate
    fallback = DEFAULT_GAME / "AIM-cli.exe"
    return fallback if fallback.exists() else None


def find_pristine(explicit: str | None, game: pathlib.Path) -> pathlib.Path | None:
    if explicit:
        path = pathlib.Path(explicit)
        return path if path.exists() else None
    for name in ("assets.zip", "assets.bak.zip"):
        path = game / name
        if path.exists():
            return path
    return None


def installed_framework_version(game: pathlib.Path) -> str | None:
    state = game / "assets.momi.state.toml"
    if not state.exists():
        return None
    match = re.search(r'momi_version\s*=\s*"([^"]+)"', state.read_text(encoding="utf-8", errors="replace"))
    return match.group(1) if match else None


def run(cli: pathlib.Path, args: list[str], title: str) -> tuple[bool, str]:
    import subprocess

    print(f"=== {title} ===")
    print("   ", cli, " ".join(args))
    result = subprocess.run([str(cli), *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    output = (result.stdout or "") + (result.stderr or "")
    for line in output.splitlines():
        print("   ", line)
    ok = result.returncode == 0
    if not output.strip():
        print(f"    (no output, exit code {result.returncode})")
    return ok, output


def cli_version(cli: pathlib.Path) -> str:
    import subprocess

    result = subprocess.run([str(cli), "--version"], capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    return (result.stdout or result.stderr or "").strip()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--aim-cli")
    parser.add_argument("--pristine")
    parser.add_argument("--game", default=str(DEFAULT_GAME))
    parser.add_argument("--lint-only", action="store_true")
    parser.add_argument("--seam-only", action="store_true")
    args = parser.parse_args()

    game = pathlib.Path(args.game)
    cli = find_cli(args.aim_cli)
    if cli is None:
        print("AIM-cli was not found. Pass --aim-cli or set AIM_CLI.", file=sys.stderr)
        return 3
    pristine = find_pristine(args.pristine, game)
    if pristine is None:
        print("No pristine game archive was found. Pass --pristine.", file=sys.stderr)
        return 3
    if not PACKAGE.exists():
        print(f"Mod package is missing: {PACKAGE}", file=sys.stderr)
        return 3

    version = cli_version(cli)
    framework = installed_framework_version(game)
    print(f"AIM-cli      : {cli}")
    print(f"AIM-cli ver  : {version}")
    if framework:
        print(f"installed AIM: {framework} (from assets.momi.state.toml)")
        if version and framework and version.split(".")[:2] != framework.split(".")[:2]:
            print("  WARNING: the CLI build and the installed AIM framework differ;"
                  " prefer a CLI built from the same revision.")
    print(f"pristine     : {pristine} ({pristine.stat().st_size:,} bytes)")
    print(f"mod package  : {PACKAGE}")
    print()

    results: dict[str, bool] = {}
    if not args.seam_only:
        ok, _ = run(cli, ["--lint", str(PACKAGE), str(pristine),
                          "--strict-lints", "--compile-check", "require"],
                    "AIM strict lint + compile check")
        results["lint"] = ok
        print()
    if not args.lint_only:
        ok, _ = run(cli, ["--seam-check", str(pristine)], "AIM seam catalog check")
        results["seam-check"] = ok
        print()

    print("=== summary ===")
    for name, ok in results.items():
        print(f"  {name:<12}{'PASS' if ok else 'FAIL'}")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
