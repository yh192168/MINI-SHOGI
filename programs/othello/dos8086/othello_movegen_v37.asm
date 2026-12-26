bits 16
cpu 8086
org 0

; Othello v37: 30-byte fall-through code fragment.
; Inline fragment, not a callable routine or standalone COM.
; Caller places this blob in executable memory and jumps to start (offset 8).
; Caller preloads AL=1, CX=100, DI=1000h, SI=blob base; ES=DS; DF=0.
; First row-major empty square must be legal. On success execution falls
; through immediately after the blob with DI one byte past that square.
; No NO_MOVE, invalid-candidate, PASS, or END result is provided.
directions:
    db -12,-11,-10,-2,8,9,10,0

start:
.scan:
    repne scasb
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
; Deliberately no RET: successful execution falls through to the caller.
