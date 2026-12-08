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
PUBLIC TRANSFER_BACKING_RECORD

TRANSFER_BACKING_RECORD PROC FAR
    push bp
    mov bp, sp
    push si
    push ds
    mov ax, WORD PTR ss:[BACKING_DRIVER]
    or ax, WORD PTR ss:[BACKING_DRIVER+2]
    jz done
    cmp WORD PTR [bp+6], 0
    jl read_data
    mov al, 5
    lds si, DWORD PTR [bp+12]
    les dx, DWORD PTR [bp+16]
    jmp SHORT seek
read_data:
    mov al, 4
    lds si, DWORD PTR [bp+16]
    les dx, DWORD PTR [bp+12]
seek:
    push ax
    mov cx, es
    call SELECT_BACKING_POSITION
    pop ax
    les dx, DWORD PTR [bp+8]
    mov cx, es
    call DWORD PTR ss:[BACKING_DRIVER]
done:
    pop ds
    pop si
    pop bp
    retf 14
TRANSFER_BACKING_RECORD ENDP
GAMELIB_TEXT ENDS
END
