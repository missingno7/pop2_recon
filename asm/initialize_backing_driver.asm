GAMELIB_TEXT SEGMENT BYTE PUBLIC 'CODE'
GAMELIB_TEXT ENDS

_DATA SEGMENT WORD PUBLIC 'DATA'
EXTRN HEAP_STATE:DWORD
BACKING_DRIVER EQU HEAP_STATE+4    ; HEAPVARS heap_state (heap.h)
_DATA ENDS
DGROUP GROUP _DATA

GAMELIB_TEXT SEGMENT BYTE PUBLIC 'CODE'
ASSUME CS:GAMELIB_TEXT, DS:DGROUP, SS:DGROUP
EXTRN SELECT_BACKING_POSITION:NEAR
EXTRN READ_BACKING_HEADER:NEAR
EXTRN WRITE_BACKING_HEADER:NEAR
PUBLIC INITIALIZE_BACKING_DRIVER
INITIALIZE_BACKING_DRIVER PROC FAR
    push bp
    mov bp, sp
    add sp, -8
    push di
    sub ax, ax
    mov [bp-8], ax
    mov [bp-6], ax
    mov cx, 7
    push ds
    pop es
    mov di, OFFSET DGROUP:BACKING_DRIVER
    rep stosw
    les ax, DWORD PTR [bp+6]
    mov dx, es
    or dx, ax
    jz backing_ready
    mov al, 1
    call DWORD PTR [bp+6]
    mov [bp-8], ax
    mov [bp-6], dx
    jc backing_ready
    les ax, DWORD PTR [bp+6]
    mov WORD PTR BACKING_DRIVER, ax
    mov WORD PTR BACKING_DRIVER+2, es
    mov ax, 4000h
    sub dx, dx
    call WRITE_BACKING_HEADER
    jc close_failed_driver
    sub cx, cx
    sub dx, dx
    call SELECT_BACKING_POSITION
    jc close_failed_driver
    call READ_BACKING_HEADER
    jc close_failed_driver
    cmp ax, 4000h
    jne close_failed_driver
    test dx, dx
    jz backing_ready
close_failed_driver:
    mov al, 2
    call BACKING_DRIVER
    sub ax, ax
    mov WORD PTR BACKING_DRIVER, ax
    mov WORD PTR BACKING_DRIVER+2, ax
    mov [bp-8], ax
    mov [bp-6], ax
backing_ready:
    les ax, DWORD PTR [bp-8]
    mov dx, es
    pop di
    mov sp, bp
    pop bp
    retf 4
INITIALIZE_BACKING_DRIVER ENDP

GAMELIB_TEXT ENDS
END
