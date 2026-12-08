.MODEL MEDIUM
.DATA
EXTRN Graf:WORD
.CODE
EXTRN GET_BLOCK_PAYLOAD_SIZE:NEAR, SECTRECT:NEAR, DRAW_COUNTED_TEXT:NEAR
EXTRN STROKE_RECTANGLE:NEAR, OFFSETRECT:NEAR


PUBLIC HGETSIZE
HGETSIZE PROC FAR
    push bp
    mov bp, sp
    push si
    push ds
    mov bp, [bp+6]
    test bp, bp
    jz no_payload
    lds si, DWORD PTR [bp]
    test si, 200h
    jnz no_payload
    and si, 0fh
    mov ax, ds
    or ax, si
    jz no_payload
    call GET_BLOCK_PAYLOAD_SIZE
done:
    pop ds
    pop si
    pop bp
    retf 2
no_payload:
    sub ax, ax
    cwd
    jmp SHORT done
HGETSIZE ENDP

PUBLIC SUBTRACT_RECTANGLE_STRIP
cut_top EQU WORD PTR [bp-8]
cut_left EQU WORD PTR [bp-6]
cut_bottom EQU WORD PTR [bp-4]
cut_right EQU WORD PTR [bp-2]

SUBTRACT_RECTANGLE_STRIP PROC FAR
    push bp
    mov bp, sp
    add sp, -8
    push di
    push si
    push ds
    lea ax, cut_top
    push ds
    push ax
    les ax, DWORD PTR [bp+10]
    push es
    push ax
    les ax, DWORD PTR [bp+6]
    push es
    push ax
    push cs
    call SECTRECT
    lds si, DWORD PTR [bp+10]
    les di, DWORD PTR [bp+14]
    xchg cx, ax
    jcxz copy_source
    mov cx, 1
    mov ax, [si+2]
    mov bx, [si+6]
    mov dx, cut_right
    cmp ax, cut_left
    je check_right_cut
    xchg cut_left, ax
    mov cut_right, ax
    dec cx
check_right_cut:
    cmp bx, dx
    je check_top_cut
    jcxz copy_source
    xchg cut_right, bx
    mov cut_left, bx
    dec cx
check_top_cut:
    mov ax, [si]
    mov bx, [si+4]
    mov dx, cut_bottom
    cmp ax, cut_top
    je check_bottom_cut
    jcxz copy_source
    xchg cut_top, ax
    mov cut_bottom, ax
    dec cx
check_bottom_cut:
    cmp bx, dx
    je store_result
    jcxz copy_source
    xchg cut_bottom, bx
    mov cut_top, bx
    dec cx
store_result:
    jcxz copy_strip
    sub al, al
    mov cx, 8
    rep stosb
    jmp SHORT result_ready
copy_strip:
    lea si, cut_top
    push ss
    pop ds
copy_source:
    mov cx, 8
    rep movsb
result_ready:
    les ax, DWORD PTR [bp+14]
    mov dx, es
    pop ds
    pop si
    pop di
    mov sp, bp
    pop bp
    retf 12
SUBTRACT_RECTANGLE_STRIP ENDP

; Recovered DOS graphics helpers in root order.

public draw_character
draw_character proc far
    push bp
    mov bp, sp
    lea ax, [bp+6]
    push ds
    push ax
    mov ax, 1
    push ax
    push cs
    call draw_counted_text
    pop bp
    retf 2
draw_character endp



PUBLIC ADD_PORT_ORIGIN
ADD_PORT_ORIGIN PROC FAR
    push bp
    mov bp, sp
    push di
    mov bx, Graf
    les di, DWORD PTR [bp+6]
    les ax, DWORD PTR es:[di]
    add ax, [bx+4]
    mov cx, es
    add cx, [bx+6]
    les di, DWORD PTR [bp+10]
    stosw
    xchg cx, ax
    stosw
    mov ax, [bp+10]
    mov dx, es
    pop di
    pop bp
    retf 8
ADD_PORT_ORIGIN ENDP

public toggle_rect_effect
toggle_rect_effect proc far
    push bp
    mov bp, sp
    les ax, dword ptr [bp+6]
    push es
    push ax
    mov ax, 3
    push ax
    mov bx, Graf
    mov ax, 0fh
    push ax
    push cs
    call stroke_rectangle
    pop bp
    retf 4
toggle_rect_effect endp

public set_context_origin
set_context_origin proc far
    push bp
    mov bp, sp
    mov bx, [bp+10]
    sub cx, cx
    sub dx, dx
    sub cx, [bx+6]
    sub dx, [bx+4]
    sub cx, [bp+8]
    sub dx, [bp+6]
    lea ax, [bx+4]
    push ds
    push ax
    push ds
    push ax
    push cx
    push dx
    push cs
    call OFFSETRECT
    pop bp
    retf 6
set_context_origin endp

END
