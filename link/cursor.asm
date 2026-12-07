; The built-in mouse cursor: resident catalog record CURS 0 (68 bytes), an arrow of 16 by 16 pixels.
;
; Layout (read by BUILD_CURSOR_IMAGES): DW hot_y, hot_x; 16 words of screen AND mask (the inverted Macintosh CURS
; mask: a 0 bit makes room for the arrow); 16 words of OR bitmap (the Macintosh CURS data). One word is one
; row, leftmost pixel = bit 15: the resource compiler stored the Macintosh values as little-endian words, and the
; code swaps the bytes of each row before it converts the shape.

CURSOR_FAR SEGMENT PARA PUBLIC 'FAR_DATA'
PUBLIC DEFAULT_CURSOR
DEFAULT_CURSOR LABEL WORD
    DW 0FFFFh, 0FFFFh                   ; hot spot: y, x (both -1; the order and signedness are read from BUILD_CURSOR_IMAGES, plausible)

    ; screen AND mask
    DW 0011111111111111b   ; row 0
    DW 0001111111111111b   ; row 1
    DW 0000111111111111b   ; row 2
    DW 0000011111111111b   ; row 3
    DW 0000001111111111b   ; row 4
    DW 0000000111111111b   ; row 5
    DW 0000000011111111b   ; row 6
    DW 0000000001111111b   ; row 7
    DW 0000000000111111b   ; row 8
    DW 0000000000111111b   ; row 9
    DW 0000000111111111b   ; row 10
    DW 0001000011111111b   ; row 11
    DW 0011000011111111b   ; row 12
    DW 1111100001111111b   ; row 13
    DW 1111100001111111b   ; row 14
    DW 1111110001111111b   ; row 15

    ; cursor OR bitmap
    DW 0000000000000000b   ; row 0
    DW 0100000000000000b   ; row 1
    DW 0110000000000000b   ; row 2
    DW 0111000000000000b   ; row 3
    DW 0111100000000000b   ; row 4
    DW 0111110000000000b   ; row 5
    DW 0111111000000000b   ; row 6
    DW 0111111100000000b   ; row 7
    DW 0111111110000000b   ; row 8
    DW 0111110000000000b   ; row 9
    DW 0110110000000000b   ; row 10
    DW 0100011000000000b   ; row 11
    DW 0000011000000000b   ; row 12
    DW 0000001100000000b   ; row 13
    DW 0000001100000000b   ; row 14
    DW 0000000000000000b   ; row 15
CURSOR_FAR ENDS
END
