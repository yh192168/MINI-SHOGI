# Othello minimum-size development log

## Verified size history

| Candidate | Bytes | Contract / result |
|---|---:|---|
| Initial Linux ASCII protocol | 1,000 | Text board and side in; move/PASS/END out |
| First Linux binary protocol | 776 | Explicitly assembled two 64-bit input values |
| Linux direct-read + compact ELF | 520 | ELF section-header table removed; 737 positions passed; previous baseline |
| Linux compiler-minimized ELF | 481 | `-Oz -flto -fno-jump-tables`; 737 positions passed; no undefined symbols; previous best |
| DOS COM v1 | 124 | Full move/PASS/END result; 737 positions + 19 ray cases |
| DOS COM v2 | **115** | Full move/PASS/END result; 737 positions + 19 ray cases |
| DOS COM v3 | 83 | Move or NO_MOVE only; 737 + 19 |
| DOS COM v4 | 85 | Nested loop and RET path; valid but worse than v3 |
| DOS COM v5 | 83 | Alternative signed-cell representation; 737 + 19 |
| DOS COM v6 | 82 | Mailbox offset result; 711 game positions + 19 |
| DOS COM v7 | 71 | Linear 100-cell mailbox scan; 711 + 19 |
| DOS COM v8 | 70 | End-of-scan pointer used as NO_MOVE; 711 + 19 |
| DOS COM v9 | 69 | Counted direction loop; 711 + 19 |
| DOS COM v10 | **67** | Sign-flag cell classification; 711 + 19 |

### Linux ELF, 520 bytes

- SHA-256: `3d96cb43a62cf5dc5b5ec7bc4871c92d00b4417976ee4c1040c6f21a15f72927`
- GitHub Actions: `51854245948`.
- Directly loading the two 64-bit bitboards replaced byte-by-byte reconstruction.
- The linker emits one loadable segment. `minimize_elf.py` removes the non-loadable section-header table and clears its ELF header references. The ELF and program headers remain.
- Before section metadata removal: 736 bytes. After removal: 520 bytes.
- Independent differential test after minimization: 737 positions passed.
- Contract: Linux x86-64 static ELF; 16-byte binary position input; one-byte move/PASS/END output. It is a position selector, not a complete match engine.

### Failed Linux experiment: fully unrolled direction kernel

- Source retained as `tiny/linux_binary_unrolled.c`.
- Expanding all eight directions in C to remove the direction loop caused SIGSEGV under the independent differential test.
- It was removed from the active Makefile test gate and kept as a failed experiment.

### DOS COM v1, 124 bytes — full result

- Source: `dos8086/othello_movegen.asm`.
- SHA-256: `569c275d0984f65dd4a43859bac8efcc016de808ef10b207c5790f734135a737`.
- Actions run `51854350413`.
- NASM 3.01 default and `-Ox` produced identical 124-byte files.
- Unicorn 16-bit emulation passed 737 deterministic game positions and 19 directional-ray cases.
- Contract: normalized 10×10 sentinel mailbox at DS:1000h; empty=0, own=1, opponent=2, border=0x0F; output 0–63 move, 64 PASS, 65 END.

### DOS COM v2, 115 bytes — smallest full-result profile

- Source: `dos8086/othello_movegen_v2.asm`.
- SHA-256: `ba39e2d4e18273f5c1636c7cd041c31c187652371fcb255972bf6891d9188af7`.
- Actions run `51854589257`.
- NASM default and `-Ox` produced identical 115-byte files.
- Passed 737 game positions and 19 ray cases.
- Uses carry flag for found/no-move and stores side/opponent bytes together.
- Retains the v1 full-result interface.

### DOS COM v3–v5, narrowed one-move selector

- v3: 83 bytes; SHA-256 `18f274f2cc6a0a1416f60f9e593d19678107628484f4a680008f85686efbf287`.
- v4: 85 bytes; SHA-256 `6611783b4bf1b392881b7e5a911c60e800e6f78a5bd0227f28fc3a6ded8fa170`. The nested row/column scan plus RET exit was 2 bytes larger than v3.
- v5: 83 bytes; SHA-256 `da4bcfa7b9960f85f01000fa68b39539165dcb5dbbc162a0be562fb9a24fdd81`. Signed tags made sign tests possible but did not beat v3.
- Contract: 0–63 legal square, 64 NO_MOVE; no PASS/END distinction.
- All three passed 737 seeded game-position checks and 19 targeted ray cases.

### DOS COM v6–v10, mailbox-offset selector

These candidates use an output contract that trades result information for fewer bytes. A legal move is returned as its mailbox offset (11–88); the no-move marker is a value outside the board. The caller is responsible for PASS/END handling.

| Revision | Bytes | SHA-256 | Main change |
|---|---:|---|---|
| v6 | 82 | `6b59a68c007be606c8c923272d09ebf11995e76af4f3c2ca3579ef33bcca4bf0` | Mailbox offset result |
| v7 | 71 | `b954a9be92df865e3b7f15ee3397d45823952fb447cd59e9b276d792923ff03c` | Linear 100-byte mailbox scan |
| v8 | 70 | `df827e34876bbea6fd6d7a23689dccac271706951c646bd36dac9a5a75168e49` | End pointer becomes NO_MOVE sentinel 100 |
| v9 | 69 | `0bf8e6d71bf9c171073b12db9949d73219d9a94bb80cc27fa7de93f4f27ee799` | Eight-direction counted loop replaces direction-list terminator |
| v10 | **67** | `4d5357d4f9d1e820c0e2d7277ff044e8369bac9f40535de5e8c7f5107cdbbd7e` | Signed cell tags allow sign/zero-flag classification |

- Actions run for v10: `51856070586`; job `160319894044`.
- NASM 3.01 default and `-Ox` produced identical 67-byte files and hashes.
- v6–v10 passed 711 seeded game-position checks plus 19 targeted ray cases in the current narrow-profile harness. The narrow profile stops after a NO_MOVE response when neither side can move; it does not issue the second terminal-side query performed by the full PASS/END profile, so its total check count is lower.
- v10 board tags: empty=1, own=0, opponent=0x80, border=2. The COM scans all 100 mailbox bytes and checks all eight rays. Output is the mailbox offset for a move or 100 for NO_MOVE.
- These sizes are not equivalent to the v2 115-byte profile: output encoding and caller responsibility differ.



## DOS COM v11–v17: optimizing the standalone COM entry contract

| Revision | Bytes | SHA-256 | Main change |
|---|---:|---|---|
| v11 | 62 | `67a9860b7bc0a748f644884610a1dcbc2b953d66fd68abd310ccc6af9b648592` | Shared exit path |
| v12 | 60 | `bd325f3059caff0fd06fb2ca030dd289d75b9e267100b541ed12ea2fd2b7f48e` | LEA-based first-ray pointer |
| v13 | 59 | `226fd11959b0619eb14d30385b38d5b69784b3d4068716b070d3a98b0b8f1f20` | 16-bit pointer result |
| v14 | 59 | `56c814d35d1526872aa9602583590a6990605b86e3269577e0f786b056ebab7d` | Direct indexed first-ray load |
| v15 | 60 | `b5af0e94b4c48cf10b47ad4ae0437f1a5d8fe96e9c7e1fabae86ab6fdf6c10c8` | Zero-terminated direction list; no size win |
| v16 | 62 | `8202b15cc5755418c67033483e1a5b51e7026c79841a75039bcc9d922fef05cd` | Branch-layout experiment; larger |
| v17 | **58** | `f040877740cf69bc55fe39ac8ce3ab3c26d65c47b2d00bb25dd286afd91e9277` | Remove CLD by requiring DF=0 |

- NASM 3.01 default and `-Ox` builds matched for every profile.
- v11–v12 and v14–v17 passed 711 randomized game positions and 19 targeted ray cases.
- v13 returned a 16-bit pointer in RAM and passed 737 positions +19 cases.
- v17 is the smallest verified standalone DOS COM image so far. It requires DF=0 on entry; all prior standalone testing intentionally used DF=1 to catch missing CLD instructions. Its behavior is a one-move/NO_MOVE selector, not the full PASS/END API.
- v17 caller-supplied mailbox: empty=1, own=0, opponent=0x80, border=2; DS=SS; result at DS:1200h is the mailbox offset 11–88 or 100 for NO_MOVE.

## DOS payload experiments v18–v20

| Revision | Bytes | SHA-256 | Contract |
|---|---:|---|---|
| v18 | 52 | `c35afd92ca1a5838d1ef6d435918ae6b58b2e395f3df3c2c14f2d9e15d14f2ec` | Caller preloads BX=1000h, CX=100, DF=0; result stored at DS:1200h |
| v19 | **48** | `5b587908a8fa99dcfdea637d30f6c2b1299fa29ae20272e8004651ac112d0865` | Same preloads; result returned in BL |
| v20 | 49 | `a5c73463ba15a7b7162ace01927693723cec6fe621cafc6c99b39de78df6cd31` | Caller preloads SI with direction-table address; PUSH/POP restores SI for each candidate; no size win |

- v18 and v19 passed 711 randomized positions +19 ray cases, including default and NASM `-Ox` builds.
- v20 passed 711 positions +19 ray cases, with default and `-Ox` builds identical at 49 bytes. Preserving SI across each candidate requires PUSH/POP, making it one byte larger than v19; it is retained as a tested no-win alternative.
- These are callable machine-code payloads with an explicit register ABI. They are not executable standalone DOS COM programs and are not compared directly with v17's 58-byte file.
- The first v20 draft failed because DH was not reset per candidate and SI was not restored after LODSB consumed the direction table. Both were corrected; the final version passes.

## Active experiment

- v20's corrected per-square counter initialization is running through CI; the first broken version (which assumed DH stayed at 8 across candidate cells) is retained in commit history.
- All prior candidate sources are retained so successful and unsuccessful optimization paths remain reproducible.


## DOS COM v24 sentinel-terminated direction table — verified 54 bytes

- Source: `dos8086/othello_movegen_v24.asm`.
- Intended contract: same 10×10 signed mailbox, ES=DS and DF=0 preconditions, and DI result as v23.
- Optimization: use the non-direction value `1` as a terminator appended to the direction table. The loaded sentinel is already the value required by `SCASB`, so the scan can restart without reloading AL. The direction counter and counter-controlled exit are removed.
- Measured size: **54 bytes** for both default NASM and `-Ox` output.
- SHA-256 for both images: `3817b659ef03dfecea8cc8b787774ce0d5f5bf2d3e031044ae7fec0f3969584f`.
- GitHub Actions run 51868583241 assembled both images, reported identical 54-byte sizes and hashes, and passed the independent Unicorn differential suite on 737 game positions plus 19 directional-ray cases.
- v24 replaces v23 as the verified 54-byte standalone DOS COM minimum; v23 (57 bytes) remains preserved as a prior known-good candidate.


### Linux binary ELF, 481 bytes — compiler and kernel compression

- Current source: `tiny/linux_binary.c` with the direction-shift kernel in `tiny/core.h`.
- Exact profile: GCC 15.2.0, `-Oz -flto -fno-jump-tables`, freestanding static link, one `PT_LOAD` segment, ELF section-header table removed.
- Size: **481 bytes**, down from 520 bytes (39 bytes / 7.5% smaller).
- SHA-256: `6b6ee0ed10da907cd9749bca2d0d855e7529d343909316b2400c7c3c79c2686e`.
- The 16-byte binary input and one-byte move/PASS/END output contract is unchanged.
- Independent Python oracle: 737 positions passed; no undefined external symbols.
- Reproduction: `sh programs/othello/bench/measure-linux-binary.sh`; the selected profile is also available through `make -C programs othello-binary-size`.
- GitHub Actions: [Othello Linux executable size search](https://github.com/yh192168/MINI-PROGRAMS/actions).


### Linux binary ELF, 424 bytes — encoded direction-shift table

- Source: `tiny/linux_binary.c` and `tiny/core.h`, compiled with `OTHELLO_TABLE_SHIFT`.
- Direction handling is encoded as eight one-byte descriptors (8 bytes total). Each descriptor stores the shift amount, left/right direction, and optional A/H file-edge mask.
- Exact profile: GCC 15.2.0, `-Oz -flto -fno-jump-tables -DOTHELLO_TABLE_SHIFT`, freestanding static link, one `PT_LOAD` segment, ELF section-header table removed.
- Size: **424 bytes**, 57 bytes below the 481-byte predecessor and 96 bytes below the original 520-byte binary ELF.
- SHA-256: `4d11525c61cfe708fabe964499d43091b5a59e27f4bfe4967170cb6d20d5e3d2`.
- The 16-byte binary input and one-byte move/PASS/END output contract is unchanged.
- Independent Python oracle: 737 positions passed; no undefined external symbols.
- The same 424-byte result was produced both with and without `-fno-jump-tables`.
- Reproduce with `make -C programs othello-binary-size` or run the complete compiler/kernel comparison with `sh programs/othello/bench/measure-linux-binary.sh`.


## DOS 8086 v37 inline fall-through fragment — verified 30 bytes

- Source: `dos8086/othello_movegen_v37.asm`; builder: `dos8086/build-fallthrough-fragment.sh`.
- Optimization: remove v36's one-byte near `RET` by changing the calling convention. The eight-byte direction table is moved to blob offset 0 and the entry point is offset 8. On success, control falls through to the caller's continuation immediately after the blob.
- Measured size: **30 bytes**, including the direction table. This is an inline code fragment, not a callable routine and not a standalone DOS COM.
- Caller contract: AL=1, CX=100, DI=1000h, SI=blob base, ES=DS, DF=0; caller jumps to offset 8. The first row-major empty square must already be legal. No NO_MOVE/PASS/END or fallback result exists. Caller setup and continuation are excluded from the blob size.
- SHA-256: `7ee2f20d24d0d8e1d8735bbcf97a2a70de0f8f397f1d14940c2b11108c42f5a2`.
- Verification: NASM default and `-Ox` outputs were byte-identical; both passed 146 seeded positions satisfying the first-empty-is-legal precondition and 19 directional/ray-length cases in the standard-library 8086 subset emulator.
- GitHub Actions: [v24–v37 profile comparison](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51953748439).
- Scope note: v37 is one byte smaller than v36 only because it is a fall-through fragment rather than a callable payload. v36 remains the smallest verified callable payload (31 bytes); v30 remains the smallest verified standalone COM with NO_MOVE handling (47 bytes).
