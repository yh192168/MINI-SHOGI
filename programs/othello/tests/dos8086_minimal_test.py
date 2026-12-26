#!/usr/bin/env python3
"""Dependency-free 8086 subset emulator and differential test for Othello COM candidates.

Only Python's standard library is used. The interpreter implements the exact
8086 instructions emitted by the v24/v25 Othello images; it is not a general CPU
emulator. The rules oracle is independent of the assembly implementation.
"""
from __future__ import annotations

import hashlib
import random
import sys
from pathlib import Path

LOAD = 0x0100
BOARD = 0x1000
BOARD_SIZE = 100
NO_MOVE = 0x1064
EXPECTED_SHA256 = "3817b659ef03dfecea8cc8b787774ce0d5f5bf2d3e031044ae7fec0f3969584f"
DIRECTIONS = (
    (-1, -1), (-1, 0), (-1, 1), (0, -1),
    (0, 1), (1, -1), (1, 0), (1, 1),
)


def initial() -> list[str]:
    board = ["."] * 64
    board[27] = board[36] = "X"
    board[28] = board[35] = "O"
    return board


def legal(board: list[str], side: str) -> list[int]:
    other = "O" if side == "X" else "X"
    moves = []
    for square, cell in enumerate(board):
        if cell != ".":
            continue
        row, col = divmod(square, 8)
        for dr, dc in DIRECTIONS:
            r, c = row + dr, col + dc
            seen = False
            while 0 <= r < 8 and 0 <= c < 8 and board[r * 8 + c] == other:
                seen = True
                r += dr
                c += dc
            if seen and 0 <= r < 8 and 0 <= c < 8 and board[r * 8 + c] == side:
                moves.append(square)
                break
    return moves


def play(board: list[str], side: str, square: int) -> list[str]:
    other = "O" if side == "X" else "X"
    result = board[:]
    result[square] = side
    row, col = divmod(square, 8)
    for dr, dc in DIRECTIONS:
        r, c = row + dr, col + dc
        line = []
        while 0 <= r < 8 and 0 <= c < 8 and result[r * 8 + c] == other:
            line.append(r * 8 + c)
            r += dr
            c += dc
        if line and 0 <= r < 8 and 0 <= c < 8 and result[r * 8 + c] == side:
            for target in line:
                result[target] = side
    return result


def mailbox(board: list[str], side: str) -> bytes:
    cells = bytearray([2] * BOARD_SIZE)
    for row in range(8):
        for col in range(8):
            value = board[row * 8 + col]
            tag = 1 if value == "." else (0 if value == side else 0x80)
            cells[(row + 1) * 10 + col + 1] = tag
    return bytes(cells)


class ComOthello8086:
    """Small interpreter for the 8086 opcode subset used by compact candidates."""

    def __init__(self, program: bytes, board: list[str], side: str, preloaded_direction: bool = False, preloaded_scan_state: bool = False, fallthrough: bool = False):
        self.mem = bytearray([0xA5]) * 0x10000
        self.mem[LOAD:LOAD + len(program)] = program
        self.mem_program = program
        self.mem[0:2] = b"\xcd\x20"  # DOS PSP's RET-to-INT-20h convention
        self.mem[0xFFFE:0x10000] = b"\0\0"
        self.mem[BOARD:BOARD + BOARD_SIZE] = mailbox(board, side)
        directions_bytes = bytes((0xF4, 0xF5, 0xF6, 0xFE, 0x08, 0x09, 0x0A, 0x00))
        direction_offset = program.find(directions_bytes)
        if preloaded_direction and direction_offset < 0:
            raise AssertionError("preloaded Othello direction table signature not found")
        # Poison all general registers unless this payload's caller provides
        # the documented starting scan state (AL=1, CX=100, DI=1000h).
        self.reg = [
            0xA501 if preloaded_scan_state else 0xA55A,
            100 if preloaded_scan_state else 0xC33C,
            0x3CC3,
            0x5AA5,
            0xFFFE,
            0xF00D,
            LOAD + direction_offset if preloaded_direction else 0x9696,
            BOARD if preloaded_scan_state else 0x6969,
        ]
        self.ip = LOAD + (8 if fallthrough else 0)
        self.fallthrough = fallthrough
        self.zf = False
        self.sf = False
        self.df = False  # documented caller precondition
        self.stopped = False
        self.steps = 0

    def fetch8(self) -> int:
        value = self.mem[self.ip]
        self.ip = (self.ip + 1) & 0xFFFF
        return value

    def fetch16(self) -> int:
        lo = self.fetch8()
        return lo | (self.fetch8() << 8)

    def set_al(self, value: int) -> None:
        self.reg[0] = (self.reg[0] & 0xFF00) | (value & 0xFF)

    def al(self) -> int:
        return self.reg[0] & 0xFF

    def flags(self, value: int, bits: int = 8) -> None:
        mask = (1 << bits) - 1
        value &= mask
        self.zf = value == 0
        self.sf = bool(value & (1 << (bits - 1)))

    def branch(self, condition: bool) -> None:
        delta = self.fetch8()
        if delta & 0x80:
            delta -= 0x100
        if condition:
            self.ip = (self.ip + delta) & 0xFFFF

    def run(self) -> int:
        while not self.stopped:
            if self.fallthrough and self.ip == LOAD + len(self.mem_program):
                self.stopped = True
                break
            self.steps += 1
            if self.steps > 100000:
                raise AssertionError("Othello COM exceeded the 8086 instruction budget")
            at = self.ip
            op = self.fetch8()

            if op == 0xB0:                  # MOV AL, imm8
                self.set_al(self.fetch8())
            elif op == 0xB8:                # MOV AX, imm16
                self.reg[0] = self.fetch16()
            elif op == 0xB9:                # MOV CX, imm16
                self.reg[1] = self.fetch16()
            elif op == 0x89:                # MOV DI, AX or MOV BX, BP
                modrm = self.fetch8()
                if modrm == 0xC7:
                    self.reg[7] = self.reg[0]
                elif modrm == 0xEB:
                    self.reg[3] = self.reg[5]
                else:
                    raise AssertionError("unsupported MOV register operands")
            elif op == 0xBF:                # MOV DI, imm16
                self.reg[7] = self.fetch16()
            elif op == 0xF2:                # REPNE SCASB
                if self.fetch8() != 0xAE:
                    raise AssertionError("unsupported REP opcode")
                while self.reg[1]:
                    address = self.reg[7]
                    value = self.mem[address]
                    self.reg[7] = (address + (-1 if self.df else 1)) & 0xFFFF
                    self.reg[1] = (self.reg[1] - 1) & 0xFFFF
                    self.flags(self.al() - value)
                    if self.zf:
                        break
            elif op == 0x75:                # JNZ rel8
                self.branch(not self.zf)
            elif op == 0xBE:                # MOV SI, imm16
                self.reg[6] = self.fetch16()
            elif op == 0xAC:                # LODSB
                self.set_al(self.mem[self.reg[6]])
                self.reg[6] = (self.reg[6] + (-1 if self.df else 1)) & 0xFFFF
            elif op == 0x3C:                # CMP AL, imm8
                value = self.fetch8()
                self.flags(self.al() - value)
            elif op == 0x80:                # CMP byte [BX] or [DI+BP], imm8
                modrm = self.fetch8()
                value = self.fetch8()
                if modrm == 0x3F:
                    address = self.reg[3]
                elif modrm == 0x3B:
                    # v34 requires SS=DS; the emulator maps all COM segments
                    # to the same real-mode segment, as DOS does at startup.
                    address = (self.reg[7] + self.reg[5]) & 0xFFFF
                else:
                    raise AssertionError("unsupported CMP memory addressing mode")
                self.flags(self.mem[address] - value)
            elif op == 0xF6:                # TEST byte [BX], imm8
                if self.fetch8() != 0x07:
                    raise AssertionError("unsupported TEST memory addressing mode")
                value = self.fetch8()
                self.flags(self.mem[self.reg[3]] & value)
            elif op == 0x74:                # JZ rel8
                self.branch(self.zf)
            elif op == 0x98:                # CBW
                al = self.al()
                self.reg[0] = (0xFF00 if al & 0x80 else 0) | al
            elif op == 0x93:                # XCHG AX, BX
                self.reg[0], self.reg[3] = self.reg[3], self.reg[0]
            elif op == 0x95:                # XCHG AX, BP
                self.reg[0], self.reg[5] = self.reg[5], self.reg[0]
            elif op == 0x8D:                # LEA BP, [DI+BX] or BX, [DI+BP]
                modrm = self.fetch8()
                if modrm == 0x29:
                    self.reg[5] = (self.reg[7] + self.reg[3]) & 0xFFFF
                elif modrm == 0x1B:
                    self.reg[3] = (self.reg[7] + self.reg[5]) & 0xFFFF
                else:
                    raise AssertionError("unexpected LEA addressing mode")
            elif op == 0x8A:                # MOV AL, [DI+BX] or MOV AL, [BP+0]
                modrm = self.fetch8()
                if modrm == 0x01:
                    address = (self.reg[7] + self.reg[3]) & 0xFFFF
                elif modrm == 0x03:
                    address = (self.reg[7] + self.reg[5]) & 0xFFFF
                elif modrm == 0x07:
                    address = self.reg[3]
                elif modrm == 0x46 and self.fetch8() == 0:
                    address = self.reg[5]
                else:
                    raise AssertionError(f"unsupported MOV addressing byte {modrm:#x}")
                self.set_al(self.mem[address])
            elif op == 0x43:                # INC BX
                self.reg[3] = (self.reg[3] + 1) & 0xFFFF
                self.flags(self.reg[3], 16)
            elif op == 0x45:                # INC BP
                self.reg[5] = (self.reg[5] + 1) & 0xFFFF
                self.flags(self.reg[5], 16)
            elif op == 0x84:                # TEST AL, AL
                if self.fetch8() != 0xC0:
                    raise AssertionError("unexpected TEST operands")
                self.flags(self.al())
            elif op == 0x79:                # JNS rel8
                self.branch(not self.sf)
            elif op == 0x01:                # ADD BP, BX or BX, BP
                modrm = self.fetch8()
                if modrm == 0xDD:
                    self.reg[5] = (self.reg[5] + self.reg[3]) & 0xFFFF
                    self.flags(self.reg[5], 16)
                elif modrm == 0xEB:
                    self.reg[3] = (self.reg[3] + self.reg[5]) & 0xFFFF
                    self.flags(self.reg[3], 16)
                else:
                    raise AssertionError("unexpected ADD operands")
            elif op == 0x78:                # JS rel8
                self.branch(self.sf)
            elif op == 0xEB:                # JMP rel8
                self.branch(True)
            elif op == 0xC3:                # RET near
                sp = self.reg[4]
                self.ip = self.mem[sp] | (self.mem[(sp + 1) & 0xFFFF] << 8)
                self.reg[4] = (sp + 2) & 0xFFFF
            elif op == 0xCD:                # INT 20h from DOS PSP
                if self.fetch8() != 0x20 or self.ip != 2:
                    raise AssertionError("unexpected software interrupt")
                self.stopped = True
            else:
                raise AssertionError(f"unsupported 8086 opcode {op:#04x} at COM+{at - LOAD:#x}")

        return self.reg[7]


def run(program: bytes, board: list[str], side: str, preloaded_direction: bool = False, preloaded_scan_state: bool = False, fallthrough: bool = False) -> int:
    return ComOthello8086(program, board, side, preloaded_direction, preloaded_scan_state, fallthrough).run()


def main(filename: str, expected_size: int = 54, legal_only: bool = False, first_empty_legal: bool = False, preloaded_direction: bool = False, preloaded_scan_state: bool = False, fallthrough: bool = False) -> None:
    program = Path(filename).read_bytes()
    if len(program) != expected_size:
        raise SystemExit(f"Othello COM size mismatch: {len(program)} bytes (expected {expected_size})")
    digest = hashlib.sha256(program).hexdigest()
    if expected_size == 54 and digest != EXPECTED_SHA256:
        raise SystemExit(f"v24 image hash changed: {digest}")
    count = 0
    rays = 0

    # All eight rays and each ray length that fits from a central square.
    for dr, dc in DIRECTIONS:
        row, col = 3, 3
        length = 1
        while 0 <= row + (length + 1) * dr < 8 and 0 <= col + (length + 1) * dc < 8:
            if first_empty_legal:
                # Make the tested square the only empty cell. All non-target adjacent
                # cells are own discs, so v33 reaches the target ray directly.
                board = ["X"] * 64
                board[row * 8 + col] = "."
                for step in range(1, length + 1):
                    board[(row + step * dr) * 8 + col + step * dc] = "O"
                board[(row + (length + 1) * dr) * 8 + col + (length + 1) * dc] = "X"
            else:
                board = ["."] * 64
                for step in range(1, length + 1):
                    board[(row + step * dr) * 8 + col + step * dc] = "O"
                board[(row + (length + 1) * dr) * 8 + col + (length + 1) * dc] = "X"
            expected = BOARD + (row + 1) * 10 + col + 2
            got = run(program, board, "X", preloaded_direction, preloaded_scan_state, fallthrough)
            if got != expected:
                raise AssertionError(
                    f"ray {(dr, dc)} length {length}: expected DI={expected:#x}, got {got:#x}"
                )
            rays += 1
            length += 1

    # Complete seeded games; test every selected move, forced pass, and END.
    for seed in range(12):
        rng = random.Random(0x192 + seed)
        board, side = initial(), "X"
        for turn in range(130):
            moves = legal(board, side)
            first_empty = board.index(".") if "." in board else None
            if legal_only and not moves:
                other = "O" if side == "X" else "X"
                if not legal(board, other):
                    break
                side = other
                continue
            if first_empty_legal and (first_empty is None or first_empty not in moves):
                if not moves:
                    other = "O" if side == "X" else "X"
                    if not legal(board, other):
                        break
                    side = other
                else:
                    board = play(board, side, rng.choice(moves))
                    side = "O" if side == "X" else "X"
                continue

            expected = BOARD + ((min(moves) // 8 + 1) * 10 + (min(moves) % 8) + 2) if moves else NO_MOVE
            got = run(program, board, side, preloaded_direction, preloaded_scan_state, fallthrough)
            if got != expected:
                raise AssertionError(
                    f"seed={seed} turn={turn} side={side}: expected DI={expected:#x}, "
                    f"got {got:#x}; board={''.join(board)}"
                )
            count += 1
            if not moves:
                other = "O" if side == "X" else "X"
                if not legal(board, other):
                    break
                side = other
            else:
                board = play(board, side, rng.choice(moves))
                side = "O" if side == "X" else "X"
        else:
            raise AssertionError(f"seed {seed}: game did not terminate")

    print(
        f"Othello DOS COM: PASS ({len(program)} bytes, "
        f"{count} game positions, {rays} directional-ray cases; stdlib only; SHA-256 {digest})"
    )


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3, 4):
        raise SystemExit("usage: dos8086_minimal_test.py OTHELLO.BIN [expected-bytes] [legal-only|first-empty-legal|first-empty-preloaded-direction|preloaded-first-empty-scan|fallthrough-register-preloaded]")
    expected_size = int(sys.argv[2]) if len(sys.argv) >= 3 else 54
    mode = sys.argv[3] if len(sys.argv) == 4 else ""
    legal_only = mode == "legal-only"
    first_empty_legal = mode in ("first-empty-legal", "first-empty-preloaded-direction", "preloaded-first-empty-scan", "fallthrough-register-preloaded")
    preloaded_direction = mode in ("first-empty-preloaded-direction", "preloaded-first-empty-scan", "fallthrough-register-preloaded")
    preloaded_scan_state = mode in ("preloaded-first-empty-scan", "fallthrough-register-preloaded")
    fallthrough = mode == "fallthrough-register-preloaded"
    if mode and not (legal_only or first_empty_legal):
        raise SystemExit("unknown test mode: " + mode)
    main(sys.argv[1], expected_size, legal_only, first_empty_legal, preloaded_direction, preloaded_scan_state, fallthrough)
