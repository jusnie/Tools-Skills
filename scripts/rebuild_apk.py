#!/usr/bin/env python3
"""Rebuild the compiled OrbitAi APK payload with a patched web asset.

The input archive contains the original APK entries below an IORBIT/ folder.
This script removes the old JAR signature, restores the APK entry names at the
ZIP root, and replaces only assets/www/index.html. Android signing and alignment
are intentionally performed by the GitHub Actions build using SDK build-tools.
"""

from __future__ import annotations

import argparse
from pathlib import Path, PurePosixPath
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ARCHIVE_ROOT = "IORBIT"
HTML_ENTRY = "assets/www/index.html"
REQUIRED_ENTRIES = {
    "AndroidManifest.xml",
    "classes.dex",
    "resources.arsc",
    HTML_ENTRY,
}
SIGNATURE_SUFFIXES = (".RSA", ".DSA", ".EC", ".SF")
# Android 11+ (target SDK 30+) requires this table to be stored uncompressed
# and aligned so PackageManager can memory-map it during installation.
UNCOMPRESSED_ENTRIES = {"resources.arsc"}


def apk_entry_name(archive_name: str) -> str:
    """Return a safe APK-root-relative name for an archive entry."""
    path = PurePosixPath(archive_name)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe archive entry name: {archive_name!r}")

    parts = path.parts
    if parts and parts[0] == ARCHIVE_ROOT:
        parts = parts[1:]
    if not parts:
        return ""
    return PurePosixPath(*parts).as_posix()


def is_old_signature(entry_name: str) -> bool:
    """Identify signature files that must be regenerated after modification."""
    upper = entry_name.upper()
    if upper == "META-INF/MANIFEST.MF":
        return True
    return upper.startswith("META-INF/") and upper.endswith(SIGNATURE_SUFFIXES)


def rebuild(archive_path: Path, patched_html_path: Path, output_path: Path) -> None:
    patched_html = patched_html_path.read_bytes()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with ZipFile(archive_path, "r") as source, ZipFile(
        output_path, "w", allowZip64=True
    ) as output:
        output.comment = source.comment
        written: set[str] = set()
        replaced_html = False

        for info in source.infolist():
            if info.is_dir():
                continue

            entry_name = apk_entry_name(info.filename)
            if not entry_name or is_old_signature(entry_name):
                continue
            if entry_name in written:
                raise ValueError(f"Duplicate APK entry after rebuilding: {entry_name}")

            if entry_name == HTML_ENTRY:
                data = patched_html
                replaced_html = True
            else:
                data = source.read(info)

            # Keep the original compression method and Unix permissions, except
            # for resources.arsc, which Android requires to be uncompressed.
            # Do not carry over local-header extras from the old ZIP/APK.
            compress_type = (
                ZIP_STORED if entry_name in UNCOMPRESSED_ENTRIES else info.compress_type
            )
            rebuilt_info = ZipInfo(entry_name, date_time=info.date_time)
            rebuilt_info.compress_type = compress_type
            rebuilt_info.external_attr = info.external_attr
            rebuilt_info.internal_attr = info.internal_attr
            rebuilt_info.create_system = info.create_system
            rebuilt_info.comment = info.comment
            output.writestr(rebuilt_info, data, compress_type=compress_type)
            written.add(entry_name)

        missing = REQUIRED_ENTRIES - written
        if missing:
            raise ValueError(f"Missing required APK entries: {sorted(missing)}")
        if not replaced_html:
            raise ValueError(f"The archive does not contain {HTML_ENTRY}")

    print(f"Rebuilt unsigned APK: {output_path}")
    print(f"APK entries: {len(written)}")
    print(f"Patched HTML bytes: {len(patched_html)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Compiled IORBIT ZIP archive")
    parser.add_argument("patched_html", type=Path, help="Patched index.html")
    parser.add_argument("output", type=Path, help="Output unsigned APK path")
    args = parser.parse_args()
    rebuild(args.archive, args.patched_html, args.output)


if __name__ == "__main__":
    main()
