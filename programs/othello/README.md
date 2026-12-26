# Othello / Reversi

Status: readable reference engine plus independently tested size candidates. The original Linux text-protocol selector measured 1,000 bytes. The smallest verified standalone DOS COM candidate with an explicit NO_MOVE result is **47 bytes** (v30; requires ES=DS and DF=0; v24 was 54 bytes). A **45-byte v32 fast path** is available when the caller guarantees at least one legal move, and a **42-byte v33 micro-profile** when the first empty square found by the mailbox scan is already legal, while the smallest candidate retaining explicit PASS-versus-END reporting is **115 bytes** (v2). The 30-byte v37 inline fall-through fragment is the smallest measured Othello code blob, but it is not a callable routine or standalone executable: the caller must preload the scan registers and direction pointer, jump to its entry at offset 8, and continue execution immediately after the blob. The 31-byte v36 callable payload and 47-byte v30 standalone COM remain distinct functional profiles. Separate caller-prepared payloads are 52 bytes (v18) and 48 bytes (v19); they are not standalone COM programs. The corrected v20 caller-prepared payload is 49 bytes; v22 (56 bytes) failed a multi-disc ray test and v23 (57 bytes) fixes that scan logic. None is a complete interactive game or a Guinness-recognized record.

## Minimum-size candidates

| Candidate | Bytes | Contract | SHA-256 |
|---|---:|---|---|
| DOS 8086 COM v30 | **47** | Standalone COM; ES=DS, DF=0; same 10×10 mailbox contract; flag-directed loop | `25ca71f0264309ead566b00476f8fc5917eff90e8473d098d37c6f993a80052b` |
| DOS 8086 COM v33 | **42** | First empty square found in row-major scan must itself be legal; no fallback/no NO_MOVE; ES=DS, DF=0 | `7a236eb0826cdf2dad6253b4329e97540df13b2336d96d23a669ede2a312a177` |
| DOS 8086 COM v34 | 42 | Same first-empty-legal precondition; direct `[DI+BP]` accesses; requires SS=DS | `2170f418924a4bb862c1ceeed85c8f8993b8a26070b1177d76c338d943e36770` |
| DOS 8086 payload v35 | **39** | Not standalone; caller preloads SI with embedded direction table; first empty square must be legal | `d397c5ad2c1f3be4db992760cfe516e0d7fc54b45f22d66e6d905b5b111c80a0` |
| DOS 8086 inline fragment v37 | **30** | Not callable; caller preloads AL/CX/DI/SI, jumps to offset 8; falls through after blob; first empty square must be legal | `7ee2f20d24d0d8e1d8735bbcf97a2a70de0f8f397f1d14940c2b11108c42f5a2` |
| DOS 8086 payload v36 | 31 | Callable raw payload; caller preloads AL/CX/DI/SI; first empty square must be legal | `b2c4bec30a2190a36c54084df540105ccc49d05ef7db3c93cccd37091bb2fe9f` |
| DOS 8086 COM v32 | 45 | Caller guarantees at least one legal move; no NO_MOVE result; same 10×10 mailbox, ES=DS, DF=0 | `86a850d854be055aa6ab13d91fa5fbae8c0bafbf97c2d526b988a7ea880ff14e` |
| DOS 8086 COM v31 | 47 | Same-size alternative; TEST-based opponent check | `b66fc975e6f59d559e6ffa8c96dfd50b3f25b4e035c9a33e4d88a4d2f96819cc` |
| DOS 8086 COM v29 | 49 | Standalone COM; ES=DS, DF=0; 10×10 signed mailbox; DI points one byte past the move; 1064h = NO_MOVE | `856ac4a9e0605e3cbcaf9774edeb068b00a271457c785f32e6c7a7e6ea2252a4` |
| DOS 8086 COM v28 | 50 | Standalone COM; same 8086 mailbox contract; direct memory comparisons | `65e81c08d4bbd150f0700f47d32ecbf09ca32f70365f07aa86e8a3a2576b86e6` |
| DOS 8086 COM v27 | 51 | Standalone COM; same 8086 mailbox contract; BX-based ray pointer | `974570a304a8e679115660e4e6513ed5a60a2847125d7418a2e97fe2fe04d60a` |
| DOS 8086 COM v25 | 52 | Standalone COM; same 8086 mailbox contract; INC-zero-flag terminator | `62aba238054bc0418ec2b1e7bb920716756c2488c99a364be470e3ac600085b9` |
| DOS 8086 COM v24 | 54 | Standalone COM baseline; same 8086 mailbox contract | `3817b659ef03dfecea8cc8b787774ce0d5f5bf2d3e031044ae7fec0f3969584f` |
| DOS 8086 COM v23 | 57 | Standalone COM; ES=DS, DF=0; 10×10 signed mailbox; DI points one byte past the move; 1064h = NO_MOVE | `a9dace255df585b3bc54e92a8198babebb5804fd81037aa83124f2b85ade4b1c` |
| DOS 8086 COM v21 | 58 | Standalone COM; DF=0; SCASB scan; DI returns legal mailbox address | `fe3ed41276ac3883af31ea4866fc92aa32f62968fd7de2733a0a71168d0e8021` |
| DOS 8086 COM v22 | 56 | Failed experiment; biased step breaks rays longer than one opponent disc | `853bf0a0030427f06fb31f1c521458bcc6c46703141ce4a2fd67c4370a6d0680` |
| DOS 8086 COM v17 | 58 | Standalone COM; DF=0 required; 10×10 signed mailbox; mailbox offset or 100 for NO_MOVE | `f040877740cf69bc55fe39ac8ce3ab3c26d65c47b2d00bb25dd286afd91e9277` |
| DOS 8086 COM v10 | 67 | 10×10 normalized mailbox; returns mailbox offset for a legal move or 100 for NO_MOVE; no PASS/END distinction | `4d5357d4f9d1e820c0e2d7277ff044e8369bac9f40535de5e8c7f5107cdbbd7e` |
| DOS 8086 COM v9 | 69 | 10×10 mailbox; mailbox offset or 100 for NO_MOVE; counted direction loop | `0bf8e6d71bf9c171073b12db9949d73219d9a94bb80cc27fa7de93f4f27ee799` |
| DOS 8086 COM v8 | 70 | 10×10 mailbox; mailbox offset or 100 for NO_MOVE; end-of-scan pointer is the NO_MOVE code | `df827e34876bbea6fd6d7a23689dccac271706951c646bd36dac9a5a75168e49` |
| DOS 8086 COM v7 | 71 | Linear 100-byte mailbox scan; mailbox offset or 0 for NO_MOVE | `b954a9be92df865e3b7f15ee3397d45823952fb447cd59e9b276d792923ff03c` |
| DOS 8086 COM v6 | 82 | 8×8 scan; mailbox offset or 0 for NO_MOVE | `6b59a68c007be606c8c923272d09ebf11995e76af4f3c2ca3579ef33bcca4bf0` |
| DOS 8086 COM v3 | 83 | 0–63 legal square; 64 for NO_MOVE | `18f274f2cc6a0a1416f60f9e593d19678107628484f4a680008f85686efbf287` |
| DOS 8086 COM v5 | 83 | Signed-cell encoding; 0–63 legal square; 64 for NO_MOVE | `da4bcfa7b9960f85f01000fa68b39539165dcb5dbbc162a0be562fb9a24fdd81` |
| DOS 8086 COM v4 | 85 | Nested row/column scan; v3 contract | `6611783b4bf1b392881b7e5a911c60e800e6f78a5bd0227f28fc3a6ded8fa170` |
| DOS 8086 COM v2 | **115** | 0–63 legal square; 64 PASS; 65 END | `ba39e2d4e18273f5c1636c7cd041c31c187652371fcb255972bf6891d9188af7` |
| DOS 8086 COM v1 | 124 | 0–63 legal square; 64 PASS; 65 END | `569c275d0984f65dd4a43859bac8efcc016de808ef10b207c5790f734135a737` |
| Linux x86-64 compact binary selector | **424** | Static ELF; 16-byte two-bitboard input; one-byte move/PASS/END output; 8-byte direction-descriptor table | `4d11525c61cfe708fabe964499d43091b5a59e27f4bfe4967170cb6d20d5e3d2` |
| Original Linux text protocol | 1,000 | Static ELF; 64 ASCII cells plus side; coordinate/PASS/END output | `a7dba9c91aad64357550a2bbab638dea5cdab81d41bec8e5c0559b737cd3f6ba` |

The 47-byte v30 candidate uses Intel 8086 instructions only, a flat DOS COM image, no runtime library, and a caller-supplied RAM board. It requires ES=DS and DF=0. The caller places a normalized 10×10 mailbox at DS:1000h with empty=1, current player=0, opponent=0x80, and border=2. The program scans the mailbox in row-major order and checks all eight rays. DI returns the address one byte past the first legal square; if no legal move exists, DI reaches 1064h, one byte beyond the mailbox. The caller converts that pointer to the selected square and queries the opposite side when it needs to distinguish PASS from END. The program does not write a move to DS:1200h, apply flips, retain match history, or render the board.

The 58-byte v17 and v21 candidates remain independently verified alternatives. The 56-byte v22 candidate is retained only as a failed experiment. The 115-byte v2 candidate is larger, but preserves a more informative interface: board cells empty=0, current player=1, opponent=2, border=0x0F; output 0–63 is a move, 64 PASS, 65 END. This is the smallest currently verified DOS candidate with explicit PASS/END differentiation.

The 424-byte Linux ELF and DOS COM candidates use different architectures, executable formats, input representations, and calling conventions. Their byte counts are not a like-for-like ranking. The 47-byte v30 candidate is not directly comparable to the Shogi RAM-input generator of the Shogi 145-byte COM: Shogi emits pseudo-legal move pairs, while this Othello program returns one fully legal move index or NO_MOVE from a differently encoded board.

## Behavior

The readable reference implementation uses two 64-bit bitboards, checks all eight directions, applies every bracketed flip, handles forced passes and terminal positions, and exposes a deterministic first-legal-move policy.

The compact Linux binary profile accepts exactly 16 bytes: two little-endian 64-bit bitboards (side to move first, opponent second). It returns one byte: 0–63 for the lowest-index legal square, 64 for PASS, or 65 for END. It uses Linux x86-64 syscalls and no C library or dynamic loader. The final candidate has no ELF section-header table; the ELF header and program header remain so the Linux kernel can load it.

The DOS COM profiles are position selectors only. They do not flip discs, retain match history, render a board, or read files. The caller supplies a normalized mailbox board and consumes a one-byte or one-byte-in-RAM result.

## Verification

- Linux binary selector: independent Python oracle passed 737 positions; the 424-byte image has no undefined symbols and is built as a one-segment static ELF.
- DOS v1/v2 full-result profiles: 737 deterministic game-position checks and 19 explicit direction/ray-length cases passed.
- DOS v3–v5 narrowed profiles: 737 game-position checks and 19 directional cases passed.
- DOS v6–v10 mailbox-offset profiles: 711 game-position checks and 19 directional cases passed.
- DOS v21 and v23 SCASB profiles: 737 game-position checks and 19 directional cases passed; v22 is intentionally recorded as a failed experiment.
- DOS v24–v31 size series: NASM default and `-Ox` images are byte-identical; each verified candidate passed 737 game-position checks and 19 directional/ray-length cases in the standard-library 8086 emulator. v30 and v31 are both 47 bytes; v30 remains the selected build. These profiles stop after the first NO_MOVE result if the other side also has no move; they therefore do not make the second terminal-side query used by the PASS/END profiles.
- For all recorded DOS revisions, NASM 3.01 default and `-Ox` builds produced identical sizes and hashes.
- The complete DOS COM file size includes executable code and embedded data. The Python test harness and Unicorn emulator are not part of the measured image.

This repository does not claim an official Guinness record. See [the binary protocol](SPEC-BINARY.md), [the DOS COM contract](dos8086/README.md), and the [chronological optimization log](DEVELOPMENT-LOG.md).


The v30 47-byte image is the current verified standalone DOS COM minimum in this experiment series; v24 remains the 54-byte baseline. Default and NASM `-Ox` builds are byte-identical and both pass 737 deterministic game positions plus 19 directional-ray cases. v30 retains the same caller contract as v24 and removes an unconditional direction-loop jump through flag-directed control flow.


## 45-byte v32 fast path — legal move guaranteed

v32 removes the 2-byte branch that exits when the whole mailbox contains no empty cell. This is valid only when the caller has already established that the current side has at least one legal move. The program still scans empty cells in row-major order and returns the first legal square in DI.

- Source: `dos8086/othello_movegen_v32.asm`.
- Size: **45 bytes**; SHA-256: `86a850d854be055aa6ab13d91fa5fbae8c0bafbf97c2d526b988a7ea880ff14e`.
- Same 8086 instruction set and normalized 10×10 mailbox representation as v30.
- Precondition: ES=DS, DF=0, and at least one legal move exists in the supplied position.
- Result: DI points one byte past the first legal square. If no legal move exists, the result is undefined; do not use v32 to detect PASS or END.
- Verification: 720 seeded game positions where a legal move exists, plus 19 directional/ray-length cases. NASM default and `-Ox` outputs are identical.
- GitHub Actions: [v24–v32 comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51949423962).

v30 remains the smallest verified profile that also reports NO_MOVE (47 bytes). v32 is listed separately and is not a like-for-like replacement.


## 42-byte v33 micro-profile — first empty square is legal

v33 removes the direction-table terminator and the fallback to the next empty square. The call is valid only when the first empty square found by the row-major mailbox scan is itself a legal move for the side to move. This is stricter than v32's “there is at least one legal move” precondition.

- Source: `dos8086/othello_movegen_v33.asm`.
- Size: **42 bytes**; SHA-256: `7a236eb0826cdf2dad6253b4329e97540df13b2336d96d23a669ede2a312a177`.
- Preconditions: Intel 8086; ES=DS, DF=0; normalized 10×10 mailbox at DS:1000h; empty=1, own=0, opponent=80h, border=2; the first empty square encountered by `REPNE SCASB` must have a legal bracket in at least one direction.
- Result: DI points one byte past that first empty square. If the first empty square is not legal, or no empty square exists, the result is undefined. It cannot report PASS or END and has no fallback to a later empty square.
- Verification: 146 seeded game positions satisfying the first-empty-is-legal precondition and all 19 directional/ray-length cases passed. NASM default and `-Ox` outputs were byte-identical.
- GitHub Actions: [v24–v33 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51950236874).

Build this specialized profile with `nasm -f bin -o othello-v33.com programs/othello/dos8086/othello_movegen_v33.asm`. The normal 47-byte v30 and 45-byte v32 profiles remain available for their broader contracts.


### v34 — same-size alternate (42 bytes)

v34 reads mailbox cells through `[DI+BP]` instead of forming an absolute ray pointer in BX. On a normal DOS COM entry, SS=DS, so this addressing form reaches the same mailbox. It remains **42 bytes**, tied with v33, and adds SS=DS as an explicit precondition. It does not replace v33.

- SHA-256: `2170f418924a4bb862c1ceeed85c8f8993b8a26070b1177d76c338d943e36770`.
- Verification: 146 first-empty-legal game positions and 19 ray cases passed for NASM default and `-Ox`.
- GitHub Actions: [v24–v34 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51950870001).


## 39-byte v35 caller-prepared payload

v35 removes the `MOV SI,directions` instruction by requiring the caller to preload SI with the address of the eight-byte direction table embedded in the payload. This is a callable code payload, **not a standalone DOS COM executable**, and its contract is narrower than v30.

- Source: `dos8086/othello_movegen_v35.asm`.
- Size: **39 bytes**; SHA-256: `d397c5ad2c1f3be4db992760cfe516e0d7fc54b45f22d66e6d905b5b111c80a0`.
- Preconditions: caller sets SI to the payload's `directions` label; DS:1000h contains the normalized 10×10 mailbox; ES=DS; DF=0; the first empty square found in row-major order is legal.
- Result: DI points one byte past that first empty square. There is no NO_MOVE result or fallback to later empty squares.
- Verification: 146 seeded positions satisfying the precondition plus 19 directional/ray-length cases passed for both NASM default and `-Ox` images.
- GitHub Actions: [v24–v35 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51951549434).

The 39-byte size excludes any caller wrapper or register setup. It must not be compared as a standalone COM image against the 47-byte v30, 45-byte v32, or 42-byte v33.


## 31-byte v36 register-preloaded code payload

v36 removes the initial scan-state setup from v35. The caller prepares all four registers before calling the code payload. The embedded eight-byte direction table remains part of the measured 31-byte file.

- Source: `dos8086/othello_movegen_v36.asm`.
- Size: **31 bytes**; SHA-256: `b2c4bec30a2190a36c54084df540105ccc49d05ef7db3c93cccd37091bb2fe9f`.
- Preconditions: AL=1; CX=100; DI=1000h; SI points to the embedded direction table; ES=DS; DF=0; the first empty square found in row-major order is legal.
- Result: DI points one byte past the first empty square. No NO_MOVE or fallback result is provided.
- Verification: 146 seeded positions satisfying the preconditions and 19 directional/ray cases passed for NASM default and `-Ox` builds.
- GitHub Actions: [v24–v36 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51952095483).
- Reproduce with `sh programs/othello/dos8086/build-register-preloaded.sh`.

The 31-byte figure excludes caller code that sets AL, CX, DI, and SI. It is a callable payload, not a standalone COM executable, and is not comparable with v30/v32/v33 standalone images.


## v37 — 30-byte inline fall-through fragment

v37 removes v36's one-byte near RET by changing the calling convention: it is an inline code fragment, not a callable routine. The eight-byte direction table is placed before the entry point. The caller jumps to offset 8, preloads AL=1, CX=100, DI=1000h, SI=blob base, ES=DS, and DF=0, and execution falls through to the byte immediately after the blob when the first row-major empty square is confirmed legal.

- Source: `dos8086/othello_movegen_v37.asm`.
- Size: **30 bytes** including the eight-byte direction table.
- First empty square must be legal; no NO_MOVE, PASS, END, or invalid-position result.
- The caller must provide executable placement and the continuation immediately after the blob. Caller setup and continuation code are excluded from the 30-byte count.
- Builder: `sh programs/othello/dos8086/build-fallthrough-fragment.sh`.
- Verification is pending the v24–v37 GitHub Actions run; do not treat the size as verified until that run passes.

v37 is a smaller *inline fragment* than v36's callable payload, not a replacement for it. v36 remains the smallest verified callable payload and v30 remains the 47-byte standalone COM.
