; 512 bytes of uninitialised DGROUP between the end of the data (_end, after c_common) and the C stack (class STACK, 1500h
; bytes, from the RTLink option). They hold two interrupt stacks of 256 bytes that interrupt routines switch to when they run
; on a foreign stack, and are never initialised:
;   _end+000h .. _end+0FFh  top at _end+100h: speaker, digital and MIDI completion routines (dos_sound_runtime.asm)
;   _end+100h .. _end+1FFh  top at _end+200h: the mouse callback (cursor_and_bitmap_frontend.asm)
; INSTALL_TIMER_HOOK and the remove routine (timer_hooks.asm) set SP to _end itself, but only when their caller's SS is not
; DGROUP; that top lies below this area and grows into the end of c_common. Which original module declares the segment is not known.
; Only its size is fixed by the original: the stack segment (SS 39DAh in the MZ header, SP 1500h) starts 512 bytes after _end,
; rounded up to a paragraph.

INTERRUPT_STACK SEGMENT WORD PUBLIC 'STACK'
    DB 512 DUP (?)
INTERRUPT_STACK ENDS
DGROUP GROUP INTERRUPT_STACK
END
