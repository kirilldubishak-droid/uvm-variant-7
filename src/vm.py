"""Модель памяти УВМ, декодер инструкций, АЛУ и цикл интерпретации."""

from typing import Dict, List, Tuple
from src.spec import (
    BYTE_ORDER,
    MASK_3_BIT,
    MASK_5_BIT,
    MASK_7_BIT,
    MASK_13_BIT,
    MASK_18_BIT,
    NEG_VAL,
    OP_LOAD_CONST,
    OP_LOAD_MEM,
    OP_SGN,
    OP_STORE_MEM,
    POS_VAL,
    SHIFT_B_5,
    SHIFT_C_8,
    SHIFT_C_23,
    SHIFT_D_11,
    SIZE_LOAD_CONST,
    SIZE_LOAD_MEM,
    SIZE_SGN,
    SIZE_STORE_MEM,
    ZERO_VAL,
)

REG_COUNT = 8
MEM_SIZE = 2048


def calc_sgn(value: int) -> int:
    """Вычисляет математическую функцию знака sgn(x)."""
    if value > ZERO_VAL:
        return POS_VAL
    if value < ZERO_VAL:
        return NEG_VAL
    return ZERO_VAL


def _decode_fixed(code: bytes, pc: int, size: int) -> int:
    """Читает ровно size байт из памяти команд в порядке little-endian."""
    end = pc + size
    if end > len(code):
        raise ValueError("Неожиданный конец памяти команд")
    return int.from_bytes(code[pc:end], byteorder=BYTE_ORDER)


def decode_instruction(code: bytes, pc: int) -> Tuple[Dict[str, int], int]:
    """Декодирует одну инструкцию из памяти команд начиная с pc."""
    if pc >= len(code):
        raise ValueError("Счётчик команд вышел за пределы кода")
    opcode = code[pc] & MASK_5_BIT
    if opcode == OP_LOAD_CONST:
        raw = _decode_fixed(code, pc, SIZE_LOAD_CONST)
        instr = {
            "A": OP_LOAD_CONST,
            "B": (raw >> SHIFT_B_5) & MASK_3_BIT,
            "C": (raw >> SHIFT_C_8) & MASK_13_BIT,
        }
        return instr, pc + SIZE_LOAD_CONST
    if opcode == OP_LOAD_MEM:
        raw = _decode_fixed(code, pc, SIZE_LOAD_MEM)
        instr = {
            "A": OP_LOAD_MEM,
            "B": (raw >> SHIFT_B_5) & MASK_3_BIT,
            "C": (raw >> SHIFT_C_8) & MASK_3_BIT,
            "D": (raw >> SHIFT_D_11) & MASK_7_BIT,
        }
        return instr, pc + SIZE_LOAD_MEM
    if opcode == OP_STORE_MEM:
        raw = _decode_fixed(code, pc, SIZE_STORE_MEM)
        instr = {
            "A": OP_STORE_MEM,
            "B": (raw >> SHIFT_B_5) & MASK_18_BIT,
            "C": (raw >> SHIFT_C_23) & MASK_3_BIT,
        }
        return instr, pc + SIZE_STORE_MEM
    if opcode == OP_SGN:
        raw = _decode_fixed(code, pc, SIZE_SGN)
        instr = {
            "A": OP_SGN,
            "B": (raw >> SHIFT_B_5) & MASK_3_BIT,
            "C": (raw >> SHIFT_C_8) & MASK_3_BIT,
        }
        return instr, pc + SIZE_SGN
    raise ValueError(f"Неизвестный код операции {opcode} по адресу {pc}")


class UvmMachine:
    """Виртуальная машина с разделённой памятью команд и данных."""

    def __init__(self, mem_size: int = MEM_SIZE) -> None:
        """Создаёт массивы регистров и памяти данных."""
        self.registers: List[int] = [ZERO_VAL] * REG_COUNT
        self.data_memory: List[int] = [ZERO_VAL] * mem_size
        self.code_memory: bytes = b""
        self.pc: int = ZERO_VAL

    def load_code(self, binary: bytes) -> None:
        """Загружает машинный код в память команд."""
        self.code_memory = binary
        self.pc = ZERO_VAL

    def execute_one(self, instr: Dict[str, int]) -> None:
        """Исполняет одну декодированную инструкцию."""
        opcode = instr["A"]
        if opcode == OP_LOAD_CONST:
            self.registers[instr["B"]] = instr["C"]
        elif opcode == OP_LOAD_MEM:
            base = self.registers[instr["C"]]
            addr = base + instr["D"]
            self.registers[instr["B"]] = self.data_memory[addr]
        elif opcode == OP_STORE_MEM:
            self.data_memory[instr["B"]] = self.registers[instr["C"]]
        elif opcode == OP_SGN:
            dest_addr = self.registers[instr["B"]]
            operand = self.registers[instr["C"]]
            self.data_memory[dest_addr] = calc_sgn(operand)
        else:
            raise ValueError(f"Неизвестная операция: {opcode}")

    def run(self, binary: bytes) -> None:
        """Выполняет цикл выборки, декодирования и исполнения команд."""
        self.load_code(binary)
        while self.pc < len(self.code_memory):
            instr, next_pc = decode_instruction(self.code_memory, self.pc)
            self.execute_one(instr)
            self.pc = next_pc

    def read_dump(self, start_addr: int, end_addr: int) -> Dict[str, int]:
        """Возвращает значения памяти данных в указанном диапазоне."""
        if start_addr < ZERO_VAL or end_addr >= len(self.data_memory):
            raise IndexError("Диапазон адресов выходит за пределы памяти")
        if start_addr > end_addr:
            raise ValueError("Начальный адрес больше конечного")
        return {
            str(addr): self.data_memory[addr]
            for addr in range(start_addr, end_addr + POS_VAL)
        }
