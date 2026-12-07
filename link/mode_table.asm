; The graphics-mode table of the window library (GRAPHICS_MODE.ASM reads it) and the BIOS state it saves.
;
; MODE_TABLE is a word array indexed by mode number: word 0 is the highest mode number (6) and word n is the near
; address in the code segment of the descriptor of mode n, or 0 when that adapter driver is not part of the program.
; A descriptor starts with its own mode number and the screen width (140h = 320), then holds the probe, initialize and
; exit routines and the drawing dispatch; INITIALIZE_GRAPHICS_MODE copies 15 words of it into the live mode record.
; Only mode 5 (VGA, 320 by 200 with 256 colours) is installed; the 16-colour banked mode 3 (banked16_mode_descriptor)
; is assembled into the program but has no entry.
;
; SAVED_BIOS_EQUIPMENT and SAVED_BIOS_MODE keep the BIOS equipment word (0040:0010) and the video mode (0040:0049)
; found at start, which SHUTDOWN_GRAPHICS_MODE restores.
VGA_MODE EQU 5

GAMELIB_TEXT SEGMENT BYTE PUBLIC 'CODE'
EXTRN vga_mode_descriptor:NEAR
; Nothing uses these names, but the modules that define them are in the original image: some library module
; declares them.
EXTRN banked16_mode_descriptor:NEAR, map_alternating_scanlines:FAR
GAMELIB_TEXT ENDS
EXTRN _strdup:FAR

DGROUP GROUP _DATA
_DATA SEGMENT WORD PUBLIC 'DATA'
ASSUME DS:DGROUP
PUBLIC MODE_TABLE, SAVED_BIOS_MODE, SAVED_BIOS_EQUIPMENT
MODE_TABLE DW 6                         ; highest mode number
    DW 0                                ; mode 1
    DW 0                                ; mode 2
    DW 0                                ; mode 3 (banked16_mode_descriptor, not installed)
    DW 0                                ; mode 4
    DW OFFSET vga_mode_descriptor       ; mode 5 = VGA_MODE
    DW 0                                ; mode 6
SAVED_BIOS_MODE DB 0
SAVED_BIOS_EQUIPMENT DW 0
_DATA ENDS
END
