# Cleaner CLI

A simple command-line tool that finds duplicate files and junk folders
(`__pycache__`, `node_modules`, `.cache`, `tmp`, etc.) on your computer
and lets you clean them up safely.

No installation required — just download the binary for your OS and run it.

## Download

Grab the latest build for your operating system from the
[Releases](../../releases) page:

- `cleaner-linux` — Linux (x86_64)
- `cleaner-windows.exe` — Windows
- `cleaner-macos` — macOS

## Usage

### Linux / macOS

```bash
chmod +x cleaner-linux
./cleaner-linux scan ~/Downloads
```

### Windows

```powershell
cleaner-windows.exe scan C:\Users\YourName\Downloads
```

### Commands

**Scan a folder** (read-only, nothing is deleted):

```bash
cleaner scan ~/Downloads
```

**Preview what junk would be deleted** (dry-run, default):

```bash
cleaner clean ~/Downloads --junk
```

**Actually delete junk folders** (asks for confirmation):

```bash
cleaner clean ~/Downloads --junk --no-dry-run
```

## What it does

- **scan** — scans a folder and reports duplicate files (matched by
  SHA-256 hash) and known junk folders, along with how much space you
  could free up.
- **clean** — deletes junk folders. Runs in dry-run mode by default
  (nothing is deleted, only previewed). Add `--no-dry-run` to actually
  delete, with a confirmation prompt.

Duplicate files are never deleted automatically — they're only listed
in the report so you can decide which copy to keep.

## Building from source

Requires Python 3.10+.

```bash
git clone https://github.com/YOUR_USERNAME/cleaner-cli.git
cd cleaner-cli
pip install -r requirements.txt
python3 cleaner.py scan ~/Downloads
```

## License

MIT
