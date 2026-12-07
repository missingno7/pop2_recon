/* Dialogs: credits, menus, saved games and the hall of fame. */
struct save_slot_table {
    int count;
    char initials[10][25];
};

#pragma pack(1)
struct hall_record {
    char name[27];
    int score;
};

struct hall_table {
    int count;
    struct hall_record records[5];
};
#pragma pack()

extern int notice_state;

int SaveGame(struct save_slot_table far *slots, int slot);
void draw_main_menu(void);
void DrawCreditCategory(int id);
int GetCopyProtectionSymbol(void);
int ResumeGame(int slot);
void SetRebirthPtInitials(void);
struct hall_table far * HOFAddPlayer(struct hall_table far *table, int score, int *index);
int DialogFadeOut(void);
void DrawCopyProtectionDialog(word symbol, Handle asset, int attempt);
int IsValidTimeForDialog(void);
int SetRebirthPtKidStatus(void);
Rect far * compute_save_slot_rect(Rect far *rect, int index);
void InitDialog(void);
int WriteHallOfFameFile(struct hall_table far *table);
void GetHallOfFameName(struct hall_table far *table, int row);
int GetSaveGameLocation(struct save_slot_table far *slots, int saving);
void draw_save_slot_frame(Rect *rect, int selected);
struct hall_table far * InitHallOfFame(int score, int *index);
int DoCreditsDialog(void);
void draw_dialog_text_block(EDITFIELD far *block);
void DialogDrawStr(const char far *text, int font, int style, const POINT *point, const Rect far *rect, const POINT *bounds);
void SetOptionsFromDisk(void);
void DialogDrawStrId(int string_id, int font, int style, const POINT *point, const Rect far *rect, const POINT *range);
int main_menu_choice(void);
void CopyProtectionDialog(void);
void draw_menu_icon(int index, int selected);
int IsValidTimeForSaveGame(void);
Handle load_frame_asset(void);
void DialogResetToGamePlay(int restart_input);
void SubMenuDialog(void);
void DrawDialogFrame(Handle asset);
struct save_slot_table far * InitSavedGameStruct(void);
void draw_menu_label(int index, int selected);
void HallOfFameDialog(int score);
int change_menu_option(int option);
int ResumeGameDialog(void);
int DialogWaitFunc(void);
int * ComputeSymbolPt(int *p, int index);
int ShowHallOfFame(int hold);
void SaveRebirthPtStatus(int point_id);
void DialogDrawNumber(int number, const POINT *point, const Rect far *rect, const POINT *range);
int SaveGameDialog(void);
void DrawHallOfFameDialog(struct hall_table far *table);
void RemoveRebirthPt(void);
int * make_index_rect(int *p, int index);
void DrawCreditsPage(int first, int last);
void SetRebirthPtLevelStatus(void);
int DialogFadeIn(void);
void DrawSymbolBox(int index, int selected);
void draw_save_slots(struct save_slot_table far *slots, int saving);
void DrawSaveGameMsg(int selection);
int far * ComputeHallPlayerRect(int far *p, int index);
void SaveOptionsToDisk(void);
void draw_save_slot(struct save_slot_table far *slots, int index, int selected);
