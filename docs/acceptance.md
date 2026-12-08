# Component acceptance

`tools/match.py` reads expected bytes solely from the SHA-locked original EXE.
`evidence/targets.json` freezes reviewed extents and their independent boundary
evidence. For reconstructed C/ASM, a whole emitted CODE SEGDEF belongs to one
public at offset zero, or to a same-source group (below).

## Same-source groups

`tools/module_gate.py` lets one compiled object own several reviewed functions.

**Placement and claims.**
- The object has one complete CODE segment and the same record and storage rules
  as the single-function gate.
- Every public starts inside the initialized segment, and one public starts at
  offset 0, so no emitted byte is unaccounted for. Fixup fields must not overlap.
- Each *claim* pairs a reviewed target with the public that starts it.
- All claims must share one placement: the original position minus the public's
  object offset is the same for every claim. Permuted definitions therefore fail.
- The claims' reviewed, relocated incoming CALL FARs must all name one original
  frame.

**What each claim is judged on.** A claim's extent runs from its public to the
next public or the segment end, and must equal the reviewed target exactly. Its
bytes compare literally, except for these fixup fields:

- **Self-relative rel16 fields.** Every LOC1 self-relative field must be the
  rel16 operand of a decoded `E8`, `E9` or `0F 8x`. Its frame is the
  target-derived frame (MSC F5) or the object's own CODE segment (MASM F0/F4);
  the value, a difference of two positions in one frame, is the same for both.
  The field must equal `S - (P + 2)` mod 65536, the equation the RTLink controls
  in [tu-state-step.md](tu-state-step.md) observed, where `S` is:
  - **own-segment branch** (T0/T4 to this CODE segment, MASM's long `JMP`/`Jcc`
    to a label): target displacement plus the encoded LEDATA addend. `S` must be
    an instruction start of the same claim. A branch into another claim is
    refused. No CS window is needed: like a jump the compiler resolves itself,
    it stays inside one contiguous claim;
  - **same-object near call**: a public of this object, named by an external
    T6 (MSC) or an own-segment target (MASM), called by `PUSH CS; CALL near`
    or by a plain `CALL near`. T6 fields need a zero addend;
  - **external near call**: a `near-code-entry` symbol outside the whole object
    (F0/T6 or F5/T6, zero addend, `CALL near` with or without `PUSH CS`). The
    symbol grounds the callee position independently of the candidate; see
    [far-call-binding.md](far-call-binding.md#near-code-entry-groups).

  The linked value does not depend on CS, but whether the call reaches `S` does.
  Every call (both forms, same-object or external) is therefore proven only
  when a claim's frame is witnessed and the whole call, its `PUSH CS` and the
  callee lie in that frame's 64 KB window. A claim without its own relocated
  CALL FAR may inherit the frame only through an equal near call from a claim
  already proven in it. A component entered only by near calls has no
  independent frame evidence and is refused: another target's CALL FAR into the
  same code frame does not prove the CS its callers use (root frames such as
  `1000` and `1101` overlap linearly). External near callees are never assumed
  to preserve DS/ES/SS.
  **Reached near calls** (root): a claim with no relocated far caller of its own takes CS = F from
  an original near CALL/JMP outside the object, reached by recursive descent from an entry that a
  relocated CALL FAR names as F:offset. Such far callers may lie in any space, overlays included:
  the root entry is always resident, and the far call loads CS = F.
  **Relocated far pointers.** A reviewed target may list
  `far_pointer` call sites: a stored offset/segment pair naming its entry whose
  segment word carries an original relocation and whose offset word does not
  (callback and vector tables, e.g. the window callback table at overlay-17+0x1320).
  The stored segment is the CS of a far transfer to the entry, the same evidence as
  a relocated CALL FAR. An overlay target takes it only when no other space holds the
  pointer's link address (overlay link addresses can be shared); see
  [far-call-binding.md](far-call-binding.md#section-start-foreign-frames-and-overlay-far-pointers-2026-11-22).
  **Frame-invariant near calls (weaker class, recorded as `cs_frame`; resident
  root only, overlays keep the stricter rules above).** A claim
  with no witnessed frame, no own-segment offset word and no own-segment base is
  accepted when every equal near call reaches its callee under every candidate
  frame: each paragraph the original stores as a relocation site frame, a
  relocated segment word (any space) or an RTLink vector destination, whose 64 KB
  window holds the whole claim, must also hold the whole call and its callee, and
  at least one such frame must exist. Candidate frames are a superset of the code
  frames CS can hold (data frames only add constraints), so the call reaches the
  same code whichever of them is CS; this answers the 1000/1101 overlap without
  naming one. Own-segment words still need the exact witnessed frame.
- **External DGROUP offset16.** The existing modes apply. The group binding is
  pinned to `group:NAME`, and every data witness must lie outside the whole
  emitted object, not just outside the claim. A data fixup whose symbol is also a
  CODE public of the object is refused, because the linker would resolve it to
  that code.
- **Calls before DGROUP accesses.** A claim with DGROUP accesses may call only
  claims that themselves provably preserve DS/ES/SS. This is checked as a
  fixpoint. A call into an unclaimed draft refuses those accesses.

- **Cross-file CALL FAR (root and overlay owners).** The field is the operand of a decoded
  `9A` with zero addend, and it equals an independently witnessed, reviewed
  direct entry, as in the single-function far gate. The entry and every witness
  lie outside the whole object. A callee with no outside relocated caller may
  instead be grounded by being the entry of an already accepted exact owner. The
  claim's original MZ relocations must be
  exactly these segment words, with within-symbol FIXUPP order (`EXACT`, or
  `GROUPED` with recorded debt). Far callees are taken to preserve DS/SS per the
  MSC ABI, as the single-function far gate already assumes.

- **Far data segment base (root).** A LOC2 base16 field (`mov ax, seg Table`) is
  proven as the segment value `N`. `N` is grounded by original relocated words
  outside the candidate that store `N` (symbol kind `segment-base`). The field's
  MZ relocation joins the claim's relocation bijection.

- **Far data pointer (root).** For a far data object `N:O`, the LOC2 field equals
  `N` and a LOC1 offset field equals `O` with zero addend (symbol kind
  `far-data`). `N` is grounded like a segment base. `O` is grounded by reached
  original instructions whose address field equals `O`, each within 16 bytes of
  a relocated word storing `N`. A file's own initialized far variable is instead fixed
  by its content (far-call-binding.md "Own far data").

- **DGROUP base (`mov ax, DGROUP`).** A LOC2 field to the DGROUP group equals the
  DGROUP paragraph, which the binding's startup DS-load frame witness grounds.
  Its MZ relocation joins the claim's relocation bijection.

- **File-private DGROUP data (placements).** A group binding may place the
  object's own `_DATA`/`CONST`/`_BSS` segments (`placements: {"_BSS": P, ...}`).
  Fields addressing them must use the F1 DGROUP frame (MSC and MASM both do) of
  a DGROUP member and equal `P + A`; any other frame would write `A` alone and
  is refused. The placement is checked:
  - an initialized segment's bytes equal the original DGROUP bytes at `P`. The
    C runtime reloads DS with the relocated paragraph `3302` before `main`, so
    DGROUP's initialized data lives in the preloaded overlay 17. The binding names
    that paragraph (`dgroup_segment`, grounded by an original relocated word
    storing it). The compared range may contain no relocated word;
  - content that occurs exactly once in the DGROUP image fixes `P` for every field
    into it. Repeated content (zero words, short constants) fixes nothing, and an
    uninitialized segment never proves itself: its layout (array sizes, order) is the
    source's choice. Each field into such a segment is proven only by internal
    consensus, the same `(segment, addend)` at two or more distinct original
    instruction starts inside CODE_EXACT claims; different addends never support each
    other (as for v4). One exception (2026-11-24): an equal LDS/LES/CALL FAR/JMP FAR field at A is also a site
    of A+2, because that original instruction reads the dword at P+A as one far pointer. A claim with an unsupported field is refused. Data that another
    file also addresses is better bound as an extern v4 symbol with an outside witness.
    Repeated content between two uniquely placed neighbours may be fixed by a bracket
    (dgroup-binding.md "Brackets").
  - Placed segments of different accepted groups must be disjoint: two files cannot
    define the same original DGROUP bytes. Overlaps accepted before 2026-11-22 are listed
    in `evidence/placement-overlap-debt.json`; the list only shrinks.
  - Claims accepted before 2026-11-21 under the earlier rule (content equality alone,
    two distinct uninitialized addends) are listed in `evidence/placement-debt.json` and
    report their unsupported fields as `placement_debt`. The list only shrinks:
    validation refuses stale or unlisted entries.

  This proves code bytes only; the data bytes are not owned yet.

- **Data publics and provider grounding (2026-11-22).** A group object may define
  publics outside CODE only in a placed DGROUP member segment, with the PUBDEF framed by
  group DGROUP (MSC's non-static initialized data). Each data public spans to the next
  data public of its segment or the segment end. The recipe records `data_publics`
  (name, segment, offset, span, address `P + o`, `unique`), and validation recompares them.
  Another group's binding may then ground an EXTDEF of the same name as
  `{"kind": "dgroup-public", "provider": "group:NAME", "offset": P + o}` (v4 mode only);
  see [dgroup-binding.md](dgroup-binding.md#provider-data-publics-2026-11-22). A data fixup
  naming the object's own data public is refused.

- **Order across the file (2026-11-24).** Original relocations of one target keep FIXUPP order across all exact claims of
  the object. Promotion and validation refuse a group that differs (wrong debug flag, a goto label the original did not
  have, or another function order).
- **Code tables (2026-11-24).** Dispatch tables, masks and mode descriptors inside a MASM code segment are data, so they
  are claimed apart from functions: rows of `code_tables` in evidence/targets.json, `promote_group.py --table ID=PUBLIC`,
  owners of kind `MATCHING_ASM_DATA` / `ASM_DATA_EXACT`, and their own metric. A table claim is one whole region of
  unclaimed publics in an accepted MASM object (`module_gate._code_tables`):
  - it starts at the object's start or where an exact claim ends, and ends where an exact claim starts or the object ends.
    A single zero alignment byte is never part of it, as the linker may have made that byte;
  - every byte equals the original. Its only fields are own-segment offset16 words, each the linker equation in the
    witnessed CS frame and naming an instruction of an exact claim or the region itself; it holds no relocated word;
  - the program reads it: an own-segment field of an exact claim, or a pointer in the object's placed data, addresses it.

  A table nothing reads stays a draft (the stub driver's link word at `1129:29a2`).
- **Nameless alignment byte (2026-12-07).** A claim's public region may be exactly one byte longer than its reviewed
  extent when that byte word-aligns the next public. The claim keeps its reviewed extent; the byte is owned by no claim
  and is listed in the recipe as `alignment_bytes` (`{object_offset, after: TARGET_ID}`), rechecked by validation like
  drafts. `module_gate._alignment_pad` and `_unreferenced_pads` refuse the claim unless: the byte is zero in the object
  and in the original; its link address is odd (so the following public is even); no fixup field or original relocation
  touches it; the claim decodes completely and its last instruction is a return or unconditional JMP; and no
  own-segment field, placed data pointer or decoded branch of any claim addresses it (a branch whose fixup names a symbol goes there; MASM's own-segment self-relative jump goes to displacement plus encoded field). Two bytes, a byte before the
  object end, or one after a table or data tail are not covered. MASM 5.10 `EVEN` in a code segment emits `90h`,
  while these originals hold `00h`, so the source form is `DB 0` with no label (the old synthetic `ALIGNMENT_XXXX`
  publics changed the object's symbol set). Bytes inside drafts stay unproven: only claims are scanned for branches.

**What refuses a claim.** Any other fixup, a field crossing a claim boundary, or
an original MZ (or overlay-table) relocation not generated by a claimed field
refuses that claim. Such a claim cannot be published.

**Overlay owners.** Claims may lie in an RTLink code overlay (`overlay-N`); see
[far-call-binding.md](far-call-binding.md#overlay-owners-in-groups). Their CS
frame needs overlay-specific evidence, their relocation bijection uses that
overlay's own table, and v4 DGROUP fields use the same root startup DS witness.
Overlay frame evidence covers:

- vectors;
- same-overlay CALL FARs;
- cross-space CALL FARs and far pointers to an unshared link address;
- the overlay's own relocation site frames. These bracket the claim, using the
  section start when the first record names the link segment. A far word of
  another frame refuses them unless the overlay's own records show that the
  frame cannot hold the claim's segment.

The site-frame rules rest on the hypotheses that the code segment is ungrouped
and the original program is correct.

**Unclaimed publics.** These are in-place *drafts*. They own nothing and are
recorded in the recipe as debt.

**MASM groups.** `promote_group.py --language asm --profile masm510` assembles
one reviewed MASM source instead (no flags). The recipe records `language: asm`,
the source lives under `asm/NAME.asm` (e.g. `asm/xlattxt4/xlattxt4.asm`), claims
are ASM_EXACT and owners MATCHING_ASM. Validation reassembles freshly. The same
gate applies; v4 data fields may use MASM's F1 DGROUP frame
([dgroup-binding.md](dgroup-binding.md)).

**Promotion and validation.** `tools/promote_group.py` publishes only when every
claim is CODE_EXACT (ASM_EXACT for MASM).
- Existing single-function owners inside the placement must be among the claims.
  Their owners are replaced in the same transaction, and their source, recipe
  and unshared binding are retired after the manifest commit (recoverable through
  the same journal).
- An owner that overlaps only an unclaimed draft keeps its bytes, because drafts
  own nothing. An owner overlapping a claim must itself be claimed.
- A group can grow under its own name. The larger group must reclaim every old
  claim; its files then replace the old ones, which are backed up in the journal
  and restored on rollback. The binding is published from any input path to
  `evidence/bindings/NAME.json`.
- Only files that no remaining recipe references are retired. Their pins are
  rechecked before the commit, and they are deleted only while they still match.
- Promotion and validation hash exactly the source and binding bytes they compile
  and parse.
- Validation recompiles each group once. Every claim must remain exact, and the
  object hash, placement, frame, extent and draft record must stay the same.

**What a group proves.** A group proves CODE_EXACT for each claim and their
relative placement from one compilation. It does not prove the original file
boundary, declarations before the group, unclaimed drafts, or link placement.
Declared length, every initialized byte, padding, all publics, secondary storage,
records and FIXUPP subrecords are inspected. CODE holes, multiple publics,
nonzero secondary data/BSS, unknown storage records and 32-bit records fail.

The relocation-free gate accepts components with **zero actual object fixups
and zero original relocation obligations**. FIXUPP thread definitions are linker
declarations, not relocation requests; they are decoded and retained. Unused
EXTDEF declarations (including Microsoft CRT markers and a self-public) are
retained in reports and the exact object hash. A separate narrow
[external DGROUP gate](dgroup-binding.md) proves offset16 fields using frozen,
independent original witnesses and explicit linker equations. Resident modes
support zero addends, reviewed word pairs, or explicit v3 immediate SI/DI
bases with the checked ES := DS string idiom; the explicit overlay mode permits
only byte/word zero addends with root witnesses. No bytes are
masked, patched or normalized. A separate
[runtime near-code gate](runtime-near-binding.md) supports anchored F0/T6
self-relative offset16. The narrow [root CALL FAR gate](far-call-binding.md)
supports external zero-addend F5/T6 LOC3 operands to reviewed direct entries
with independent original relocated callers. Every segment word must match
an exact one-to-one MZ relocation, with original table indices pinned in binding,
recipe and owner. Target-symbol groups must be contiguous and retain FIXUPP
order internally. A between-group permutation is reported and recipe-pinned
as `relocation_order: GROUPED` with explicit structural debt; old recipes mean
EXACT. It composes with the resident DGROUP modes. The far-call mode refuses
overlay owners, vectors and near/TU calls. Other fixup modes remain refused.

Comparisons use the complete emitted segment, never an oracle-sized slice.
Byte similarity and first-difference offsets are diagnostic. Promotion reruns
the historical compiler on a frozen independent source copy. Validation freshly
recompiles every accepted source and checks full OMF identity, complete code,
tool hashes, original asset/structure identities and non-overlapping ownership.
Missing tools and compilation failures never fall back to cached objects.

Validation replaces its previous report with `RUNNING` before any oracle or
compiler checks. Success is atomically published as `PASS`, with a run ID,
timestamps, the manifest hash and whether tests were requested. Exceptions write
`FAIL` or `INTERRUPTED`; a killed process may leave `RUNNING`, never a new success.
`--skip-tests` remains an explicitly recorded local check. Manifest changes
during validation or an unfinished publication prevent success.

Source and runtime publication use one recovery journal at
`build/publication-pending.json`. New source/recipe files are installed without
overwriting existing files, the unchanged manifest gate runs, and an atomic
manifest replacement commits the transaction. Publication invalidates the old
validation report. Ordinary failures roll back; after a process crash, stop the
publisher and run `python tools/publication.py --recover` before continuing.
Recovery removes only journaled, unchanged files when the old manifest remains,
or retains the complete publication when the new manifest was committed. An
external edit causes recovery to refuse without deleting files. Do not remove
the journal manually or run recovery against a live publisher. These controls
protect publication and reporting; they grant no additional code or binding proof.

`tools/runtime.py` separately verifies pinned historical library members. Each
recipe hashes the independent library archive and entire OMF member, owns the
full initialized CODE segment, and checks declarations, original bytes and
fixup/relocation obligations. Of the 86 members now pinned, 29 are relocation-free (1,672 bytes), 2 use near equations
against independent zero-owned provider context (36 bytes), 50 are symbolic (6,813 bytes) and 5 are
RTLink manager members (3,801 bytes): 12,322 bytes as PINNED_RUNTIME, separate from reconstructed C or ASM.
Partial startup/provider
signatures remain evidence only and contribute no accepted bytes. Runtime
publication uses `tools/pin_runtime.py` with a reviewed worker submission and
fresh strict verification; whole members cannot be trimmed to a matching prefix.
`--replaces recipes/runtime/OLD.json` re-pins an owned extent to another member of the same size (fresh proof,
old recipe retired in the same publication). Its first use (2026-11-23) moved six LLIBCR string pins to the LIBH
far-string members they really are (`__fstrcpy`, `__fstrlen`, ...): the medium-model game also links its own
`_strcpy`/`_strlen`, and a real link holds one definition per name (o10_trial).
The literal, relocation-free runtime gate retains every public in a whole
multi-public member; it does not select a public's matching suffix or prefix.
The near-bound runtime gate still requires one owning public at zero.
A whole member with fixups and secondary DGROUP storage may instead use the
[symbolic runtime mode](runtime-fixups.md) (`runtime-symbolic-v1`): every field is
computed from pinned runtime providers, a witnessed CODE frame, the grounded DGROUP
paragraph, completely compared DGROUP placements and absolute library publics, with an
exact relocation bijection. Fifty members (6,813 bytes) are pinned this way.

`tools/runtime_scan.py` supplies diagnostic whole-member candidates. It reads
page-aligned members before the archive dictionary, requires one complete CODE
segment with at least one public at zero and empty secondary storage, retains
all CODE publics within that extent, excludes actual fixups,
and searches whole literal CODE bytes. It retains original relocations and
existing ownership overlaps in its worker-local report. A scan hit still needs
independent boundary/ABI/caller review and fresh `pin_runtime.py` verification;
the scan never publishes or supplies acceptance fixtures.

CODE_EXACT means the recorded compiler/profile reproduces the complete reviewed
component code with its proven fixup obligations. It does not establish original
translation-unit membership, historical object-record identity, natural final
placement, library order, overlay vectors or whole RTLink closure. Those remain
separate structural proof. `tools/whole_link.py` links all accepted components, and the whole image (280,476 of 280,476 bytes) equals the original; only the order of the relocation records differs.

The same complete-segment gate supports reconstructed ASM through
`tools/assembler.py`. `masm510` pins Microsoft MASM 5.10 and the runner;
assembly takes place as `UNIT.ASM` in isolated scratch. External include/library
inputs and unapproved assembler switches are refused. Failed or timed-out
assembly cannot reuse a stale object. Search and promotion select this path
with `--language asm`; accepted recipes declare that language, own source under
`asm/`, and are validated by fresh assembly and full OMF identity as ASM_EXACT.
An odd-length segment is valid when its entire initialized extent matches the
independently reviewed target. Original source language and assembler revision
remain evidence-qualified claims separate from this component proof.

The final overlay is physically 20,735 bytes although its descriptor allocates
20,736 paragraph bytes. The guarded profile records one absent terminal byte;
oracle extraction neither reads past EOF nor supplies a synthesized zero. The
five file bytes before overlay 2 relocations remain unowned alignment debt.

Source semantics, game/runtime classification, names and original build/version
are evidence-qualified claims independent of byte equality. Compiler probes can
establish code-generation facts without proving the compiler used by every TU.

Current component counts, proven fields and unresolved targets are recorded in
[reconstruction progress](reconstruction-progress.md), backed by canonical
layout/manifest.json and fresh validation metrics. The bounded wave receipts
record exhausted compiler outputs and concrete provider blockers. Far-call/MZ
acceptance is limited to the explicit root mode above; agreeing conditional
equations, shared archive declarations or partially closed provider trees grant no ownership.

Canonical source and binding file pins use the repository's LF checkout policy.
Source publication normalizes its frozen independent copy to LF, then compiles
and pins that copy; worker input is unchanged. JSON output uses explicit UTF-8
bytes. Source/runtime publication refuse CRLF binding files so Git cannot
silently change their pinned identity. This file-format rule does not change
original bytes, object bytes, fixup equations or component extents.

Placed-data fields may carry their offset in the FIXUPP displacement (MASM T0/T4
with an explicit D) as well as in the LEDATA bytes; the proven value is P + D + A.
Overlay owners may place file-private DGROUP data when the binding grounds the
runtime DGROUP paragraph (`dgroup_segment`). Overlay code runs with the same DS,
and initialized bytes are compared in whichever space holds that paragraph.
A claim may end in data it addresses itself, for example a literal after the
final RET reached by `mov si, OFFSET lit`. The tail from the lowest own-segment
field target T counts as data when the code before T decodes completely and
ends in a return or JMP, and no own-segment field lies inside the tail. The
tail bytes are compared exactly as ordinary bytes. T may also come from another function of the same
object (the EMS driver's `EMMXXXX0` signature, read by the procedure after it); a jump-table entry names code
and never a tail. Jump tables are found from the whole addend, LEDATA word plus FIXUPP displacement.
A claim may take the address of a public of its own object (a callback). The
offset half (`mov ax, offset F`, LOC1/LOC5 immediates only; a DS memory operand
naming code stays refused) uses the own-segment offset16 equation with
addend = F's object offset + A + D. The segment half (`mov ax, SEG F`, LOC2) must
equal the claim's witnessed CS frame paragraph and counts among the claim's
relocation sites.

## Project headers (2026-11-25)

A C source may include `include/NAME.h` as `#include "NAME.h"`, directly or through another project header, and the
compiler's own standard headers as `#include <string.h>`; every other form is refused before the compiler runs. Standard
headers are those of Microsoft C 6.00A listed by SHA-256 in `layout/toolchain.lock.json`; they are copied to a directory of
their own which the driver names with `/I`, so they are not part of the repository. The compiler stages exactly the files
used, the group recipe records the SHA-256 of each (`includes`), and validation compares both the staged and the live
headers with it. Checks on
what a source declares (`_segname`, case aliases) read the headers too. A header change makes the pins of all its users
stale: republish each of them, then validate. Publication itself does not look at other components' pins.

## Genuine assembly only (2026-11-21)

MASM claims are accepted only for routines whose original source was assembly. The FM
Towns build's debug data names every module's source file, and evidence/modules.json
pairs DOS entries with those modules. `tools/origin.py` refuses an ASM claim (in
promote.py, promote_group.py and validate.py) whose target is paired with an FM `.C`
module. A C-origin routine must be reconstructed as C. evidence/asm-origin-audit.json
records no C-origin debt (`c_origin_debt` is 0) and lists the FM-confirmed genuine assembly,
the `dos_native_asm` routines and the `hypothesis_debt` MASM owners that are still to be
rebuilt as C or given decisive evidence. ASM owners without an FM pair
(DOS-only platform code) are under source-language review.

Revision after the byte-level review (evidence/asm-origin-review.json). The DOS bytes are the
stronger evidence about the DOS source: 12 routines paired with FM `.C` modules carry markers no
accepted MSC 6.00 C component produces (odd entries, `add sp,-n`, `pop di; pop bp` without
`mov sp,bp`, lodsw/stosw, plain near calls to register-ABI helpers). The DOS build hand-assembled
them, while the later FM port has C versions. They are recorded as `dos_native_asm` with evidence.
EmptyRect was the last C-origin debt; a 2026-12-07 review found independent byte evidence (its idioms match the hand-assembled rectangle siblings, and no accepted C or MSC 5.10/6.00/6.00A compile shows them), so it is `dos_native_asm` too. An ASM claim is accepted only with an FM `.ASM` pair,
a recorded `dos_native_asm` entry, or (for unpaired routines) a reviewed `asm` verdict.
Recalibration (2026-12-08). A marker is decisive only when no accepted C owner shows it and a census
of 385 compiles over every pinned C profile (msc510 included) never produces it. MSC 5.10 emits
`pop si; pop bp` without locals and `pop bp` directly after a call, so those markers were narrowed;
13 owners lost their only marker and became hypotheses, and SectRect (FM `CLIPRECT.C`) became
C-origin debt. Routines decided without a listed marker record their basis: `census_idiom` (an idiom
no accepted C owner shows and no profile emits for the tried C forms, with receipts),
`library_member` (the shipped MSC library member is assembly) or `same_source` (reached by
`PUSH CS; CALL near` from or into decisive assembly, which MSC emits only inside one file).
`promote_group.py --release` republishes a group under its own name with fewer claims, so a
group can be split; the released targets stay unowned until another group claims them.

A LOC2 base field whose target is a DGROUP member segment (for example
`mov ax, seg _DATA`), framed by group DGROUP, links to the DGROUP paragraph like
`mov ax, DGROUP`. It uses the same grounded-frame equation and relocation proof.

## Unexported procedures and MASM /Zi (2026-12-08)

RTLink numbers every name it reads, and the relocation records follow those numbers, so a
PUBLIC the original module did not have moves every later record. An ASM claim may therefore
name a PROC the source does not declare PUBLIC: `module_gate.listing_procedures` reads its
segment and offset from the symbol table in the listing that the same pinned MASM run writes
(a procedure without `Global`). The listing does not change the object, and the claim's bytes
are judged exactly as for a public. Such claims carry `unexported` in the recipe; validation
recomputes it, and the map check (`whole_link.claims_at_map_addresses`) skips them only when an
exported claim of the same object fixes the shared placement.

MASM 5.10's `/Zi` is allowed for masm510. It adds the COMENT A1 record and `$$SYMBOLS`/`$$TYPES`
debug segments, which RTLink drops from the image; the A1 record sets the key in which RTLink
files the module's relocation records. A module gets `/Zi` only when the original record order
shows that key (`unpack/lz`, `resc/load_resource_copy`).

## One name per object (2026-11-22)

With `/Gc` MSC upper-cases every external, so `extern byte lower_right_room;` and
`extern byte LOWER_RIGHT_ROOM;` link to one object while the compiler treats them as two (separate
alias analysis, declaration order, even signedness). An original file names each global once, so a
second case spelling is a fitting device, not a source hypothesis. `promote.py` and
`promote_group.py` refuse any extern declared under two case spellings; the two accepted before this
rule (move `ACTOR_COLUMN`, rooftops `STATE_BYTE`) are listed in evidence/case-alias-debt.json, which
validation keeps equal to the accepted sources, so the list only shrinks. Declaration-order effects
must be reproduced with the single real declaration.

## Solved CS frames (2026-11-22)

Root code that no relocated far call or far pointer enters (graphics mode code reached through
mode descriptors and dispatch tables) may still carry CS-relative words: own-segment offset16
fields `V = origin + A - base (mod 64K)`. These are linker equations on original bytes, so they fix
the frame. The gate collects the own-segment words of the claims not yet CS-proven and the
own-segment words in unclaimed regions of the object (descriptor/dispatch tables, at original
positions without an MZ relocation), and accepts a frame only when exactly one candidate frame (a
paragraph the original stores, whose 64K window holds every such claim, word and target)
satisfies every equation, with at least two words in total. It must equal any witnessed frame of
the group. Claims whose words were solved, and claims whose entry a table word names, run in that
frame; near calls then propagate as usual. Every claimed byte is still compared; unclaimed table
words only take part in the frame equation. Report: `cs_frame` "solved from N own-segment words".

## Code matches with unproven bindings (2026-11-22)

CODE_EXACT combines two obligations: the generated code (every byte and every fixup-field
equation) and the independent proof of each binding the equations use. A function can satisfy
the first while one data address or far callee still lacks proof (a single-use DGROUP member, a
callee with no outside caller). Such a function is a CODE_MATCH, recorded explicitly:
- A binding symbol, or one v4 member, may carry `"unproven": "<reason>"` (v4 `dgroup-offset`
  symbols and members; `far-code-entry`/`overlay-code-entry` symbols, which must still name their
  reviewed entry). Its declared value enters every equation exactly as before - no byte, field or
  relocation is masked - but nothing grounds it.
- A claim whose fixups use an unproven symbol or member is never CODE_EXACT: if everything else is
  exact it becomes `CODE_MATCH` with the sorted list of unproven names (`NAME` or `NAME+0xK`).
  Such claims do not support other claims' internal consensus.
- `promote_group.py --conditional TARGET=PUBLIC` (submission.json `"conditional": [...]`) records
  them in the recipe under `code_matches` (target, public, unproven); they get no manifest owner,
  are not counted as exact, and validation recompiles them and refuses any change. An "unproven" far
  symbol that the gate can ground (outside witnesses, accepted exact or code-match entry) is refused, so a
  match is republished as a claim once its callee is established; unproven v4 symbols and members carry no
  witnesses by construction.
- Validation reports them separately: "N code matches (B bytes) with unproven bindings, not counted".
- Entry identity only: a recorded code match proves where its function starts, which is all a far
  pointer or far call to it needs; `far_binding.ground_symbol` grounds such a callee as
  "accepted code match entry". Its own unproven data bindings do not bear on its entry.

## One name per entry (whole-link names, 2026-11-22)

The first whole-image RTLink 6.10 trial link (build/workers/o10_trial/report.md) showed that per-group acceptance
let names drift across files: publics defined by two accepted components (mostly overlapping groups such as
prince/toggle_sound and fade/palette_tail) and binding names grounded at different addresses by different groups
(e.g. ACTOR at DS:5c00 and 5c02, SETSND at four far addresses). A real link resolves each name once, so
validation refuses new cases: `module_gate.name_consistency_violations` lists duplicate publics (claims, drafts,
data publics, pinned runtime publics) and multi-address binding names, and evidence/link-consistency-debt.json
must equal that list together with the alignment violations below (shrink-only). Fix by merging overlapping
groups and by giving each original entry one name used by its definer and every referrer; struct members go
through their base object. The 2026-11-23 unification renamed 777 extern spellings to their definers' publics
through tools/relocate.py (each file re-proved; relocate pairs renamed externals by name, since MSC's EXTDEF
order can change with spelling), retiring 1,055 of 1,214 violations.

The same list carries two code-entry checks. `alias:GROUP:NAME` is a far code entry symbol whose
`entry_target_id` is an accepted claim or draft that publishes the entry under another name; rename the extern
to the definer's public (tools/relocate.py `--rename`). `same-entry:GROUP:TARGET` is one file declaring one
entry under several names. Merging the two declarations changes C1 symbol ids, so a file that stays exact only
with both is a modelling error to resolve by matching work (the real declaration list), never by a dummy
declaration. Names that one pinned library member itself defines at that address (`__aFlmul` and `__aFulmul`,
read from the member's PUBDEF records) are exempt. Data aliases are not checked: a struct's first member shares its base address.

## Segment alignment (whole-link, 2026-11-22)

A linker starts each object's contribution to a segment at a multiple of the object's SEGDEF alignment (byte,
word, paragraph, page, dword). Root and overlay sections and DGROUP begin on paragraphs, so the start position of
an accepted CODE segment in its space, and the DGROUP offset of each placed data piece, must keep that residue.
The trial link found word-aligned code and data at odd addresses (MASM `.CODE` pieces inside a byte-packed
segment; C `_DATA` pieces that start mid-object). `module_gate.alignment_violations` lists them as
`alignment:COMPONENT:SEGMENT@ADDRESS`; they join the name violations in evidence/link-consistency-debt.json
(shrink-only). Fix by the real segment declaration (for genuine assembly, an explicit `SEGMENT BYTE` where the
original packed pieces) or by the real object boundary; never by padding.
