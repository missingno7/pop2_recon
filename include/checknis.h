/* CHECKNIS */

extern sbyte quote_index;

int CheckPlayNIS(int level, int previous_level);
int EraseScreenAfterNIS(int x);
int EraseScreenBeforeNIS(int sequence);
int IsLevelStartWithNISScreen(void);
int IsTimeForNIS(int level, int previous_level);
void DrawRoomFromNIS(sbyte room, sbyte level);
void DrawDeadKid(int install_palette);
int PlayNIS(int sequence);
