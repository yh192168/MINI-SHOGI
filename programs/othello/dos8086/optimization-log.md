# Othello DOS COM size optimization log — v21 to v30

All measurements below use NASM 3.01, `nasm -f bin`, a flat 8086 DOS COM image with `org 100h`, and the complete assembled code+data image. Default and `-Ox` outputs are identical for the passing candidates.

| Version | Bytes | Test status | Notes |
|---|---:|---|---|
| v17 | 58 | PASS | Earlier minimum standalone candidate; DF=0 precondition |
| v18 | 52 | PASS | Caller-prepared payload; not standalone |
| v19 | 48 | PASS | Caller-prepared register payload; not standalone |
| v20 | 49 | PASS | Caller-preloaded direction-table pointer; larger than v19 |
| v21 | 58 | PASS | REPNE SCASB scan; DI returns matching mailbox cell |
| v22 | 56 | FAIL | Biased ray delta was used for all ray steps, so multi-disc rays fail |
| v23 | **57** | PASS | Corrected SCASB ray stepping; DI returns one byte past the move cell |

## v22 failure

v22 used a direction delta biased by one byte because `SCASB` leaves DI one byte beyond the scanned cell. That correction is useful for addressing the first adjacent cell, but it must not be reused unchanged as the ray stride. The first adjacent cell is read at the biased address; the movement delta is then restored to the actual direction. v22 omitted this restoration and therefore did not correctly examine longer rays. It remains in the source tree and is assembled/disassembled in CI, but is excluded from passing tests.

## v23 correction and result

v23 adds one `INC BX` immediately after reading the adjacent cell. This converts the biased first-cell displacement back into the normal signed direction delta before the ray loop continues.

- File: `othello_movegen_v23.asm`
- Complete COM image: 57 bytes
- SHA-256: `a9dace255df585b3bc54e92a8198babebb5804fd81037aa83124f2b85ade4b1c`
- Assembler: NASM 3.01
- Both `nasm -f bin` and `nasm -Ox -f bin`: 57 bytes, same hash
- Verification: 737 deterministic game positions and 19 directional/ray-length cases passed for both outputs
- GitHub Actions run: [51864581336](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51864581336)

## Interface caveats

The mailbox at DS:1000h is 10×10. The playable 8×8 cells are surrounded by a sentinel border. Tags are empty=1, own=0, opponent=80h, border=2. The caller supplies ES=DS and DF=0. The program returns DI as the address one byte after the first legal square; 1064h represents no available move. The caller must test the other side to distinguish a forced pass from a finished game.

The program chooses the first legal square in row-major order. It does not apply the flips, manage a full match, read an external board file, or render a user interface. The 48-byte v19 payload is smaller but relies on caller-preloaded registers and is not a standalone COM executable. The 47-byte v30 image is the current smallest verified standalone DOS COM candidate in this repository; it is not a Guinness-certified record.

## Repository publication

The Othello project README, DOS COM experiment README, registry entry, repository overview, and project website were synchronized to identify v23 as the 57-byte verified standalone candidate. The Linux compact binary profile remains separately listed at 520 bytes. These are distinct executable contracts and must not be ranked as equivalent builds.

For v23 callers, subtract 1001h from DI to obtain the selected 10×10 mailbox cell index (11–88). The no-move sentinel is the distinct absolute pointer 1064h.


## v24–v29: 54 → 49 bytes

All six files are standalone flat DOS COM binaries and retain the same caller contract. NASM 3.01 default and `-Ox` outputs are identical. The independent standard-library test interpreter compares every candidate against the same Python Othello rules oracle over 737 seeded game positions and 19 directional/ray-length cases.

| Version | Bytes | SHA-256 | Result |
|---|---:|---|---|
| v24 | 54 | `3817b659ef03dfecea8cc8b787774ce0d5f5bf2d3e031044ae7fec0f3969584f` | Baseline |
| v25 | 52 | `62aba238054bc0418ec2b1e7bb920716756c2488c99a364be470e3ac600085b9` | PASS; INC flag as direction sentinel |
| v26 | 52 | `b2d07290a8dcef52e433dbf09fa4bcd180c1f32367f96b02e3a050961ba00541` | PASS; scan starts after known border byte |
| v27 | 51 | `974570a304a8e679115660e4e6513ed5a60a2847125d7418a2e97fe2fe04d60a` | PASS; BX-based ray pointer |
| v28 | 50 | `65e81c08d4bbd150f0700f47d32ecbf09ca32f70365f07aa86e8a3a2576b86e6` | PASS; first neighbor compared in memory |
| v29 | 49 | `856ac4a9e0605e3cbcaf9774edeb068b00a271457c785f32e6c7a7e6ea2252a4` | PASS; direct memory compares throughout ray walk |
| v30 | **47** | `25ca71f0264309ead566b00476f8fc5917eff90e8473d098d37c6f993a80052b` | PASS; direct flag routing removes the advance jump |
| v31 | 47 | `b66fc975e6f59d559e6ffa8c96dfd50b3f25b4e035c9a33e4d88a4d2f96819cc` | PASS; TEST-based first-neighbor check; no size reduction |

### v25–v29 reductions

- v25 reuses the zero flag created by `INC BX` to recognize the `-1` table terminator. This removes an explicit comparison against the prior scan marker.
- v27 keeps the signed ray delta in BP and the advancing ray pointer in BX. The 8086 `[BX]` addressing form is shorter than the `[BP]` form, which requires a displacement byte.
- v28 compares the first adjacent cell using `CMP byte [BX],0x80`, avoiding an intermediate `MOV AL` and `TEST AL,AL`. The direction order puts east immediately before the `-1` terminator; this leaves AL=1 for the next `SCASB` scan.
- v29 uses `CMP byte [BX],0` for each subsequent ray cell, replacing `MOV AL,[BX]` + `TEST AL,AL` with one direct memory compare. The sign and zero flags preserve the opponent/own/empty branch logic.

The v26 and v28 source files remain as separately measured checkpoints; v30 is the smallest passing standalone COM candidate currently in this series. GitHub Actions run [51945945834](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51945945834) passed both NASM modes, all 737 game positions, and all 19 directional cases for each candidate.


### v30 — 47 bytes

v30 rearranges the loop so both routes to the next direction are short conditional branches. A candidate whose first adjacent cell is not an opponent branches directly to `.ray_dir`. While walking a ray, the compare with zero sets flags that encode the cell type: negative (opponent) loops, zero (own) returns a legal move, and positive (empty or border) branches directly to the next direction. The intermediate `.advance` label and its unconditional jump are removed.

- Complete COM image: 47 bytes.
- SHA-256: `25ca71f0264309ead566b00476f8fc5917eff90e8473d098d37c6f993a80052b`.
- NASM 3.01 default and `-Ox`: identical bytes.
- Both outputs passed 737 seeded game positions and 19 directional/ray-length cases.
- GitHub Actions: [51945945834](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51945945834).
- Caller contract unchanged from v24: ES=DS, DF=0, normalized 10×10 mailbox at DS:1000h; DI points one byte past the selected move or 1064h when no move exists.

This is the current verified standalone DOS COM minimum in this repository; it is not a Guinness-certified record.


### v31 — 47-byte tied alternative

v31 substitutes `TEST byte [BX],0x80` plus `JNS` for v30's `CMP byte [BX],0x80` plus `JNE`. With the fixed cell encoding (opponent=0x80, all other tags have bit 7 clear), the branch behavior is equivalent. On 8086, both `TEST r/m8,imm8` and `CMP r/m8,imm8` occupy three bytes, so v31 remains 47 bytes. The default build remains v30.

- SHA-256: `b66fc975e6f59d559e6ffa8c96dfd50b3f25b4e035c9a33e4d88a4d2f96819cc`.
- Verification: 737 game positions and 19 directional/ray-length cases passed in both NASM modes.
- GitHub Actions: [51946884374](https://github.com/yh192168/MINI-PROGRAMS/actions/runs/51946884374).
