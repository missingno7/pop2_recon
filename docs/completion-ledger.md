# Completion ledger

Living list of what stands between the reconstruction and its definition of done (docs/roadmap.md).
The supervisor keeps it; workers report in their final answers. Numbers from `python tools/validate.py`
and `tools/metrics.py` at the date given.

## Baseline (2026-12-07, main ed7feb0)

| Measure | Value | Source |
|---|---|---|
| Image bytes equal | 280,476 of 280,476 | whole link |
| Relocation records in original position | 706 of 4,774 (depends on 5 placeholder prefix names); **4,039 on 2026-12-07 (2fa2f4e)**, 1,361 file bytes differ | whole link |
| File bytes outside relocation tables that differ | 0 | whole link |
| Exact C functions | 1,253 (192,382 bytes) | manifest |
| Exact ASM functions | 381 (45,185 bytes) + 22 code tables (1,085 bytes) | manifest |
| Pinned / rebuilt runtime | 86 members, 12,322 bytes / 2 members, 7,784 bytes | manifest |
| Bytes without an owner kind | 21,718: overlay-17 20,735, root 978, overlay-16 4, overlay-2 1 | metrics.py |
| Of these, from `link/` modules | about 5,110 far-data bytes plus alerts/mode-table DGROUP bytes; the rest is data of accepted sources (data has no owner kind) | POP.MAP |
| Forced symbols | `ALERT_20`, `__aFahdiff` (layout/link-plan.json `force`) | link plan |
| Placeholder prefix names | 5 (`ALWAYS UNKNOWN_0..4`) | link plan |
| Generated variables / link fills | 0 / 0 | whole-link.json |
| Exact functions without an anchored original name | 522 (194 C, 328 ASM) | targets.json |
| Debt ledgers | all empty except immediate-witness 1 (now 0) and C-origin 1 (EmptyRect) | evidence/ |
| Source artifacts | 101 `do`-`while`, 26 `goto` (collide 12, anim 6, xlatgraf 6, final 2), 29 local structs, 7 real hand alignment bytes (not 18), 43 `unknown`/`pad` names | build/workers/w1_natinv |
| Public symbol order (PUBDEF residues vs original tables) | 30 of 275 publics in an allowed position | hd/exact.py |

## Workstreams

| # | Stream | Tier | State | Next / acceptance |
|---|---|---|---|---|
| 1 | Relocation order, headers | Opus (supervisor) | **4,103 of 4,774 in place** (header refit dialog/custom/draw/move; 4,039 at 2fa2f4e): scaffold-free link; heap variables as one HEAPVARS object (INIT/library registered extra names); DRAW's extra id is a link-script prefix name (`UNDEFINE DUMPTABLE`, one of five candidates, unproven; Fable w5_draw). Remaining: root 474, overlay-2 100, overlay-3 49, overlay-17 91, overlays 4-7 small; 3 unknown prefix names. Earlier: **21 headers published** (2026-12-07): 857 of 4,774 records in place (was 706), 148/275 publics placed. **Six open files solved** (w3_joint, 2026-12-07): include order plus own-header order; 1,301 of 4,774 records in place, 6,613 file bytes differ. Model fixes: own-header data externs move with the header base; ties resolve to the latest touch (first forward reference, keywords excluded). custom.h's plate data declarations sit among the prototypes (13 contiguous slots are impossible). ctrl and move orders disturb most declarations (62/92, 71/109): fitted, not natural. Unexplained: ctrl measured shift 16 vs predicted 18; measured header costs differ for anim, draw, intrface, load, move, resc. Prototype order can change code (act.c DoJumpHigh call order depends on ctrl.h order). Finding: prototype order inside a header never changes code (all 64 files exact with the 21 solved orders applied); only the include position of the own header does. Residues re-measured. | Solve each own-header prototype order from the original tables, then include position where needed; gate + whole link; relocation records in place must rise. |
| 2 | Link scaffolding | Opus | **Removed on v11** (b947cb0): MLIBCE, UNDEFINE ALERT_20, no VARS, catalog by displacement; image equal, records in place 1,236 until refit (w4_refit). Found (w1_linkaids): `__aFahdiff` comes from the combined MLIBCE (MLIBCR+LIBH+EM+MLIBFP, as MSC 6.00 SETUP builds it; same link with the pinned LIB and the DDK file); `ALERT_20` is an RTLink `UNDEFINE` directive (fills one of the five prefix slots); VARS.OBJ then holds nothing. All image bytes stay equal, but records in place drop 706 -> 573 until the symbol order counts these registrations: land together with stream 1. The catalog addressed resources as one label plus displacements (relocation groups); the alerts' real symbol is probably not at 1D74. Open: 4 prefix names (no relocation names them), owner of MODE_TABLE (its unused EXTRNs are MASM's). | Integrate MLIBCE + UNDEFINE + no VARS with the header orders; proposal diffs in build/workers/w1_linkaids/proposal. |
| 3 | `link/` data ownership | Sonnet | Readable typed sources merged (objects identical): frame table (C), dialog templates, catalog, font, cursor, speaker sounds, mode table decoded; owners of the window-library data unknown (DOS only). | Owner module, type, language per contribution; typed source where strong. |
| 4 | EmptyRect C-origin debt | Opus -> Fable | **Resolved: DOS assembly.** Fable found independent evidence (sibling idioms, census of 77,390 C instructions, 3,305 compiles); reclassified `dos_native_asm`. Earlier: Opus blocked after about 110 compiles (MSC 5.10/6.00/6.00A, best 36/34 bytes): 3B compare form with dead CX/DX and `mov ax,1` before `les` never occur in accepted C (99 vs 4 census). Escalated to Fable (w2_emptyrect_fable). | Exact C, or independent evidence of DOS assembly origin, or documented limit. |
| 5 | `__NHEAP_DESC@20ec` | Opus | **Resolved**: the operand is an address. The pinned nheapchk, nmemmax and crt0 members carry DGROUP fixups to `__nheap_desc` at 0x20ec; nmalloc's own two equal fields give internal consensus; debt ledger emptied. | done |
| 6 | Cross-platform names | Sonnet | **15 strong pairings renamed** (2026-12-07, 3335890; prototype positions kept, 66 groups re-gated, whole link unchanged). 2 of the 17 pairings not applied (see build/workers/w1_xplat/renames.json). About 440 descriptive names remain, about 400 DOS-only (window, item, event libraries, drivers). | Further pairings only with independent evidence. |
| 7 | Natural source | Haiku inventory; Sonnet | FINAL's 2 `goto` removed (gate exact); 24 kept with reasons: GetFwdDist shared blocks, AnimNew error exit and mid-loop entries, xlatgraf exits (label ids) (build/workers/w2_goto) | Per-construct plain-form trials gated by the strict compare. |
| 8 | Semantics | Sonnet | 141 fields classified (build/workers/w1_semantic/fields.json, constants.json): 103 active, 11 situational, 11 unused, 14 indeterminate; renames queued. | Field classification with uses; renames that do not change code. |
| 9 | Build and proof audit | Opus | done (w1_audit), findings below | |

## Audit findings to act on (w1_audit, 2026-12-07)

1. The whole link loads the original EXE although it never uses it (`tools/whole_link.py` `link()` calls `Oracle.load`); no build-only mode. -> separate Build and Verify.
2. RTLUTILS.LIB is byte-patched in place (`whole_link.py` splice); its dictionary keeps stale publics. -> build the library with the pinned LIB.EXE.
3. **Done (v11):** `link/` modules are not hash-pinned and could carry code bytes unnoticed. -> sha pin per row, refuse initialized code bytes in `link/` objects.
4. ASM-origin markers "near RET / near call without PUSH CS" are contradicted by accepted C (`near` functions in anim.c, `_fastcall` in add.c); 16 owners (471 bytes) rest only on them, about 21 more on INT/test/xor only; InitPort names no marker. origin.py checks only one direction. -> recalibrate on v1.1 C owners, re-review.
5. 423 owners (162 ASM, 20,472 bytes) have no recorded entry witness; ASM split points are hypotheses. -> record near-call/jump-table witnesses; report unwitnessed ASM extents separately.
6. **Done (v11):** all 1,628 claims checked at their POP.MAP linear address in every whole link. Was: per-component placement rules grant ownership while the whole link that places everything grants none. -> check claimed publics against POP.MAP addresses in validation.
7. **Mostly done (v11):** acceptance.md, roadmap.md, manifest status corrected; open: bootstrap-status.md, rtlink.md overlay numbers, runtime-fixups.md DGROUP 30f3. Was: stale manifest `structural_link_status` UNRECOVERED, acceptance.md pre-1.0 numbers (DGROUP 30f3, runtime counts, overlay facts, "no hybrid executable", 12 C-origin owners), whole_link.py docstring, roadmap overlay-17 row.
8. Whole-link equality proves addresses, not names (aliases): state the limit.

## Open hypotheses

- ASM origin wave 2 (w9, 2026-12-08): of the 19 hypotheses, SHUTDOWN_BACKING_DRIVER is C (msc600a /Oegil /Gc from the canonical heap.h; the MASM and MSC fixup forms link to the same bytes and leave no relocation record, so the fixup form is no evidence; transfer_backing_record split into initialize_backing_driver, the C shutdown_backing_driver and transfer_backing_record). 16 are decided asm: by the same-file rule (SELECT_ITEM_BY_INDEX, ACTIVATE_WINDOW, LOAD_ITEM_LIST, RELEASE_LOADED_DRIVER, RESET_SOUND_DRIVERS), by census idioms over every pinned profile (STORE_BYTE_IN_INDEXED_SLOT, POINT_IN_RECTANGLE, PAINT_GRID_ITEMS, COPY_CURRENT_PORT_ORIGIN, SET_RELATIVE_PEN_STATE, PGETSIZE's DS:SI register ABI, DRAWSTRING and MEASURE_NUL_TERMINATED_TEXT's SUB AX,AX strlen, SectRect) or by placement (BANKED16/VGA_MODE_EXIT at odd addresses). SectRect returns to dos_native_asm (DS push/LDS/POP DS, REP STOSW, EmptyRect idiom; FM CLIPRECT.C was rewritten in assembly for DOS). Left, indistinguishable: CGA_MODE_EXIT and INVALID_DRIVER_STUB. MSC 5.10 found no exact C among the 13 reopened owners: their 5.10-like epilogues come with idioms 5.10 does not emit.

- ASM origin (w8, 2026-12-08): marker recalibration over all owners plus a 385-compile census (msc510/600/600a): six markers are MSC 5.10 output in their broad form and were narrowed; 13 owners (523 bytes) became hypotheses, SectRect became C-origin debt. Of the 22 earlier hypotheses, 15 are decided assembly by census idioms (198c, 19aa, 7a77, 7d5a, 0316, 4c20, 591f, c0ce, c124, b9af, a51a, ac68, ad69), the shipped library (`__NFREE` = mlibcr.lib nmalloc.asm) or the same-source rule (b954), and APPLY_DEFAULT_PEN_STATE is C (rectangle_text split into three GAMEB members). Left: 19 hypotheses (579 bytes): SHUTDOWN_BACKING_DRIVER compiles as C (msc600a `_fastcall` union, build/workers/w8_asmc_heap/s3.c) but its neighbours are decisive asm and the binding form differs; four one-byte/four-byte stubs are C-possible; SELECT_ITEM_BY_INDEX near miss (msc510 /Os stores the temp); the 13 demoted fit MSC 5.10 epilogues: try msc510 C. Shipped-library fact: all 110 `.c` members of mlibcr.lib carry COMENT 9D and A1, the `.asm` members neither.

- Move (root:1129:50c0, accepted C msc600 /Oes) may be hand-assembled too: it ends with a linker pad like the odd-length assembly routines, while the /Oe C modules beside it end in the compiler's own nop (w2_emptyrect_fable).
- ASM origin re-review (w2_origin): 347 of 381 ASM owners have decisive markers; 23 (559 bytes) are hypotheses, several shaped like MSC output (pascal wrappers 1129:0316, 4c20, c0ce, 8cb0, b954, c124; frameless a51a, b9af, c14c; case conversion 1000:ac68, ad69). Pending integration with a two-direction origin check.

- ASM hypotheses tried as C (w3_asmhyp): APPLY_DEFAULT_PEN_STATE (1129:c14c) is exact C (`msc600 /Oes`, build/workers/w3_asmhyp/pen2.c) but sits in the rectangle_text_trailer ASM group: split the group, then claim it as C. New decisive marker: a Pascal call followed by `pop bp` without `mov sp,bp` (14 ASM owners, 0 C; every MSC profile emits `mov sp,bp`): wrappers 4c20, c0ce, 0316, 8cb0, c124, b954 move from hypothesis to asm. Near miss SHUTDOWN_BACKING_DRIVER 2758 (`_fastcall` far driver pointer; null test word order).

- Header order rule (w2_hdrrule): no single rule fits. Sorted headers fit some files beyond chance: final and rooftops exactly with ASCII-sorted declaration lines, drawtemp alphabetical with DrawTempDownPlate/UpPlate after Posts (drawruin shows the same pair; perhaps DOS names like Press/Push). ACT excludes alphabetical, definition, FM and Mac order for any base (DoStepFwd 30, DoTurnEngarde 34, Drop 39). FM Towns and Mac function order equal definition order. ctrl, custom, move and prince have no order consistent with the tables at all: the model or other declarations are wrong there, not the header order. Fitted orders elsewhere are one consistent choice among many (uncertainty kept).

## Remaining relocation misses (w4_refit 4,070; w6_lib 4,124)

- About 610 of 704 lie in library-member name runs (GAMELIB_TEXT, SHAPE, CRT _TEXT, DLGHELP, FADE, GFXERR, INTRFACE, LGRAF, UTIL, ANIM, DISSOLVE; overlay 17 catalog/_DATA names): the original members' PUBLIC/EXTRN sets or PUBDEF order differ from ours (no global variant fits: library order, worklist, EXTDEF-time registration, case). Synthetic `ALIGNMENT_*` publics (14 names in 8 groups) removed: gate rule "Nameless alignment byte" (994d77d), 4,093 in place. 8 more removed (itemdlg, rectangle_text_trailer, windisp; 1a267f3): 4,103 in place. Left as drafts: three single zero bytes at an object's end (BANKED16_BOUNDARY_ALIGNMENT, MODE_BOUNDARY_FILL, ALIGN_B12D) - the rule does not cover the object end.
- 2026-12-08 (w6_lib): RTLink files a module's records under a key set by COMENT A1, and every name a module exports is numbered. `unpack/lz` and `resc/load_resource_copy` are assembled with MASM /Zi (A1 in the original), keyboard drops five and the cursor frontend three PUBLICs nobody references (claims on unexported PROCs, acceptance.md): 4,124 in place. Open lead: `release_near_buffer`'s original module has no A1, which no pinned MSC (5.10, 6.00, 6.00A) omits; as MASM it gives about +13, but that would be a new ASM hypothesis without decisive bytes. Region shifts left (original id minus ours): DLGHELP -10/-11 partly explained, FADE -7, ANIM +2/+3, SHAPE/UTIL/GFXERR -1 then XLATGRAF/DISSOLVE/INTRFACE -2 (step at WINDOW_HEAD, DRAW_RECORD_RANGE or GRAPHICS_MODE), CRT about -3, GAMEB about +4; MASM PUBDEF order is symbol-table order, so ASM members' order depends on their unknown original names. Rejected: dropping unreferenced publics of load_sound_driver, dos_sound_runtime, ems_driver, movable_blocks (all lower).
- 29 are `$$OVLMGR` records (cause unknown); the rest game ties (CTRL ACT_TEXT, NIS, LOAD: no reachable order).

## Negative results

- Object-end zero bytes as linker alignment (align b9d38c1, not merged): ending banked16_mode, packed_video_modes and itemdlg one byte earlier is gate-exact and image-equal (next contributions are WORD-aligned), but records in place fall 4,103 -> 4,083 (root): the original registers names there; which of the three was not split.

- Prototype order "changes code": mostly false (FRAME-7 keys depend on absolute ids), but act.c DoJumpHigh's call order does follow ctrl.h order (rule unknown; checked by compiling).
- EmptyRect: see build/workers/w1_emptyrect and wave_1101 notes for all C forms and flags tried.

- `$$OVLMGR` records (w7_ovl, 2026-12-08): all 29 come from the pinned ovlmgr member (no A1). RTLink 6.10 registers its own names (`$$RTLPATHSEARCH`, `$$RTLOVL_CONVERT_VAL`, `$$RTLEXPANDSECTION`, ...) after every script name in one fixed order; the original order needs them in another order (likely another RTLink revision) and also exact id totals before `$$MAIN` and RTLUTILS. Rejected: RTLUTILS member order, ovlmgr A1, rebuilt RTCOMMON/EXPAND changes, library pass order, placeholder positions.
- Name-set fits are unreliable (w7_lib, 2026-12-08): a change of one name count moves keys between hash buckets in large runs, so record counts swing about ±60 per name. Count-raising but unsupported changes are not taken: INTRFACE's 3 static strings public (4,136), plus ANIM's 2 tables (4,148); FM Towns lists neither. Keyboard with its 5 PUBLICs restored scores fewer records (4,088) but more kept neighbour pairs (4,466 against 4,455), so the accepted keyboard unexports (d2bc112) rest on the count alone. Mechanism facts: unused EXTDEFs get ids at the module end (MASM EXTRN; MSC 6.00A only for `sizeof`/dead-code uses, not unused prototypes or data); static functions are id-neutral (LEXTDEF/LPUBDEF); static data emits no name; /Zd and /Zi change no ids. CRT's -3 step at fclose (`__FREEBUF`, `__IOB2`, `__IOB`) and a -1 at four ASM-defined data names have no natural mechanism yet. A further name-set change needs independent evidence (FM Towns or Mac symbols, headers), not the count alone.

## Limits of recoverability (so far)

- File boundaries inside byte-aligned assembly runs cannot be recovered from bytes alone.
- Names behind the three remaining prefix symbols are unknown; only their count is fixed by the tables. DUMPTABLE is one of five equally fitting DRAW names.
