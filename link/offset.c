/* Offset: the position inside a 32-pixel column that GetCol (CTRL) computes as (x - 4) % 32 and GetDist1 reads back
   (31 - Offset or Offset, by the direction of the character). CTRL only references it; the file that defines it is unknown. */
#include "types.h"

sbyte Offset;
