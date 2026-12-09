import sys
from collections.abc import Sequence
from enum import Enum
from typing import TextIO

from .filesystem import FileSystemError, VirtualFileSystem


class CommandStatus(Enum):
    CONTINUE = "continue"
    EXIT = "exit"
    ERROR = "error"


LS_MAX_ARGUMENTS = 1
UNIQ_ARGUMENT_COUNT = 1
CP_ARGUMENT_COUNT = 2
CHOWN_ARGUMENT_COUNT = 2
VFS_SAVE_ARGUMENT_COUNT = 1


FILESYSTEM_COMMANDS = {
    "ls",
    "cd",
    "pwd",
    "uniq",
    "cp",
    "chown",
    "vfs-save",
    "vfs-init",
}


def execute_command(
    command: str,
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem | None = None,
) -> CommandStatus:
    """Выбирает и запускает обработчик одной команды."""
    if command == "exit":
        return CommandStatus.EXIT

    if filesystem is None and command in FILESYSTEM_COMMANDS:
        print("Ошибка: VFS не загружена", file=output)
        return CommandStatus.ERROR

    handler = COMMAND_HANDLERS.get(command)
    if handler is None:
        print(f"Ошибка: неизвестная команда: {command}", file=output)
        return CommandStatus.ERROR

    return handler(arguments, output, filesystem)


def _handle_ls(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Выполняет вывод содержимого директории."""
    if len(arguments) > LS_MAX_ARGUMENTS:
        print("Ошибка: использование: ls [ПУТЬ]", file=output)
        return CommandStatus.ERROR

    path = arguments[0] if arguments else filesystem.current_directory
    try:
        node = filesystem.resolve(path)
        if node["type"] != "directory":
            print(f"Ошибка: это не директория: {path}", file=output)
            return CommandStatus.ERROR
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR

    for name in node["children"]:
        print(name, file=output)
    return CommandStatus.CONTINUE


def _handle_cd(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Изменяет текущую директорию VFS."""
    if len(arguments) > LS_MAX_ARGUMENTS:
        print("Ошибка: использование: cd [ПУТЬ]", file=output)
        return CommandStatus.ERROR

    try:
        filesystem.change_directory(arguments[0] if arguments else "/")
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR
    return CommandStatus.CONTINUE


def _handle_pwd(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Выводит полный путь текущей директории."""
    if arguments:
        print("Ошибка: использование: pwd", file=output)
        return CommandStatus.ERROR
    print(filesystem.current_directory, file=output)
    return CommandStatus.CONTINUE


def _handle_clear(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem | None,
) -> CommandStatus:
    """Очищает терминал управляющей последовательностью, если это возможно."""
    if arguments:
        print("Ошибка: использование: clear", file=output)
        return CommandStatus.ERROR
    if not output.isatty():
        return CommandStatus.CONTINUE

    try:
        output.write("\033[2J\033[H")
        output.flush()
    except OSError as error:
        print(
            f"Предупреждение: не удалось очистить экран: {error}",
            file=sys.stderr,
        )
    return CommandStatus.CONTINUE


def _handle_uniq(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Выводит файл, удаляя только соседние одинаковые строки."""
    if len(arguments) != UNIQ_ARGUMENT_COUNT:
        print("Ошибка: использование: uniq ПУТЬ_К_ФАЙЛУ", file=output)
        return CommandStatus.ERROR

    try:
        node = filesystem.resolve(arguments[0])
        if node["type"] != "file":
            print(f"Ошибка: это не файл: {arguments[0]}", file=output)
            return CommandStatus.ERROR
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR

    previous_line = None
    for line in node["content"].splitlines(keepends=True):
        comparison_line = line.removesuffix("\n").removesuffix("\r")
        if comparison_line != previous_line:
            output.write(line)
        previous_line = comparison_line
    return CommandStatus.CONTINUE


def _handle_cp(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Копирует файл VFS в указанный путь."""
    usage = "Ошибка: использование: cp ИСХОДНЫЙ_ФАЙЛ НАЗНАЧЕНИЕ"
    if len(arguments) != CP_ARGUMENT_COUNT:
        print(usage, file=output)
        return CommandStatus.ERROR

    try:
        copied_path = filesystem.copy_file(arguments[0], arguments[1])
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR

    print(f"Файл скопирован: {copied_path}", file=output)
    return CommandStatus.CONTINUE


def _handle_chown(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Изменяет владельца файла или директории VFS."""
    usage = "Ошибка: использование: chown ВЛАДЕЛЕЦ ПУТЬ"
    if len(arguments) != CHOWN_ARGUMENT_COUNT:
        print(usage, file=output)
        return CommandStatus.ERROR

    try:
        filesystem.change_owner(arguments[0], arguments[1])
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR

    print(f"Владелец объекта изменен: {arguments[1]}", file=output)
    return CommandStatus.CONTINUE


def _handle_vfs_save(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Сохраняет текущее состояние VFS в JSON-файл."""
    if len(arguments) != VFS_SAVE_ARGUMENT_COUNT:
        print("Ошибка: использование: vfs-save ПУТЬ", file=output)
        return CommandStatus.ERROR

    try:
        filesystem.save(arguments[0])
    except FileSystemError as error:
        print(f"Ошибка: {error}", file=output)
        return CommandStatus.ERROR

    print(f"VFS сохранена: {arguments[0]}", file=output)
    return CommandStatus.CONTINUE


def _handle_vfs_init(
    arguments: Sequence[str],
    output: TextIO,
    filesystem: VirtualFileSystem,
) -> CommandStatus:
    """Сбрасывает VFS к сохраненному стартовому состоянию."""
    if arguments:
        print("Ошибка: команда vfs-init не принимает аргументы", file=output)
        return CommandStatus.ERROR

    filesystem.reset()
    print("VFS сброшена к состоянию по умолчанию", file=output)
    return CommandStatus.CONTINUE


COMMAND_HANDLERS = {
    "ls": _handle_ls,
    "cd": _handle_cd,
    "pwd": _handle_pwd,
    "clear": _handle_clear,
    "uniq": _handle_uniq,
    "cp": _handle_cp,
    "chown": _handle_chown,
    "vfs-save": _handle_vfs_save,
    "vfs-init": _handle_vfs_init,
}
