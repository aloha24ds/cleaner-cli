"""
cleaner.py — точка входа. Командный интерфейс на click.

Использование:
    python cleaner.py scan ~/Downloads --duplicates
    python cleaner.py scan ~/Downloads --junk
    python cleaner.py scan ~/Downloads --duplicates --junk
    python cleaner.py clean ~/Downloads --junk --dry-run
    python cleaner.py clean ~/Downloads --junk            # реальное удаление
"""

import shutil

import click

from scanner import find_duplicates, find_junk_folders
from report import print_duplicates_report, print_junk_report, console


@click.group()
def cli():
    """Утилита для поиска дубликатов файлов и цифрового мусора."""
    pass


@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--duplicates", is_flag=True, help="Искать дубликаты файлов")
@click.option("--junk", is_flag=True, help="Искать мусорные папки (кэш, temp и т.п.)")
def scan(path, duplicates, junk):
    """Сканирует PATH и показывает отчёт (ничего не удаляет)."""
    # Если не указан ни один флаг — делаем оба вида сканирования
    if not duplicates and not junk:
        duplicates = junk = True

    if duplicates:
        console.print(f"[bold]Сканирую дубликаты в {path}...[/bold]")
        dupes = find_duplicates(path)
        print_duplicates_report(dupes)
        console.print()

    if junk:
        console.print(f"[bold]Ищу мусорные папки в {path}...[/bold]")
        junk_folders = find_junk_folders(path)
        print_junk_report(junk_folders)


@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--junk", is_flag=True, help="Удалить найденные мусорные папки")
@click.option(
    "--dry-run/--no-dry-run",
    default=True,
    help="Только показать, что будет удалено, без реального удаления (по умолчанию включено)",
)
def clean(path, junk, dry_run):
    """Удаляет мусор в PATH. По умолчанию работает в режиме dry-run (ничего не удаляет)."""
    if not junk:
        console.print(
            "[red]Укажи, что чистить: --junk (очистка дубликатов пока не поддерживается "
            "в авто-режиме, чтобы случайно не удалить нужный файл)[/red]"
        )
        return

    junk_folders = find_junk_folders(path)
    total = print_junk_report(junk_folders)

    if not junk_folders:
        return

    if dry_run:
        console.print(
            "\n[yellow]Это dry-run — ничего не удалено. "
            "Запусти с --no-dry-run, чтобы реально удалить.[/yellow]"
        )
        return

    if not click.confirm(f"\nУдалить {len(junk_folders)} папок?"):
        console.print("Отменено.")
        return

    deleted = 0
    for folder_path, _size in junk_folders:
        try:
            shutil.rmtree(folder_path)
            deleted += 1
        except OSError as e:
            console.print(f"[red]Не удалось удалить {folder_path}: {e}[/red]")

    console.print(f"[green]Удалено папок: {deleted}[/green]")


if __name__ == "__main__":
    cli()
