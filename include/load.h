/* Loading levels, characters and their images. */
typedef void (*LevelFrameProc)(void);

typedef void (*LevelFrameProc)(void);

extern byte OppBank[2];
extern Handle SwordFrames;
extern const char *resource_files[3];
extern const char *LevelRsrcFiles[7];
extern int BGSetMarkedPurgeable;
extern const int Level1stOverlay[7];
extern LevelFrameProc LevelFrameFunc[7];
extern sbyte LastOppTypeLoaded;
extern int *Opp1stRange[11];
extern int Need1stImg[8];
extern int NeedLastImg[8];

void CheckLoadedOppSet(sbyte kind);
void _fastcall clear_special_sequence_flag(int i);
void OpenLevelRsrcFiles(byte current, byte previous);
int load_resource_error(Handle resource);
void UnloadFrom(int first);
void report_resource_path(const char far *path);
void LoadFlaskSet(void);
void LoadLevel(sbyte number);
int NeedOppOverlay(sbyte kind, int index);
void CheckBPort(void);
int _fastcall GetSwordFrameImg(word index);
void LoadLevelMap(sbyte map);
void LoadLevelMinimum(sbyte number);
void UnloadPiecesData(void);
void LoadCodeOverlays(byte background_kind, byte opponent_kind);
void LoadBGSet(int palette);
void LoadPiecesData(void);
void PreloadRoomData(byte room);
void SetKidPalette(sbyte kind);
void SetPrinceLevelSpecPtrs(byte kind);
void UnloadLevel(int first);
void LoadOppSet(sbyte kind);
void LoadSwordSet(sbyte kind);
void UnloadSet(int set);
