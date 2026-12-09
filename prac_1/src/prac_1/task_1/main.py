import sys
from pathlib import Path
from typing import Sequence

from .commands import CommandStatus
from .config import DEFAULT_VFS_PATH, parse_arguments
from .filesystem import FileSystemError, VirtualFileSystem
from .shell import run_script, run_shell


def main(arguments: Sequence[str] | None = None) -> int:
    """Проверяет запуск, загружает VFS и запускает сценарий или REPL."""
    options = parse_arguments(
        list(arguments) if arguments is not None else None
    )
    vfs_path = options.vfs or DEFAULT_VFS_PATH
    _print_startup_info(options, vfs_path)

    if not _validate_startup_paths(options, vfs_path):
        return 1

    filesystem = _load_filesystem(vfs_path)
    if filesystem is None:
        return 1

    vfs_name = Path(vfs_path).stem
    script_result = _run_startup_script(options, vfs_name, filesystem)
    if script_result is not None:
        return script_result

    run_shell(vfs_name=vfs_name, filesystem=filesystem)
    return 0


def _print_startup_info(options: object, vfs_path: Path) -> None:
    """Выводит выбранный VFS и описание стартового сценария."""
    if options.vfs:
        print(f"VFS: {vfs_path}")
    else:
        print(f"VFS по умолчанию: {vfs_path}")

    if options.script:
        print(f"Стартовый скрипт: {options.script}")
    else:
        print("Стартовый скрипт: не задан")


def _validate_startup_paths(options: object, vfs_path: Path) -> bool:
    """Проверяет существование файлов VFS и стартового сценария."""
    if not vfs_path.is_file():
        print(f"Ошибка: файл VFS не найден: {vfs_path}", file=sys.stderr)
        return False

    if options.script is not None and not options.script.is_file():
        print(
            f"Ошибка: стартовый скрипт не найден: {options.script}",
            file=sys.stderr,
        )
        return False
    return True


def _load_filesystem(vfs_path: Path) -> VirtualFileSystem | None:
    """Загружает VFS и печатает понятную ошибку при сбое."""
    try:
        return VirtualFileSystem.load(vfs_path)
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return None


def _run_startup_script(
    options: object,
    vfs_name: str,
    filesystem: VirtualFileSystem,
) -> int | None:
    """Запускает сценарий и возвращает код завершения или None для REPL."""
    if options.script is None:
        return None

    script_status = run_script(
        str(options.script),
        vfs_name,
        sys.stdout,
        filesystem,
    )
    if script_status is CommandStatus.ERROR:
        return 1
    if script_status is CommandStatus.EXIT:
        return 0
    return None


if __name__ == "__main__":
    raise SystemExit(main())
