#!/usr/bin/env python3
"""File Organizer - sort the files in a folder by type and/or date.

Usage examples:
    python organizer.py ~/Downloads --dry-run
    python organizer.py ~/Downloads --by type
    python organizer.py ~/Downloads --by date
    python organizer.py ~/Downloads --by both
    python organizer.py ~/Downloads --undo
"""
import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

LOG_NAME = ".organizer_log.json"

CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".heic"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".odt", ".rtf", ".md",
                  ".ppt", ".pptx", ".xls", ".xlsx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"},
    "Code": {".py", ".js", ".html", ".css", ".java", ".c", ".cpp", ".json", ".sh"},
    "Programs": {".exe", ".msi", ".dmg", ".apk", ".deb"},
}


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, extensions in CATEGORIES.items():
        if ext in extensions:
            return name
    return "Other"


def unique_destination(dest: Path) -> Path:
    """Avoid overwriting: file.txt -> file_1.txt -> file_2.txt ..."""
    if not dest.exists():
        return dest
    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem}_{counter}{dest.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def target_folder(folder: Path, file: Path, mode: str) -> Path:
    parts = []
    if mode in ("type", "both"):
        parts.append(category_for(file))
    if mode in ("date", "both"):
        parts.append(datetime.fromtimestamp(file.stat().st_mtime).strftime("%Y-%m"))
    return folder.joinpath(*parts)


def organize(folder: Path, mode: str, dry_run: bool) -> None:
    script = Path(__file__).resolve()
    files = [
        f for f in sorted(folder.iterdir())
        if f.is_file()
        and not f.name.startswith(".")
        and f.resolve() != script
    ]
    if not files:
        print("No files to organize.")
        return

    moves = []
    for file in files:
        dest_dir = target_folder(folder, file, mode)
        dest = unique_destination(dest_dir / file.name)
        print(f"{'[dry-run] ' if dry_run else ''}{file.name} -> {dest.relative_to(folder)}")
        if not dry_run:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(file), str(dest))
            moves.append({"from": str(file), "to": str(dest)})

    if dry_run:
        print(f"\n{len(files)} file(s) would be moved. Nothing was changed.")
        return

    (folder / LOG_NAME).write_text(json.dumps(moves, indent=2), encoding="utf-8")
    print(f"\nDone. {len(moves)} file(s) moved. Run with --undo to revert.")


def undo(folder: Path) -> None:
    log = folder / LOG_NAME
    if not log.exists():
        print("Nothing to undo (no log file found).")
        return
    moves = json.loads(log.read_text(encoding="utf-8"))
    restored = 0
    for move in reversed(moves):
        src, dst = Path(move["to"]), Path(move["from"])
        if not src.exists():
            print(f"Skipped (missing): {src.name}")
            continue
        dst = unique_destination(dst)
        shutil.move(str(src), str(dst))
        restored += 1
        # Remove now-empty folders created by the organizer
        parent = src.parent
        while parent != folder and parent.exists() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    log.unlink()
    print(f"Restored {restored} file(s).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Organize a folder by file type and/or date.")
    parser.add_argument("folder", help="Folder to organize")
    parser.add_argument("--by", choices=["type", "date", "both"], default="type",
                        help="Sorting mode (default: type)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would happen without moving anything")
    parser.add_argument("--undo", action="store_true",
                        help="Revert the last organize run in this folder")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a folder.", file=sys.stderr)
        return 1

    if args.undo:
        undo(folder)
    else:
        organize(folder, args.by, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
