; Alert dialog templates kept in DGROUP, probably so that they need no heap memory (the resident catalog marks them
; in memory and purgeable). GFXERR shows them: DLOG -20 confirm_action, -30 show_message (draw, movecave and intrface
; errors), -40 confirm_quit (CTRL: save or load slot errors). The format is the one of RES_DLOG_* in resources.asm.

; Dialog templates ('DLOG'): DIALOG gives the window rectangle, the item selected first (1-based, 0: none) and the
; number of items that follow. Every item starts with the id of the control definition ('CDEF') that creates it:
;   -1 push button   rectangle, key, label        (the key is underlined in the label; 1Bh is Esc, 4 is Ctrl-D)
;   -2 edit field    rectangle, capacity     (single-line text entry: the capacity is its maximum length in characters)
;   -4 slider        rectangle, parameter    (scroll bar)
;   -5 static text   rectangle, text              (the empty text is filled in at run time)
; Rectangles are top, left, bottom, right in window coordinates. In labels 1Bh and 1Dh print the Esc and Ctrl key caps
; of the system font; a CR (0Dh) in a text starts a new line.
ESC_KEY EQU 01Bh
ESC_CAP EQU 01Bh
CTRL_CAP EQU 01Dh

DIALOG MACRO top, left, bottom, right, selected, items
    DW top, left, bottom, right, selected, items
ENDM

BUTTON MACRO top, left, bottom, right, key, label
    DW -1, top, left, bottom, right, key
    DB label, 0
ENDM

EDIT_FIELD MACRO top, left, bottom, right, capacity
    DW -2, top, left, bottom, right, capacity
ENDM

SLIDER MACRO top, left, bottom, right, parameter
    DW -4, top, left, bottom, right, parameter
ENDM

STATIC_TEXT MACRO top, left, bottom, right, text
    DW -5, top, left, bottom, right
    IFB <text>
    DB 0
    ELSE
    DB text, 0
    ENDIF
ENDM

DGROUP GROUP _DATA
_DATA SEGMENT WORD PUBLIC 'DATA'
ASSUME DS:DGROUP
PUBLIC ALERT_20
ALERT_20 LABEL BYTE                   ; DLOG -20: Ok / Cancel (confirm_action), the text is item 3
    DIALOG 50, 50, 150, 270, 1, 3
    BUTTON 78, 15, 95, 65, 'O', <'Ok'>
    BUTTON 78, 155, 95, 205, 'C', <'Cancel'>
    STATIC_TEXT 2, 5, 77, 218
PUBLIC ALERT_30
ALERT_30 LABEL BYTE                   ; DLOG -30: Ok (show_message), the text is item 2
    DIALOG 50, 50, 150, 270, 1, 2
    BUTTON 78, 95, 95, 125, 'O', <'Ok'>
    STATIC_TEXT 2, 10, 197, 218
PUBLIC ALERT_40
ALERT_40 LABEL BYTE                   ; DLOG -40: Yes / No (confirm_quit), the text is item 3
    DIALOG 60, 50, 130, 270, 1, 3
    BUTTON 48, 15, 65, 55, 'Y', <'Yes'>
    BUTTON 48, 165, 65, 205, 'N', <'No'>
    STATIC_TEXT 2, 5, 47, 218
_DATA ENDS
END
