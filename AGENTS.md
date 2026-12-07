# Historical reconstruction workers

Read README.md and docs/acceptance.md. The immutable supplied `assets/` and
`layout/oracle.lock.json` are authority. Never edit originals, refresh a lock from
a candidate, patch an object/executable, embed original code bytes as C, trim a
mismatching extent, mask fixups, or count static-recompiled C as reconstruction.

The supervisor runs `python tools/oracle.py --extract` for unrelocated fixtures;
workers must not run it. Workers always pass `--output build/workers/NAME/...` to
tools whose defaults write shared diagnostics.
Run `python tools/discover.py` for the tentative inventory and
`python tools/context.py SPACE:SEG:OFF --asm` for original-byte context. Review
boundaries, callers, ABI and classification before submitting a target for
`evidence/targets.json`; discovery is a hypothesis, never acceptance.

Each worker owns `build/workers/NAME/`. Canonical source, target evidence, recipes,
manifest and acceptance tools have one integrating writer. Submit readable
historical C, exact compiler flags, public symbol, full emitted segment extent,
and independent target-boundary evidence. No worker overwrites another's source.

Use `python tools/search.py ID build/workers/NAME/candidate.c --profile PROFILE
--symbol _PUBLIC --worker NAME --flags /c /AM /O /Gs /Zl` for local comparison.
Compiler profiles and file identities are pinned under layout/ and recipes/.
MS-DOS Player is the normal compiler/linker runner; no tool binaries belong in Git.

Use `python tools/promote.py ID build/workers/NAME/candidate.c --profile PROFILE
--symbol _PUBLIC --name canonical_name --flags ... --verify-only` for a fresh
strict check. The integrating writer publishes by removing `--verify-only`, then
runs `python tools/validate.py`. Accepted code is complete component CODE_EXACT,
not original-TU or whole-link proof. Current acceptance supports one complete
initialized CODE segment. Relocation-free components need no binding proof.
Functions that call each other with `PUSH CS; CALL near` must come from one source:
use `python tools/promote_group.py build/workers/NAME/candidate.c --name NAME
--profile PROFILE --flags ... --claim TARGET_ID=PUBLIC ... [--binding ...] --verify-only`
(see the same-source group section of docs/acceptance.md). MASM groups add `--language asm`
(profile masm510, no flags); near calls outside the object need a `near-code-entry` binding
symbol (docs/far-call-binding.md). Canonical source lives under its original
module (`src/ctrl/`, see docs/source-layout.md and evidence/modules.json); CamelCase names
are anchored originals, snake_case names are descriptive. Use `tools/relocate.py` to rename. Draft whole runs of
neighbouring functions in original order; `python tools/tu_census.py` lists the
original code frames (one per medium-model file) and their near-call blocks.
Unreferenced compiler externals and FIXUPP thread declarations are retained in
the object proof. For the narrow external DGROUP offset16 modes (resident zero addend or
independently witnessed two-word alias; overlay byte/word zero addend), provide
`--binding evidence/bindings/NAME.json`; see docs/dgroup-binding.md. Every field
equation and independent original witness is rechecked, with no byte masking.
Other fixup-bearing components remain blocked on their symbolic proof.

For whole historical runtime members, submit an independent archive/member pin
as a worker recipe. Run `python tools/pin_runtime.py build/workers/NAME/recipe.json
--verify-only` for a fresh check; the integrating writer publishes by removing
`--verify-only`. The restricted resident F0/T6 near-offset mode uses independently
anchored provider-public context; see docs/runtime-near-binding.md. Members with
other fixups or DGROUP storage use runtime-symbolic-v1 (docs/runtime-fixups.md); RTLink
6.10 manager members (`$$OVLMGR*` classes) use rtlink-manager-v1 there. Provider
signatures grant zero ownership. A whole member with secondary storage cannot
be promoted by selecting its matching prefix. Runtime recipes and any binding
files are checked freshly by validation.

Only genuine original assembly is matched as MASM. If a routine was written in C
(FM Towns debug source names such as `PTOOL.C`, via evidence/modules.json pairs), it
must be reconstructed as C even when a MASM transcription reproduces the bytes;
tools/origin.py refuses such ASM claims, and evidence/asm-origin-audit.json records
the existing C-origin debt to be replaced. For reviewed hand-assembly hypotheses, use readable MASM source and select
`--language asm --profile masm510` for search/promotion. The same whole-segment
and symbolic-obligation gate applies. No opcode byte blobs, output edits, or
synthetic trailing bytes are acceptable. Canonical ASM lives in `asm/` and is
freshly assembled by validation. Symbolic FIXUPP inspection supports research;
only the explicitly implemented binding mode can grant fixup-bearing ownership.

`python tools/whole_link.py --check` links everything accepted with RTLink 6.10 and compares the whole EXE
(docs/rtlink.md); run it after changing data definitions, names or modules.

Run full validation at tooling/acceptance milestones, not every hypothesis.
Keep original facts, compiler observations, external hints and source hypotheses
separate. Report C, ASM, proven runtime, drivers and unresolved payload separately.
Do not call unknown payload all game code. Structural RTLink recovery and runtime
behavior validation are separate debts. Do not begin an SDL port.

Commit useful bounded milestones. Preserve local assets, tools, reference clones
and worker evidence; never run blanket `git clean -fdx`.

## Bounded agent waves

The supervisor selects independent reviewed targets from one canonical HEAD,
reads previous negative evidence, and owns all canonical writes. Give each worker
one target, its extent/ABI/classification, supported binding, profile shortlist,
verification command, and a private `build/workers/NAME/task.json`. The card has
`target_id`, `canonical_head`, `max_trials`, `stagnation_limit`, and optional
`known_code_hashes`; add the source/ABI lead and evidence paths in plain fields.
For nested guards, include a few discriminating branch outcomes from the
reviewed original CFG. Review candidate source against them before compiling
or treating a rejected variant as evidence that a source family is exhausted.
Assign a target to only one grinding worker per wave. Do not create worker chats,
a daemon, shared writable queue, or speculative canonical source variants.

Workers are native Claude subagents launched by the integrating session; it
picks the tier per task:
- Haiku 5.5: mechanical work (inventories, statistics, census runs, cross-reference
  extraction, rename preparation, metadata and ledger chores, documentation
  consistency). Haiku does not design acceptance mechanisms or judge matches.
- Sonnet 5.5: ordinary reconstruction (source/profile searches, module drafting,
  semantic analysis, cross-platform pairing, data ownership, structure recovery,
  ordinary compiler experiments, source cleanup, tests).
- Opus 5.5: hard problems (compiler internals, relocation and symbol order, header
  recovery, linker behaviour, ambiguous structures, stubborn near-misses) and
  independent adversarial review of proof mechanisms.
- Fable 5.2: escalation only, for a blocker on which Opus has a substantial
  recorded attempt without progress, to try a genuinely new approach.
Escalate with the complete findings: evidence, rejected hypotheses with their
receipts, compiler observations and the precise open obstacle.
Acceptance mechanisms are written by the integrating session.
Use `--output build/workers/NAME/discovery.json` for worker discovery and
`--output build/workers/NAME/context.json` for worker context; their CLI defaults
write shared inventory diagnostics. Root refreshes shared oracle fixtures.
Workers write only their assigned scratch directory, never canonical directories,
acceptance tools or another worker's files; they run repository commands from the
repository root. Tooling changes use a separate git worktree.
The living completion ledger is `docs/completion-ledger.md` (tasks, blockers,
tiers, negative results, acceptance criteria, limits); the supervisor keeps it.
Read docs/codegen-rules.md before source search; add a rule there only when an
accepted component or a fresh contrast confirms it.

Append `--trial LABEL` to the existing search command to produce worker-local
`trials.json` and `summary.json`. This requires the supervisor card and source
inside that worker directory. The journal records compact diagnostics, freezes
one best source, deduplicates complete raw CODE hashes, distinguishes changed
binding/fixup identities, and stops at exact, budget or repeated-output limits.
Strict refusals retain fresh complete raw CODE identity when available, without
a mismatch score or best-source promotion. Compiler failure exposes no prior
object identity. A repeated CODE hash is no proof of equal bindings. These files grant no ownership;
search still compiles freshly, and promotion/validation never consume a cache.
Stop when requested by the card. Do not retry a stagnant target without a new
reasoning lead; inspect the existing negative receipts first.

Workers hand off one `build/workers/NAME/submission.json` (groups, proposed targets, ASM origin
review and a `blocked` list with kind and needed target; schema in tools/submission.py) and check it
with `python tools/submission.py build/workers/NAME/submission.json --verify-only`. The integrating
writer publishes it by dropping `--verify-only`. `python tools/blocker_ledger.py` ranks the targets
that open blocked work and lists blocked functions whose need has since been accepted.

Collect worker summaries, review full objects and independent original evidence,
then run fresh `promote.py --verify-only` and serial publication. Run full
validation at the wave boundary. Keep one canonical source/recipe and concise
useful evidence; failed variants and bulk disassembly remain ignored scratch.
Do not preserve every experiment as a tracked document. Preserve existing local
assets/tools/reference clones; no blanket cleanup. Workers may discard only their
own regenerable attempts, retaining the best source/report and stop reason.
