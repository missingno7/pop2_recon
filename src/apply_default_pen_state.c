#include "types.h"
#include "graf.h"

/* The pen mode and colour of the current port go back to the default port's. */
void far pascal APPLY_DEFAULT_PEN_STATE(void)
{
    PORT *port = Graf;

    port->pen_mode = default_port.pen_mode;
    port->foreground = default_port.foreground;
}
