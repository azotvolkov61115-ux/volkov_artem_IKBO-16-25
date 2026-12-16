"""Исполняет команды УВМ над регистрами и памятью данных."""

from .instructions import (
    Instruction,
    LOAD_CONSTANT,
    READ_MEMORY,
    ROTATE_LEFT,
    WRITE_MEMORY,
)
from .constants import ROTATE_WIDTH_BITS
from .memory import MachineState


def execute_program(
    instructions: list[Instruction], state: MachineState | None = None
) -> MachineState:
    """Выполняет команды по порядку и возвращает состояние машины."""
    machine_state = state if state is not None else MachineState()
    for instruction in instructions:
        execute_instruction(instruction, machine_state)
    return machine_state


def execute_instruction(
    instruction: Instruction, state: MachineState
) -> None:
    """Выполняет одну команду, если она поддержана текущим этапом."""
    if instruction.operation == LOAD_CONSTANT:
        state.registers[instruction.b] = instruction.c
    elif instruction.operation == READ_MEMORY:
        state.registers[instruction.b] = state.read_memory(instruction.c)
    elif instruction.operation == WRITE_MEMORY:
        address = state.registers[instruction.c]
        value = state.registers[instruction.b]
        state.write_memory(address, value)
    elif instruction.operation == ROTATE_LEFT:
        count_address = state.registers[instruction.c]
        count = state.read_memory(count_address)
        value = state.registers[instruction.b]
        state.registers[instruction.d] = rotate_left(value, count)
    else:
        raise ValueError(f"неизвестная команда: {instruction.operation}")


def rotate_left(value: int, count: int) -> int:
    """Выполняет циклический сдвиг 32-битного значения влево."""
    shift = count % ROTATE_WIDTH_BITS
    mask = (1 << ROTATE_WIDTH_BITS) - 1
    rotated = (value << shift) | (value >> (ROTATE_WIDTH_BITS - shift))
    return rotated & mask