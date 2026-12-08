.MODEL MEDIUM
.DATA
EXTRN Graf:WORD
.CODE
EXTRN SECTRECT:NEAR
EXTRN ADD_PORT_ORIGIN:NEAR, OFFSETRECT:NEAR, COPYBITS:NEAR
EXTRN ERASERECT:NEAR, CHECK_CURSOR_OVERLAP:NEAR


PUBLIC POINT_IN_RECTANGLE
POINT_IN_RECTANGLE PROC FAR
    push bp
    mov bp, sp
    push ds
    lds bx, DWORD PTR [bp+10]
    mov cx, [bx+2]
    mov dx, [bx]
    lds bx, DWORD PTR [bp+6]
    sub ax, ax
    cmp cx, [bx+2]
    jl test_done
    cmp cx, [bx+6]
    jge test_done
    cmp dx, [bx]
    jl test_done
    cmp dx, [bx+4]
    jge test_done
    inc ax
test_done:
    pop ds
    pop bp
    retf 8
POINT_IN_RECTANGLE ENDP

public scroll_context_rectangle
scroll_context_rectangle proc far
    push bp
    mov bp, sp
    add sp, -24
    push di
    push si
    lea si, [bp-24]              ; clipped source rectangle
    push ds
    push si
    push ds
    push si
    les ax, dword ptr [bp+14]
    push es
    push ax
    push ds
    push si
    mov di, Graf
    lea ax, [di+18h]
    push ds
    push ax
    lea bx, [si+4]
    push ds
    push bx
    add ax, 4
    push ds
    push ax
    push cs
    call near ptr add_port_origin
    push cs
    call near ptr add_port_origin
    push cs
    call SectRect
    test ax, ax
    jnz clip_found
    les di, dword ptr [bp+6]
    mov dx, es
    or dx, di
    jz return_source
    mov cx, 4
    rep stosw
return_source:
    les ax, dword ptr [bp+14]
    mov dx, es
    pop si
    pop di
    mov sp, bp
    pop bp
    retf 12
clip_found:
    push di
    push di
    lea ax, [bp-8]               ; destination rectangle
    push ds
    push ax
    push ds
    push si
    mov ax, 0
    push ax
    mov si, 8
copy_rectangles:
    mov ax, [bp+si-26]
    mov [bp+si-18], ax
    mov [bp+si-10], ax
    mov ax, [bp+si-28]
    mov [bp+si-20], ax
    mov [bp+si-12], ax
    sub si, 4
    jnz copy_rectangles
    add si, [bp+12]
    jz shift_vertical
    jg shift_right
    sub [bp-22], si
    add [bp-2], si
    mov ax, [bp-2]
    mov [bp-14], ax
    jmp short shift_vertical
shift_right:
    sub [bp-18], si
    add [bp-6], si
    mov ax, [bp-6]
    mov [bp-10], ax
shift_vertical:
    mov dx, [bp+10]
    test dx, dx
    jz move_region
    jg shift_down
    sub [bp-24], dx
    add [bp-4], dx
    mov ax, [bp-4]
    mov [bp-16], ax
    jmp short move_region
shift_down:
    sub [bp-20], dx
    add [bp-8], dx
    mov ax, [bp-8]
    mov [bp-12], ax
move_region:
    push cs
    call COPYBITS
    les di, dword ptr [bp+6]
    mov dx, es
    or dx, di
    jz return_after_scroll
    lea si, [bp-16]              ; exposed rectangle
    push ds
    push si
    mov cx, 4
    rep movsw
    push cs
    call EraseRect
return_after_scroll:
    jmp near ptr return_source
scroll_context_rectangle endp

    db 0  ; Word alignment before the next routine.


public check_context_cursor_overlap
check_context_cursor_overlap proc far
    push bp
    mov bp, sp
    add sp, -8
    lea ax, [bp-8]               ; local rectangle read through BP by the helper
    push ds
    push ax
    les ax, dword ptr [bp+6]
    push es
    push ax
    mov bx, Graf
    sub ax, ax
    cwd
    sub ax, [bx+6]
    sub dx, [bx+4]
    push ax
    push dx
    push cs
    call OFFSETRECT
    mov bx, Graf
    les ax, dword ptr [bx]
    call check_cursor_overlap
    mov sp, bp
    pop bp
    retf 4
check_context_cursor_overlap endp


END
