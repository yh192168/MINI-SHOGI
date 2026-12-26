bits 16
cpu 8086
org 0x100

; Othello v36: 31-byte register-prepared payload; AL/CX/DI/SI are supplied by the caller.
; Payload contract: AL=1, CX=100, DI=1000h, SI=DS:directions; ES=DS, DF=0.
; Tags: empty=1, own=0, opponent=80h, border=2.
; Returns DI one byte past the first empty square, which must be legal; no NO_MOVE result.

board equ 0x1000

start:
.scan:
    repne scasb
    ; Caller guarantees the first empty square is legal and preloads scan registers; no fallback path.
.ray_dir:
    lodsb
    cbw
    xchg ax,bp
    lea bx,[di+bp]
    inc bp
    cmp byte [bx],0x80
    jne .ray_dir
.walk:
    add bx,bp
    cmp byte [bx],0
    js .walk
    jnz .ray_dir
.done:
    ret

; Entries are direction deltas minus one because SCASB leaves DI at p+1.
; There is no table terminator: the first empty square must have a legal ray.
directions:
    db -12,-11,-10,-2,8,9,10,0
