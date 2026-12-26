# Othello DOS COM v1 - RAM-input move selector

## Executable
- CPU: Intel 8086 instruction set only.
- Format: flat DOS COM, assembled with NASM -f bin, org 100h.
- No DOS file input, C runtime, dynamic loader, or external library.

## Caller contract
- DS and SS point to the COM program's segment (the normal DOS COM startup arrangement; BP-based board reads use SS).
- The caller places a 10x10 mailbox board at DS:1000h.
- Border cells (row/column 0 and 9) are 0Fh.
- The 8x8 playable area uses 00h for empty, 01h for side-to-move, and 02h for opponent.
- The input is a normalized position: side-to-move is always code 1.
- The program checks all eight rays. The mailbox border stops rays without per-step row/column checks.
- The first legal square in row-major order is returned at DS:1200h.
- Output is one byte: 0-63 = move index, 64 = PASS, 65 = END.
- The COM terminates through DOS INT 20h.

## Scope
This is a position-to-move selector, not a complete playable game. It does not apply flips, retain match history, render a board, or read files. The caller normalizes the side-to-move and supplies the mailbox. This is deliberately comparable in style - not yet in exact functionality - to the Shogi 145-byte RAM-input pseudo-legal generator.

## Verification
The DOS image is executed in a 16-bit x86 emulator with poisoned general-purpose registers, DF=1, and independent Othello rules oracle positions. The measured file includes the complete flat COM image; the emulator and test harness are not part of it.


## Subsequent minimum-size profiles

The v1 124-byte protocol above remains the full PASS/END contract. Later variants intentionally reduce the output contract:

| Source | Bytes | Caller-side board | Output |
|---|---:|---|---|
| `othello_movegen_v2.asm` | **115** | 10×10 mailbox; empty=0, own=1, opponent=2, border=0x0F | 0–63 move, 64 PASS, 65 END |
| `othello_movegen_v3.asm` | 83 | Same normalized mailbox | 0–63 move, 64 NO_MOVE |
| `othello_movegen_v4.asm` | 85 | Same as v3 | Same as v3 |
| `othello_movegen_v5.asm` | 83 | Empty=0, own=0x80, opponent=1, border=0 | 0–63 move, 64 NO_MOVE |
| `othello_movegen_v6.asm` | 82 | Same as v3 | Mailbox offset 11–88, 0 NO_MOVE |
| `othello_movegen_v7.asm` | 71 | Same as v3 | Linear mailbox offset, 0 NO_MOVE |
| `othello_movegen_v8.asm` | 70 | Same as v3 | Mailbox offset, 100 NO_MOVE |
| `othello_movegen_v9.asm` | 69 | Same as v3 | Counted direction loop; mailbox offset, 100 NO_MOVE |
| `othello_movegen_v10.asm` | **67** | Empty=1, own=0, opponent=0x80, border=2 | Mailbox offset, 100 NO_MOVE |

The v6–v10 formats return one move or NO_MOVE only; they deliberately do not differentiate a forced pass from a terminal position. The caller must check the other side if it needs that distinction. The 67-byte v10 image is Intel 8086 code in a flat DOS COM file, with no runtime library or loader.

The v10 result was measured with NASM 3.01. The default and `-Ox` builds are both 67 bytes with SHA-256 `4d5357d4f9d1e820c0e2d7277ff044e8369bac9f40535de5e8c7f5107cdbbd7e`. Its independent Unicorn tests passed 711 seeded game-position checks and 19 targeted ray cases. The narrower game harness stops once it observes NO_MOVE for both sides, so it performs fewer terminal-side calls than the full PASS/END tests.

The Shogi 145-byte RAM-input program emits pseudo-legal move pairs. Othello v10 returns one legal move mailbox offset. Their interfaces and board semantics differ; the raw byte counts are not a functionally matched comparison.


## v11–v17 standalone COM results

| Source | Bytes | Important precondition/result |
|---|---:|---|
| `othello_movegen_v11.asm` | 62 | Signed-cell one-move/NO_MOVE |
| `othello_movegen_v12.asm` | 60 | LEA first-ray setup |
| `othello_movegen_v13.asm` | 59 | Returns 16-bit pointer at DS:1200h |
| `othello_movegen_v14.asm` | 59 | Direct indexed load; mailbox byte result |
| `othello_movegen_v15.asm` | 60 | Sentinel direction list |
| `othello_movegen_v16.asm` | 62 | Branch layout |
| `othello_movegen_v17.asm` | **58** | Requires DF=0; move mailbox offset or 100 NO_MOVE |

v17's signed mailbox tags are empty=1, own=0, opponent=0x80, border=2. The caller passes DS=SS and a 10×10 board at DS:1000h. v17 is a standalone flat DOS COM binary, but its DF=0 precondition is part of the documented execution contract. It passed 711 seeded game-position checks and 19 targeted directional cases.

## v18–v19 caller-prepared payloads

| Source | Bytes | Caller preconditions | Result |
|---|---:|---|---|
| `othello_movegen_v18.asm` | 52 | BX=1000h, CX=100, DF=0, DS=SS | Writes BL to DS:1200h |
| `othello_movegen_v19.asm` | **48** | BX=1000h, CX=100, DF=0, DS=SS | Returns BL |

These files are code payloads called with registers already prepared by a wrapper. They are not normally launched standalone as DOS COM programs. The two payloads passed the independent emulator tests over 711 randomized positions and 19 directional cases. Their smaller byte counts must not be reported as standalone COM executable sizes.

v20's first draft omitted a per-empty-square direction-counter reset and failed; the corrected 49-byte payload passed CI, but remains one byte larger than v19.


## v20 caller-preloaded direction pointer payload

- Source: `othello_movegen_v20.asm`.
- Size: 49 bytes; SHA-256 `a5c73463ba15a7b7162ace01927693723cec6fe621cafc6c99b39de78df6cd31`.
- Caller preloads BX=1000h, CX=100, SI=direction-table address, DF=0, DS=SS.
- The result is returned in BL. The payload preserves SI using PUSH/POP because LODSB advances it through the table.
- Passed 711 deterministic positions and 19 ray cases in the 16-bit emulator. NASM default and `-Ox` were identical.
- At 49 bytes it is one byte larger than v19's 48-byte register-return payload, so it does not replace v19.


## v21–v23 SCASB scan experiments

| Source | Bytes | Contract / outcome |
|---|---:|---|
| `othello_movegen_v21.asm` | 58 | Standalone DOS COM; REPNE SCASB scan; DI returns the matching mailbox address; passed 737 game positions and 19 directional cases |
| `othello_movegen_v22.asm` | 56 | **Failed experiment**; biased direction delta was incorrectly retained while walking beyond the first adjacent cell |
| `othello_movegen_v23.asm` | **57** | Corrected SCASB scan; DI returns one byte past the matching mailbox cell; 1064h means NO_MOVE; passed 737 game positions and 19 directional cases |

v23 is the smallest verified standalone DOS COM image in this experiment series. Its SHA-256 is `a9dace255df585b3bc54e92a8198babebb5804fd81037aa83124f2b85ade4b1c`; NASM 3.01 default and `-Ox` builds produced the same hash and 57-byte size.

### v23 execution contract

- Intel 8086 instruction set, flat DOS COM, `org 100h`.
- Caller provides a normalized 10×10 mailbox at DS:1000h; ES=DS and DF=0.
- Cell tags: empty=1, own=0, opponent=80h, border=2.
- The program searches row-major order and checks eight directions from each empty cell.
- DI returns the address immediately after the first legal square. If no move exists, DI reaches 1064h (one byte beyond the 100-byte mailbox).
- The caller can derive the move square from the returned pointer. To distinguish PASS from END, it must call the selector for the other side.
- This is a position-to-move selector only; it does not apply flips or maintain a game.

v22 is intentionally retained in the repository and assembled/disassembled in CI as a failed experiment, but it is not part of the passing test gate. The v23 change restores the original direction delta immediately after testing the first neighbor, so subsequent ray steps use the correct stride.


## v24 standalone COM — verified 54 bytes

- Source: `othello_movegen_v24.asm`.
- SHA-256: `3817b659ef03dfecea8cc8b787774ce0d5f5bf2d3e031044ae7fec0f3969584f` (default NASM and `-Ox` outputs are identical).
- GitHub Actions run 51868583241: 737 deterministic game positions and 19 directional-ray cases passed for both builds.
- The direction table ends with byte `1`, which doubles as the `SCASB` empty-cell marker. Loading this sentinel permits an immediate return to the candidate scan with AL already set correctly, eliminating the eight-direction counter and the later AL reload.
- Execution contract is unchanged from v23: Intel 8086, flat DOS COM, DS mailbox at 1000h, ES=DS, DF=0; empty=1, own=0, opponent=80h, border=2. DI is one byte past the selected legal square, or 1064h when there is no legal move.


## v25–v30 standalone COM reduction — 52 to 47 bytes

The original 54-byte v24 program was further reduced without changing its caller contract (8086 instruction set, flat DOS COM, normalized 10×10 mailbox at DS:1000h, ES=DS, DF=0, empty=1, own=0, opponent=80h, border=2; DI returns one byte past the selected square or 1064h for NO_MOVE).

| Version | Bytes | Change |
|---|---:|---|
| v24 | 54 | Original verified sentinel-terminated direction table |
| v25 | 52 | Use `INC BX` zero flag as the `-1` direction-table terminator |
| v26 | 52 | Start scan after the known first border byte; no size improvement |
| v27 | 51 | Put the ray pointer in BX to use shorter 8086 `[BX]` memory operands |
| v28 | 50 | Compare the first adjacent cell directly in memory; move east to the final direction so the terminator restores AL=1 |
| v29 | 49 | Also compare ray cells directly in memory, replacing `MOV AL,[BX]` + `TEST AL,AL` with `CMP byte [BX],0` |
| v30 | **47** | Route the first-neighbor and ray-stop branches directly, removing the intermediate advance label and unconditional direction jump |

- v29 SHA-256: `856ac4a9e0605e3cbcaf9774edeb068b00a271457c785f32e6c7a7e6ea2252a4`.
- NASM 3.01 default and `-Ox` output are byte-identical.
- Verification: 737 seeded game positions and 19 directional/ray-length cases passed for both builds using the dependency-free Python 8086 subset emulator and independent Othello rules oracle.
- GitHub Actions: [v24–v29 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51945406808).
- Rebuild the current minimum with `sh programs/othello/dos8086/build.sh`; it emits `othello-v29.com` and rejects any size other than 49 bytes.

The v24 source remains in the repository as the 54-byte baseline; v25–v30 preserve its DOS COM execution contract. These remain position selectors, not complete interactive Othello games, and no Guinness record is claimed.


## v30 — 47-byte standalone COM

v30 reduces the verified v29 image from 49 to **47 bytes** while preserving the exact caller contract.

- Source: `othello_movegen_v30.asm`.
- SHA-256: `25ca71f0264309ead566b00476f8fc5917eff90e8473d098d37c6f993a80052b`.
- The first adjacent-cell compare branches directly to the next direction if the cell is not an opponent.
- During the ray walk, the flags distinguish the three tags: negative = opponent (continue ray), zero = own (legal move; return), positive = empty or border (try next direction).
- This removes the intermediate advance label and its unconditional jump back to the direction loop.
- NASM default and `-Ox` outputs are byte-identical.
- Verification: 737 game positions and 19 directional/ray-length cases passed for both outputs.
- GitHub Actions: [v24–v30 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51945945834).
- Build the current minimum with `sh programs/othello/dos8086/build.sh`; expected output is 47 bytes.


## v30 — 47-byte standalone COM

- Source: `othello_movegen_v30.asm`.
- SHA-256: `25ca71f0264309ead566b00476f8fc5917eff90e8473d098d37c6f993a80052b`.
- The first adjacent-cell comparison branches directly to the next direction when it is not an opponent disc.
- During ray traversal, the sign and zero flags distinguish opponent (negative, continue), own (zero, legal move), and empty/border (positive, next direction).
- This removes the intermediate advance label and the extra unconditional jump back to the direction loop.
- NASM default and `-Ox` outputs are byte-identical.
- Verification: 737 game positions and 19 directional/ray-length cases passed for both outputs in the dependency-free 8086 subset emulator.
- GitHub Actions: [v24–v30 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51946085656).
- Default standalone build: `sh programs/othello/dos8086/build.sh`; expected output is `othello-v30.com`, 47 bytes.
- v31 is a same-size 47-byte alternative. It tests the opponent sign bit with `TEST byte [BX],0x80` rather than comparing the byte against `0x80`; NASM default and `-Ox` images both passed the same 737-position and 19-ray tests. It did not replace v30 because it is not smaller.


## v31 — same 47-byte size, alternate first-neighbor test

v31 replaces the v30 first-neighbor `CMP byte [BX],80h` with `TEST byte [BX],80h` and branches on the sign flag. This is functionally equivalent for the fixed cell tags, but both 8086 instructions encode in three bytes, so v31 remains **47 bytes** and does not replace v30.

- SHA-256: `b66fc975e6f59d559e6ffa8c96dfd50b3f25b4e035c9a33e4d88a4d2f96819cc`.
- NASM default and `-Ox` outputs are identical.
- Both outputs passed 737 game positions and 19 directional/ray-length cases.
- GitHub Actions: [v24–v31 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51946884374).

v30 remains the default 47-byte implementation because this alternate encoding did not reduce the file size.


## v32 — 45-byte legal-move-guaranteed fast path

v32 removes the 2-byte no-candidate exit after the mailbox scan. This reduces the image to **45 bytes**, but narrows its valid input contract: the caller must guarantee that the side to move has at least one legal move before launching the COM program.

- Source: `othello_movegen_v32.asm`.
- Size: **45 bytes**; SHA-256: `86a850d854be055aa6ab13d91fa5fbae8c0bafbf97c2d526b988a7ea880ff14e`.
- Preconditions: Intel 8086, ES=DS, DF=0, normalized 10×10 mailbox at DS:1000h; empty=1, own=0, opponent=80h, border=2; at least one legal move exists.
- Result: DI points one byte past the first legal square. When the precondition is violated, the returned value is undefined; this image must not be used to distinguish PASS or END.
- Tests: 720 seeded game positions in which the side to move had a legal move, plus all 19 directional/ray-length cases. Both NASM default and `-Ox` builds were byte-identical.
- GitHub Actions: [v24–v32 size and correctness comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51949423962).
- Build: `sh programs/othello/dos8086/build-legal-only.sh`.

The 47-byte v30 remains the smallest verified image that also returns the 1064h NO_MOVE sentinel when there is no legal move. v32 is a separately scoped fast path and is not a like-for-like replacement.


## v33 — 42-byte first-empty-legal micro-profile

v33 removes the direction-table terminator and the fallback to another empty square. It is only valid when the first empty square encountered by row-major `REPNE SCASB` is already a legal move for the side to move.

- Source: `othello_movegen_v33.asm`.
- Size: **42 bytes**; SHA-256: `7a236eb0826cdf2dad6253b4329e97540df13b2336d96d23a669ede2a312a177`.
- Preconditions: 8086, ES=DS, DF=0; 10×10 mailbox at DS:1000h; empty=1, own=0, opponent=80h, border=2; the first empty square must be legal.
- Result: DI points one byte past that first empty square. If it is not legal, or no empty square exists, the result is undefined. There is no NO_MOVE or fallback behavior.
- Tests: 146 seeded game positions satisfying the precondition and 19 directional/ray-length cases passed for both NASM default and `-Ox` builds in the standard-library 8086 subset emulator.
- GitHub Actions: [v24–v33 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51950236874).

### v34 — same-size SS=DS variant

v34 uses direct `[DI+BP]` operands and keeps the ray step in BX. It also measures **42 bytes**, so it ties v33 rather than improving the minimum. Unlike v33, it explicitly requires SS=DS for those memory operands.

- SHA-256: `2170f418924a4bb862c1ceeed85c8f8993b8a26070b1177d76c338d943e36770`.
- The same 146 first-empty-legal game positions and 19 directional/ray cases passed for NASM default and `-Ox`.
- GitHub Actions: [v24–v34 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51950870001).
- This is a same-size alternative, not a replacement for the 42-byte v33 profile.

This is a specialized minimum-size profile. Use v30 (47 bytes) when the caller needs a NO_MOVE result, or v32 (45 bytes) when only the existence of some legal move is guaranteed.


## v34 — 42-byte SS=DS alternate

v34 uses the combined `[DI+BP]` addressing form for ray reads and keeps the current relative square in BP. It relies on the standard DOS COM startup arrangement `SS=DS`. The change does **not** reduce the 42-byte v33 image.

- Source: `othello_movegen_v34.asm`.
- Size: **42 bytes**; SHA-256: `2170f418924a4bb862c1ceeed85c8f8993b8a26070b1177d76c338d943e36770`.
- Preconditions: first empty square encountered by `REPNE SCASB` is legal; ES=DS=SS; DF=0; normalized mailbox tags unchanged.
- Verification: 146 first-empty-legal game positions and 19 directional/ray cases passed in both NASM default and `-Ox` builds.
- GitHub Actions: [v24–v34 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51950870001).

v33 remains the simpler 42-byte implementation with fewer caller segment assumptions. v34 is retained as a measured same-size alternative.


## v35 — 39-byte caller-prepared payload

v35 removes the 3-byte `MOV SI,directions` initialization from v33. The caller must preload SI with the offset of the `directions` table embedded at the end of the payload before transferring control to the entry point.

- Source: `othello_movegen_v35.asm`.
- Size: **39 bytes**; SHA-256: `d397c5ad2c1f3be4db992760cfe516e0d7fc54b45f22d66e6d905b5b111c80a0`.
- Preconditions: SI points to `directions`; DS:1000h is the normalized mailbox; ES=DS; DF=0; the first empty square encountered by SCASB is legal.
- Result: DI points one byte past the first empty square; no NO_MOVE or fallback behavior.
- Tests: 146 first-empty-legal positions and 19 directional/ray cases passed for both NASM default and `-Ox`.
- GitHub Actions: [v24–v35 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51951549434).

This is **not a standalone DOS COM executable**. The 39-byte figure excludes the caller-side SI setup and wrapper. Use v33 for a standalone COM with the same first-empty-legal condition, or v30/v32 for broader standalone contracts.


## v36 — 31-byte fully register-preloaded payload

v36 removes the initial setup of AL, CX, and DI from v35. The caller prepares AL=1, CX=100, DI=1000h, and SI=the embedded direction table address before transferring control to the payload.

- Source: `othello_movegen_v36.asm`.
- Size: **31 bytes**; SHA-256: `b2c4bec30a2190a36c54084df540105ccc49d05ef7db3c93cccd37091bb2fe9f`.
- Preconditions: AL=1; CX=100; DI=1000h; SI points to `directions`; ES=DS; DF=0; first empty mailbox square is legal.
- Result: DI points one byte past the first empty square. No fallback or NO_MOVE result.
- Tests: 146 positions satisfying the preconditions and 19 directional/ray cases passed for NASM default and `-Ox`.
- GitHub Actions: [v24–v36 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51952095483).
- Build: `sh programs/othello/dos8086/build-register-preloaded.sh`.

This is a callable code payload rather than a standalone DOS COM. The 31-byte count excludes the caller's register-preparation instructions.
\n\n## v37 — 30-byte inline fall-through fragment (verification pending)\n\n- Source: `othello_movegen_v37.asm`.\n- Size target: **30 bytes**, including the eight-byte direction table.\n- Layout: direction table at blob offset 0; entry point at offset 8.\n- Caller preloads AL=1, CX=100, DI=1000h, SI=blob base; ES=DS; DF=0, then jumps to offset 8.\n- The first row-major empty square must already be legal. The fragment has no fallback, NO_MOVE, PASS, or END result.\n- On success, execution falls through to the instruction immediately following the blob, with DI one byte past the selected square.\n- It is neither a standalone DOS COM nor a callable routine. The caller must arrange executable placement and continuation; those bytes and setup instructions are excluded from the fragment size.\n- Build: `sh programs/othello/dos8086/build-fallthrough-fragment.sh`.\n\nv37 removes v36's one-byte RET by changing the calling convention. It is therefore a separate inline-fragment profile, not a functionally interchangeable smaller v36. The v36 31-byte callable payload and v30 47-byte standalone COM remain available.\n