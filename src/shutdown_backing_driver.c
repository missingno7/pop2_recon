#include <dos.h>
#include "types.h"
#include "heap.h"

/* A backing-store driver takes its function number in AL: 1 open, 2 close, 4 read, 5 write. */
typedef unsigned long (_fastcall *BACKINGDRIVER)(byte function);

void shutdown_backing_driver(void)
{
    if (FP_OFF(heap_state.backing_driver) | FP_SEG(heap_state.backing_driver)) {
        ((BACKINGDRIVER)heap_state.backing_driver)(2);
        FP_OFF(heap_state.backing_driver) = 0;
        FP_SEG(heap_state.backing_driver) = 0;
    }
}
