"""
report.py — красивый вывод результатов сканирования в консоль.
"""

from pathlib import Path
from rich.console import Console
from rich.table import Table

console = Console()


def human_size(num_bytes: int) -> str:
    """Переводит байты в читаемый формат (KB/MB/GB)."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


def print_duplicates_report(duplicates: dict[str, list[Path]]) -> int:
    """Печатает таблицу дубликатов. Возвращает суммарный объём, который можно освободить."""
    if not duplicates:
        console.print("[green]Дубликатов не найдено[/green]")
        return 0

    table = Table(title="Найденные дубликаты файлов")
    table.add_column("Хэш (сокращённо)", style="dim")
    table.add_column("Копий", justify="right")
    table.add_column("Размер файла", justify="right")
    table.add_column("Пути", style="cyan")

    total_wasted = 0
    for file_hash, paths in duplicates.items():
        file_size = paths[0].stat().st_size
        # Место, которое можно освободить = размер файла * (кол-во копий - 1)
        wasted = file_size * (len(paths) - 1)
        total_wasted += wasted

        paths_str = "\n".join(str(p) for p in paths)
        table.add_row(
            file_hash[:12] + "...",
            str(len(paths)),
            human_size(file_size),
            paths_str,
        )

    console.print(table)
    console.print(
        f"\n[bold yellow]Можно освободить: {human_size(total_wasted)}[/bold yellow] "
        f"(оставив по одной копии каждого файла)"
    )
    return total_wasted


def print_junk_report(junk_folders: list[tuple[Path, int]]) -> int:
    """Печатает таблицу мусорных папок. Возвращает суммарный размер."""
    if not junk_folders:
        console.print("[green]Мусорных папок не найдено[/green]")
        return 0

    table = Table(title="Найденные 'мусорные' папки")
    table.add_column("Путь", style="cyan")
    table.add_column("Размер", justify="right", style="yellow")

    total = 0
    for path, size in junk_folders:
        table.add_row(str(path), human_size(size))
        total += size

    console.print(table)
    console.print(f"\n[bold yellow]Суммарный вес мусора: {human_size(total)}[/bold yellow]")
    return total
