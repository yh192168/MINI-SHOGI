bits 16
cpu 8086
org 0x100

; Othello DOS COM v27: put the ray pointer in BX so [BX] uses a shorter 8086 encoding.
; 10x10 mailbox at DS:1000h; ES=DS, DF=0.
; Tags: empty=1, own=0, opponent=80h, border=2.
; Returns DI: one byte past a legal move; 1064h means NO_MOVE.

board equ 0x1000

start:
    mov al,1
    mov cx,100
    mov di,board
.scan:
    repne scasb
    jnz .done
    mov si,directions
.ray_dir:
    lodsb
    cbw
    xchg ax,bp
    lea bx,[di+bp]
    mov al,[di+bp]
    inc bp
    jz .scan
    test al,al
    jns .advance
.walk:
    add bx,bp
    mov al,[bx]
    test al,al
    js .walk
    jz .done
.advance:
    jmp .ray_dir
.done:
    ret

; The real direction deltas are -11,-10,-9,-1,+1,+9,+10,+11.
; Since SCASB leaves DI one byte beyond the candidate square, table
; entries are delta-1. None is -1, so -1 is available as a terminator.
; CBW -> BP=FFFFh; INC BP -> 0000h, setting ZF for JZ .scan.
directions:
    db -12,-11,-10,-2,0,8,9,10,-1
