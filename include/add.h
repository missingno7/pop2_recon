/* ADD */

extern BFITEM far BackTable[130];
extern BFITEM far ForeTable[100];
extern MIDITEM far MidTable[30];
extern OBJITEM ObjTable[30];
extern PEELINFO PeelInfo;

void AddChars(void);
void Kid1(void);
int AddFImgToFTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void CheckOppSetImg(int index);
int _fastcall AddMid(byte set, int image, int x, int y, byte order);
void Opponent1(void);
void CheckKidSetImg(int index);
void ForceOppRedraw(void);
void SetupKid(void);
int GetPeelIdxForCharIdx(sbyte owner, int occurrence);
SHAPEINFO far *GetSetShapeItem(SHAPELIST *set, int image, SHAPEINFO far *item);
void ZeroPeels(void);
int AddBFImgToBTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void MarkPeelForeBufs(void);
void _fastcall SetupSword(byte kind);
void Peel(void);
BFITEM far *_fastcall GetBackTableImgRow(int image, sbyte column, sbyte row);
void SavePeel(sbyte owner, sbyte occurrence);
void SetupChar(void);
void _fastcall AddPeel(int left, int right, int top, int height, sbyte owner, sbyte kind);
int AddBFImgToFTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
void _fastcall AddCharObj(byte kind);
int AddBImgToBTable(byte tile, int image, sbyte x, sbyte y, byte order, byte layer);
int _fastcall SetupOpponent(void);
void SetupComix(void);
void SetupFireball(void);
SHAPESIZE far *GetSetImgSize(SHAPELIST *set, int index, SHAPESIZE far *size);
void SetupFlask(void);
void CheckBGSetImg(int index);
int _fastcall AddImgInfoToBFItem(byte set, IMAGEPOS *placement, int image, BFITEM far *item, sbyte x, sbyte y, byte order, byte layer);
