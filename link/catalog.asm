; The resident resource catalog: what the window library finds when no resource file is open. It is the in-memory form
; of an ordinary resource-file catalog (see OPENMAP and FIND_RESOURCE_ENTRY in catalog_lookup.asm), made of a 10-byte
; header and 21 records of 15 bytes: the 4-character resource type, then the 11-byte catalog entry
;
;     DW id                      resource id (searched in order of type, then id)
;     DD address                 far pointer to the data (file offset in an ordinary catalog)
;     DW size                    low 16 bits of the size
;     DB attributes + size bits  attributes in the high nibble, size bits 16 to 19 in the low nibble
;     DW handle                  filled in when the resource is first used (0 here)
;
; The header holds DW 0C005h, 0 (unread by the lookup), the near address of the catalog's handle record
; resident_handle_flags (its flags word and the segment of this catalog, defined in catalog_lookup.asm), and two zero words.
; The types are those of the Macintosh resource manager: sounds, dialogs, string lists, cursors, fonts and the
; control, window and menu definition procedures ('CDEF', 'WDEF', 'MDEF').
;
; The data in RESOURCE_DATA is addressed from its first label. The original MZ relocation table of overlay 17 keeps the
; seven pointers with a displacement together as one group in descending order and the first apart: RTLink keys a
; symbol with a displacement apart from the same symbol without one (probe: build/workers/w1_linkaids, h4/h5).

DGROUP GROUP _DATA
_DATA SEGMENT WORD PUBLIC 'DATA'
EXTRN ALERT_20:BYTE, ALERT_30:BYTE, ALERT_40:BYTE, resident_handle_flags:WORD
_DATA ENDS
EXTRN RES_SND_1:BYTE
EXTRN DEFAULT_CURSOR:BYTE
EXTRN SYSTEM_FONT:BYTE
EXTRN ITEM_PROC_0:BYTE
EXTRN ITEM_PROC_1:BYTE
EXTRN ITEM_PROC_2:BYTE
EXTRN ITEM_PROC_3:BYTE
EXTRN ITEM_PROC_4:BYTE
EXTRN ITEM_PROC_5:BYTE
EXTRN ITEM_PROC_6:BYTE
EXTRN ITEM_PROC_7:BYTE

; Attributes (READ_RESOURCE_PAYLOAD and MATERIALIZE_RESOURCE test these bits of the attribute byte).
IN_MEMORY EQU 010h       ; the address is the data itself, not a file offset
PRELOAD   EQU 020h       ; loaded when the catalog is opened
PURGEABLE EQU 040h       ; marked purgeable after loading
RELOCATED EQU 080h       ; moved to its own place and locked after loading

; The type is written as two character pairs (high word, low word of the 32-bit value 'DLOG' = 444C4F47h).
RESOURCE MACRO tag_high, tag_low, id, address, bytes, attributes
    DW tag_low, tag_high
    DW id
    DD address
    DW bytes
    DB attributes
    DW 0
ENDM

CATALOG_FAR SEGMENT PARA PUBLIC 'FAR_DATA'
PUBLIC LEGACY_CATALOG
LEGACY_CATALOG DW 0C005h, 0
    DW OFFSET DGROUP:resident_handle_flags, 0, 0
    RESOURCE 'S','ND',  -1,   RES_SND_1,     8,    IN_MEMORY
    RESOURCE 'S','ND',  -2,   RES_SND_1+08h, 14,   IN_MEMORY
    RESOURCE 'DL','OG', -100, RES_SND_1+016h,  80,   IN_MEMORY
    RESOURCE 'ST','RL', -100, RES_SND_1+066h,  193,  IN_MEMORY
    RESOURCE 'DL','OG', -200, RES_SND_1+0127h,  55,   IN_MEMORY
    RESOURCE 'DL','OG', -201, RES_SND_1+015Eh,  86,   IN_MEMORY
    RESOURCE 'DL','OG', -202, RES_SND_1+01B4h,  131,  IN_MEMORY
    RESOURCE 'DL','OG', -203, RES_SND_1+0237h,  120,  IN_MEMORY
    RESOURCE 'DL','OG', -20,  DGROUP:ALERT_20, 57, <IN_MEMORY OR PURGEABLE>
    RESOURCE 'DL','OG', -30,  DGROUP:ALERT_30, 38, <IN_MEMORY OR PURGEABLE>
    RESOURCE 'DL','OG', -40,  DGROUP:ALERT_40, 54, <IN_MEMORY OR PURGEABLE>
    RESOURCE 'CU','RS', 0,    DEFAULT_CURSOR, 68,  IN_MEMORY
    RESOURCE 'FO','NT', 0,    SYSTEM_FONT,    1527, IN_MEMORY
    RESOURCE 'CD','EF', -1,   ITEM_PROC_0,    4,   IN_MEMORY
    RESOURCE 'WD','EF', -1,   ITEM_PROC_1,    4,   IN_MEMORY
    RESOURCE 'CD','EF', -2,   ITEM_PROC_2,    4,   IN_MEMORY
    RESOURCE 'WD','EF', -2,   ITEM_PROC_3,    4,   IN_MEMORY
    RESOURCE 'CD','EF', -3,   ITEM_PROC_4,    4,   IN_MEMORY
    RESOURCE 'CD','EF', -4,   ITEM_PROC_5,    4,   IN_MEMORY
    RESOURCE 'CD','EF', -5,   ITEM_PROC_6,    4,   IN_MEMORY
    RESOURCE 'MD','EF', 0,    ITEM_PROC_7,    4,   IN_MEMORY
CATALOG_FAR ENDS
END
