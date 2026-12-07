; Built-in resources of the window library, addressed by the resident catalog (catalog.asm): two PC-speaker sounds,
; the dialog of the DOS critical-error handler with its message list, and four more dialogs (messages, file chooser).
; These are the resources the library uses when no resource file is open.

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

; Speaker sound (type 0): DB 0; DW ticks per second; then events of DW frequency in Hz, DB length in ticks.
; Frequency 0 is a rest; a frequency below 13h ends the sound (1: set sweep, 2: set cue). The end event of both
; sounds lacks its length byte: the interrupt routine reads one byte past the resource.
SPEAKER_END EQU 012h

RESOURCE_DATA SEGMENT PARA PUBLIC 'FAR_DATA'
PUBLIC RES_SND_1
RES_SND_1 LABEL BYTE                      ; SND -1: 1000 Hz for 20 ticks (one third of a second)
    DB 0
    DW 60
    DW 1000
    DB 20
    DW SPEAKER_END                       ; its length byte is missing
PUBLIC RES_SND_2
RES_SND_2 LABEL BYTE                      ; SND -2: 150 Hz, rest, 125 Hz, 6 ticks each (the error buzz)
    DB 0
    DW 60
    DW 150
    DB 6
    DW 0
    DB 6
    DW 125
    DB 6
    DW SPEAKER_END                       ; its length byte is missing

PUBLIC RES_DLOG_100
RES_DLOG_100 LABEL BYTE                   ; DLOG -100: critical disk error: Abort, Cancel or Retry
    DIALOG 50, 53, 103, 267, 3, 4
    BUTTON 36, 4, 49, 70, 'A', <'Abort'>
    BUTTON 36, 74, 49, 140, ESC_KEY, <'Cancel ', ESC_CAP>
    BUTTON 36, 144, 49, 210, 'R', <'Retry'>
    STATIC_TEXT 4, 4, 34, 210
PUBLIC RES_STRL_100
RES_STRL_100 LABEL BYTE                   ; STRL -100: messages of the critical-error dialog: DB count, then the NUL-ended strings
    DB 6
    DB 'Disk error on drive %c:', 0
    DB 'Drive %c: not ready.', 0Dh, 'Please close the drive door.', 0
    DB 'Drive %c: is write protected.', 0Dh, 'Please adjust the write protect tab.', 0
    DB 'Printer error.', 0
    DB 'Printer out of paper.', 0
    DB 'System error.', 0

PUBLIC RES_DLOG_200
RES_DLOG_200 LABEL BYTE                   ; DLOG -200: message with an Ok button (the text is set at run time)
    DIALOG 50, 80, 95, 240, 1, 2
    BUTTON 28, 100, 41, 156, 'O', <'Ok'>
    STATIC_TEXT 4, 4, 24, 156, <'Invalid DOS path.'>
PUBLIC RES_DLOG_201
RES_DLOG_201 LABEL BYTE                   ; DLOG -201: yes/no question (the text is set at run time)
    DIALOG 50, 80, 95, 240, 2, 3
    BUTTON 28, 40, 41, 96, 'Y', <'Yes'>
    BUTTON 28, 100, 41, 156, 'N', <'No'>
    STATIC_TEXT 4, 4, 24, 156, <'File already exists.', 0Dh, 'Replace it?'>
PUBLIC RES_DLOG_202
RES_DLOG_202 LABEL BYTE                   ; DLOG -202: file chooser: drive, Okay and Cancel buttons, a path field of 64 characters, a scroll bar and text areas
    DIALOG 40, 25, 146, 295, 0, 8
    BUTTON 55, 150, 68, 240, 4, <'Drive ', CTRL_CAP, 'D'>
    BUTTON 72, 150, 85, 240, 0Fh, <'Okay ', CTRL_CAP, 'O'>
    BUTTON 89, 150, 102, 240, ESC_KEY, <'Cancel ', ESC_CAP>
    EDIT_FIELD 4, 4, 16, 266, 64
    SLIDER 30, 105, 102, 120, 1
    STATIC_TEXT 30, 124, 50, 266
    STATIC_TEXT 19, 4, 28, 266
    STATIC_TEXT 31, 5, 101, 105
PUBLIC RES_DLOG_203
RES_DLOG_203 LABEL BYTE                   ; DLOG -203: file-name entry: drive, Okay and Cancel buttons, a path field of 64 characters and a name field of 12
    DIALOG 40, 25, 111, 295, 0, 7
    BUTTON 54, 18, 67, 98, 4, <'Drive ', CTRL_CAP, 'D'>
    BUTTON 54, 102, 67, 182, 0Fh, <'Okay ', CTRL_CAP, 'O'>
    BUTTON 54, 186, 67, 266, ESC_KEY, <'Cancel ', ESC_CAP>
    EDIT_FIELD 4, 4, 16, 266, 64
    EDIT_FIELD 30, 4, 42, 104, 12
    STATIC_TEXT 30, 108, 50, 266
    STATIC_TEXT 19, 4, 28, 266
RESOURCE_DATA ENDS
END
