"""
scanner.py — логика сканирования файловой системы:
поиск дубликатов по хэшу и подсчёт веса "мусорных" папок.
"""

import hashlib
import os
from pathlib import Path
from collections import defaultdict

# Папки/паттерны, которые обычно считаются "мусором"
JUNK_PATTERNS = [
    "__pycache__",
    "node_modules",
    ".cache",
    "Cache",
    "cache",
    "tmp",
    "temp",
    ".tmp",
    "logs",
    ".DS_Store",
]

# Размер чанка для чтения файла при хэшировании (чтобы не грузить в память
# файл целиком, если он весит гигабайты)
CHUNK_SIZE = 65536  # 64 KB


def hash_file(filepath: Path) -> str | None:
    """Считает SHA-256 хэш файла, читая его по кускам."""
    sha256 = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            while chunk := f.read(CHUNK_SIZE):
                sha256.update(chunk)
        return sha256.hexdigest()
    except (PermissionError, OSError):
        # Файл может быть недоступен (нет прав, битый симлинк и т.п.)
        return None


def find_duplicates(root: str) -> dict[str, list[Path]]:
    """
    Рекурсивно проходит по root и группирует файлы по хэшу.
    Возвращает только группы, где файлов больше одного (реальные дубликаты).
    """
    root_path = Path(root).expanduser().resolve()
    hashes: dict[str, list[Path]] = defaultdict(list)

    # Сначала группируем по размеру — это дёшево и отсекает
    # большинство файлов до дорогого хэширования
    sizes: dict[int, list[Path]] = defaultdict(list)
    for filepath in root_path.rglob("*"):
        if filepath.is_file() and not filepath.is_symlink():
            try:
                size = filepath.stat().st_size
            except OSError:
                continue
            sizes[size].append(filepath)

    # Хэшируем только файлы, у которых есть "соседи" такого же размера
    for size, paths in sizes.items():
        if len(paths) < 2:
            continue
        for filepath in paths:
            file_hash = hash_file(filepath)
            if file_hash:
                hashes[file_hash].append(filepath)

    return {h: paths for h, paths in hashes.items() if len(paths) > 1}


def find_junk_folders(root: str) -> list[tuple[Path, int]]:
    """
    Ищет папки из JUNK_PATTERNS внутри root и считает их суммарный размер.
    Возвращает список (путь, размер_в_байтах), отсортированный по убыванию размера.
    """
    root_path = Path(root).expanduser().resolve()
    results = []

    for dirpath, dirnames, _filenames in os.walk(root_path):
        for dirname in list(dirnames):
            if dirname in JUNK_PATTERNS:
                junk_path = Path(dirpath) / dirname
                size = get_folder_size(junk_path)
                results.append((junk_path, size))
                # не спускаемся внутрь уже найденной мусорной папки
                dirnames.remove(dirname)

    results.sort(key=lambda x: x[1], reverse=True)
    return results


def get_folder_size(path: Path) -> int:
    """Считает суммарный размер всех файлов внутри папки."""
    total = 0
    for filepath in path.rglob("*"):
        if filepath.is_file() and not filepath.is_symlink():
            try:
                total += filepath.stat().st_size
            except OSError:
                pass
    return total
