; Definition procedures of the resident catalog (catalog.asm): window ('WDEF'), control ('CDEF') and menu ('MDEF')
; definition resources. Each resource is one far pointer to the routine, alone in a segment of its own because the
; catalog addresses a resource by segment. The item-creating routines are those of windisp.asm and itemdlg.asm; the
; control id of a dialog item (see resources.asm) selects its CDEF. The routine names are ours: LIST_ITEM_HANDLER
; handles keys, a blinking cursor and a character filter like an edit field, and FIELD_ITEM_CALLBACK is a menu.
;
;   ITEM_PROC_0  CDEF -1  push button
;   ITEM_PROC_1  WDEF -1  window frame
;   ITEM_PROC_2  CDEF -2  edit field
;   ITEM_PROC_3  WDEF -2  grid
;   ITEM_PROC_4  CDEF -3  grid item
;   ITEM_PROC_5  CDEF -4  slider
;   ITEM_PROC_6  CDEF -5  static text
;   ITEM_PROC_7  MDEF 0   menu (FIELD_ITEM_CALLBACK measures item texts, '-' separators, key letters)

EXTRN DEFAULT_ITEM_HANDLER:FAR
EXTRN WINDOW_FRAME_ITEM_HANDLER:FAR
EXTRN LIST_ITEM_HANDLER:FAR
EXTRN GRID_ITEM_HANDLER:FAR
EXTRN GRID_ITEM_CALLBACK:FAR
EXTRN SLIDER_ITEM_CALLBACK:FAR
EXTRN TEXT_ITEM_CALLBACK:FAR
EXTRN FIELD_ITEM_CALLBACK:FAR

DEFINITION_PROCEDURE MACRO segment_name, public_name, routine
segment_name SEGMENT PARA PUBLIC 'FAR_DATA'
PUBLIC public_name
public_name DD routine
segment_name ENDS
ENDM

DEFINITION_PROCEDURE PROC0_FAR, ITEM_PROC_0, DEFAULT_ITEM_HANDLER
DEFINITION_PROCEDURE PROC1_FAR, ITEM_PROC_1, WINDOW_FRAME_ITEM_HANDLER
DEFINITION_PROCEDURE PROC2_FAR, ITEM_PROC_2, LIST_ITEM_HANDLER
DEFINITION_PROCEDURE PROC3_FAR, ITEM_PROC_3, GRID_ITEM_HANDLER
DEFINITION_PROCEDURE PROC4_FAR, ITEM_PROC_4, GRID_ITEM_CALLBACK
DEFINITION_PROCEDURE PROC5_FAR, ITEM_PROC_5, SLIDER_ITEM_CALLBACK
DEFINITION_PROCEDURE PROC6_FAR, ITEM_PROC_6, TEXT_ITEM_CALLBACK
DEFINITION_PROCEDURE PROC7_FAR, ITEM_PROC_7, FIELD_ITEM_CALLBACK
END
