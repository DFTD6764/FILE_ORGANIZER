# File Organizer

A small, dependency-free Python script that tidies a messy folder (like Downloads)
by sorting files into subfolders by **type**, **date**, or both.

## Features
- Sort by file type (Images, Videos, Documents, Archives, ...), by month, or both
- `--dry-run` to preview changes before anything moves
- `--undo` to revert the last run
- Never overwrites files (adds `_1`, `_2`, ... on name clashes)
- Pure standard library, Python 3.8+

## Usage
```bash
python organizer.py ~/Downloads --dry-run      # preview
python organizer.py ~/Downloads --by type      # Images/, Documents/, ...
python organizer.py ~/Downloads --by date      # 2026-11/, 2026-10/, ...
python organizer.py ~/Downloads --by both      # Images/2026-11/, ...
python organizer.py ~/Downloads --undo         # revert last run
```

## Customize
Edit the `CATEGORIES` dictionary in `organizer.py` to add your own extensions.

## Contributing
Issues and pull requests are welcome.

## License
[MIT](LICENSE)
