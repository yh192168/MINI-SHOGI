# Program catalogue

Each entry is an independent, Guinness-oriented engineering project. The final objective is to define a precise record scope and seek official recognition; no title or record is currently certified.

| ID | Program | Category | Work directory | Current status |
|---|---|---|---|---|
| shogi | Japanese Shogi | Board game | [shogi](shogi/README.md) | 145 B DOS COM pseudo-legal generator; 100 B target; 5,264 B freestanding Linux x86-64 standard-start USI player |
| othello | Othello / Reversi | Board game | [othello](othello/README.md) | **424 B** freestanding Linux x86-64 binary selector; **47 B** DOS COM v30 selector (NO_MOVE); **45 B** v32 legal-move-guaranteed fast path; **42 B** v33 first-empty-legal COM; **39 B** v35 SI-preloaded payload; **31 B** v36 register-preloaded payload (not standalone); 115 B PASS/END DOS profile; full reference game engine |
| chess | Chess | Board game | [chess](chess/README.md) | 3,536 B stripped freestanding Linux x86-64 ELF; perft and 8-valid/7-invalid FEN differential tests |
| pong | Pong | Computer game | [computer-game/pong](computer-game/pong/README.md) | 1,124 B complete freestanding Linux terminal candidate; PTY-tested |
| tetris | Tetris | Computer game | [computer-game/tetris](computer-game/tetris/README.md) | 2,072 B freestanding Linux x86-64 terminal candidate; PTY-tested |
| calculator | Calculator | Utility | [calculator](calculator/README.md) | 848 B freestanding Linux x86-64 candidate; 13 protocol tests |
| tic-tac-toe | Tic-Tac-Toe | Board game | [tic-tac-toe](tic-tac-toe/README.md) | 480 B stripped Linux x86-64 selector; 1,008-position protocol test |
| nim | Nim | Combinatorial game | [nim](nim/README.md) | 418 B stripped Linux x86-64 XOR solver; 506 valid protocol positions |
| connect-four | Connect Four | Board game | [connect-four](connect-four/README.md) | 592 B stripped Linux x86-64 column selector; 5,635 reachable protocol positions |
| life | Conway's Game of Life | Cellular automaton | [life](life/README.md) | 452 B stripped Linux x86-64 8×8 simulator (single-read/write); 541 B streaming alternative; 1,206 oracle cases tested |
| maze-generator | 8×8 Perfect Maze | Procedural generation | [maze](maze/README.md) | **563 B** deterministic xorshift32 + DFS; 135 protocol cases and perfect-maze invariants |
| typing-game | Fixed-Phrase Typing Test | Terminal game | [typing-game](typing-game/README.md) | **830 B** single-I/O Linux x86-64 ELF; 878 B streaming alternative; timing, accuracy, and WPM |
| sudoku | Sudoku Solver | Puzzle solver | [sudoku](sudoku/README.md) | **821 B** first-empty Linux x86-64 ELF; 991 B MRV alternative; 6 puzzle classes tested |
| password-generator | Alphanumeric Password Generator | Utility | [password-generator](password-generator/README.md) | **447 B** Linux x86-64 ELF; kernel getrandom and unbiased 62-character selection |
| file-compressor | Compact RLE File Compressor | Data compression | [file-compressor](file-compressor/README.md) | **762 B** Linux x86-64 ELF; lossless PackBits-style byte RLE; 308 round trips tested |
| web-server | Tiny One-Request HTTP Server | Network | [web-server](web-server/README.md) | **898 B** Linux x86-64 ELF; one loopback TCP client; HTTP/1.0 200/400 tests |

The archived v1.0.0 package release predates the Tetris addition and later Chess/Calculator size reductions. Its contents remain documented as a historical package set; newer candidates must be rebuilt and published as a new version rather than silently changing the old release.

## Development targets

- Use the smallest practical language, executable format, loader, system interface, and runtime dependency set for each function contract.
- Keep complete readable reference implementations separate from deliberately narrowed size-record profiles.
- Preserve independent tests and differential oracles; an optimization is accepted only when correctness and the complete output size are measured.
- Record every candidate's toolchain, flags, byte count, SHA-256, input/output contract, preconditions, and excluded behavior.

From the repository root, `make programs-build` builds all active game and calculator targets, including the initial Tic-Tac-Toe, Nim, Connect Four, Conway's Life, 8×8 maze-generator, typing-game, Sudoku solver, password-generator, file-compressor, and web-server implementations, `make programs-test` runs the integrated test suite, and `make programs-size` records shared size baselines; `make -C programs tetris-size` compares the Tetris `-Os` and `-Oz` profiles; `.github/workflows/mini-game-size-matrix.yml` compares five compiler profiles for Tic-Tac-Toe, Nim, Connect Four, Conway's Life kernels, the maze generator, typing-game CLI, Sudoku solver variants, the password-generator CLI, the RLE file-compressor CLI, and the loopback HTTP server. Individual game tests and size experiments remain available in their own project folders.
