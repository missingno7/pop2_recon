/* DRAWRUIN */

extern DRAWPROC DrawRuinFunc[];

void DrawRuinFloor(DRAWCELL *cell);
void DrawRuinPosts(DRAWCELL *cell);
void DrawRuinDownPlate(DRAWCELL *cell);
void DrawRuinUpPlate(DRAWCELL *cell);
void DrawRuinRubble(DRAWCELL *cell);
void DrawRuinSpace(DRAWCELL *cell);
void RuinChangeCrevices(int reveal, sbyte room, sbyte column, sbyte row);
void DrawRuinBackWall(DRAWCELL *cell);
void RuinSetCreviceRevealed(int reveal);
void DrawRuinBlock(DRAWCELL *cell);
void DrawRuinBones(DRAWCELL *cell);
void DrawRuinCrevice(DRAWCELL *cell);
void DrawRuinExit1(DRAWCELL *cell);
void DrawRuinExit2(DRAWCELL *cell);
void DrawRuinExitMovable(DRAWCELL *cell);
void DrawRuinFlaw(DRAWCELL *cell);
void DrawRuinGate(DRAWCELL *cell);
void DrawRuinGateMovable(DRAWCELL *cell);
void DrawRuinLoose(DRAWCELL *cell);
void DrawRuinPillarBot(DRAWCELL *cell);
void DrawRuinPillarTop(DRAWCELL *cell);
void DrawRuinRubblePieces(DRAWCELL *cell);
void LoadRuinsDrawCode(void);
void RuinCheckCrevices(void);
