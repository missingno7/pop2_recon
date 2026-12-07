/* PRINCE */

extern byte key_down[];                /* by scan code */

extern int DoBlackOut;
extern int BlackOut;
extern PORT *main_port;
extern int Pause;
extern AmbientState ambient_state;
extern GAMESTATE GameState;
extern LEVELREC Level;
extern REBIRTHREC far *hRebirthSaved;
extern CHARREC Char;
extern CHARREC Opp;
extern CHARREC Kid;
extern CHARREC RoomOpp[5];
extern int Resume;
extern KIDINFO KidInfo;
extern int LastResume;
extern PORT *BPort;
extern word Player;
extern FRAMEREC Frame;
extern word RedrawFlag;
extern byte OppCharId[11];
extern byte CharOppId[15];

void AddRoomTrobs(void);
void read_gameport_controls(void);
char PlayOpeningSequence(void);
sbyte BoostMeter(void);
void ChangeMeters(void);
int toggle_sound(void);
void read_controls(void);
void CheckMeters(void);
void SetStartLevel(void);
void ClearKeyboard(void);
word PrincePoll(void);
void ignore_window_action(void *window, int action);
void ResetGame(void);
void GoWeightless(void);
int Input(void);
void KeepTime(void);
void CheckCheatKeys(word key);
char poll_and_clear_pending_state(void);
void PrinceCopy(Rect far *rect);
sbyte update_step_delta(void);
int PrepCut(int keep_screen);
void read_keyboard_controls(void);
void ResetData(void);
void ToggleInvertState(void);
sbyte *joystick_status(void);
