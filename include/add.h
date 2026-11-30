/* ADD */

extern BFITEM far BackTable[130];
extern BFITEM far ForeTable[100];
extern MIDITEM far MidTable[30];
extern OBJITEM ObjTable[30];
extern PEELINFO PeelInfo;

int AddBImgToBTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
int AddBFImgToBTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void _fastcall AddCharObj(byte kind);
int AddFImgToFTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void SetupKid(void);
int _fastcall AddImgInfoToBFItem(byte set, IMAGEPOS *placement, int image, BFITEM far *item, sbyte x, sbyte y, byte order, byte layer);
int _fastcall AddMid(byte set, int image, int x, int y, byte order);
void _fastcall AddPeel(int left, int right, int top, int height, sbyte owner, sbyte kind);
void CheckBGSetImg(int index);
void SetupFireball(void);
void ForceOppRedraw(void);
BFITEM far *_fastcall GetBackTableImgRow(int image, sbyte column, sbyte row);
int GetPeelIdxForCharIdx(sbyte owner, int occurrence);
void ZeroPeels(void);
SHAPESIZE far *GetSetImgSize(SHAPELIST *set, int index, SHAPESIZE far *size);
SHAPEINFO far *GetSetShapeItem(SHAPELIST *set, int image, SHAPEINFO far *item);
void Kid1(void);
void MarkPeelForeBufs(void);
void Opponent1(void);
void Peel(void);
void SetupComix(void);
void SetupChar(void);
int AddBFImgToFTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void AddChars(void);
void SavePeel(sbyte owner, sbyte occurrence);
void CheckOppSetImg(int index);
void SetupFlask(void);
void CheckKidSetImg(int index);
int _fastcall SetupOpponent(void);
void _fastcall SetupSword(byte kind);
