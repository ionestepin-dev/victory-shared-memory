# Repository structure

This document answers "where does what I found go". It is also a contract: `scripts/check.py`
verifies that a file sits in an allowed folder, carries valid frontmatter, and has an `area` that
matches the rules.

## The principle: two axes, not one

A naive wiki sorts everything along a single axis ("everything about shaders in `/shaders/`") and
falls apart within a month: there is nowhere to put a note about `VICTORY_MESH_TEST`, because it is
at once about shaders, about environment variables and about Intel. So we use **two axes**:

- **knowledge carrier** (`notes/`, `areas/`, `experiments/`, `errata/`, `env-vars/`) answers "what
  kind of record is this": an atomic fact, a map, an experiment, a refutation, a reference;
- **subsystem** (the `area` field in frontmatter) answers "what is it about".

The carrier is the folder a file lives in. The subsystem is the `area` in its header. They are
independent: a note about mesh counters can be `notes/0042-...md` with `area: shaders/mesh`, and an
experiment on the same topic can be `experiments/0007-...md` with the same `area`. Search happens
on `area` (a grep over frontmatter), not on folders, so a file never has to move when its topic is
refined.

## Tree

```
notes/          atomic findings, NNNN-slug.md
areas/          subsystem maps
  gpu/          maps for specific GPUs
experiments/    reproducible experiments, NNNN-slug.md
env-vars/       environment variable catalog (VARS.md + per-variable files)
errata/         refuted hypotheses, NNNN-slug.md
templates/      templates, not indexed
scripts/        checks, not indexed
glossary.md     terminology
```

## `notes/` — atomic findings

**What goes in.** One verifiable fact, or one tightly related cluster, that can be read in two
minutes and reused. "The emitter sets `setMeshOutputCounts` to the declared maxima", "layer logs are
UTF-16LE", "`v_readfirstlane_b32` precedes `s_sendmsg`".

**Why atomic.** Duplicates and contradictions are resolved at the file level, not the paragraph
level. If two forks diverge, we get two files with different `fork`/`gpu` and a cross-reference,
rather than conflicting prose in one file. A small file can be marked `superseded_by` without
rewriting a monster.

**What does not go in.** A subsystem overview (that is `areas/`), a step-by-step experiment (that is
`experiments/`), an environment variable list (that is `env-vars/`).

**Naming:** `NNNN-slug.md`, latin, lowercase, dashes. `NNNN` is a globally unique number.

## `areas/` — subsystem maps

**What goes in.** A living map: how the subsystem is built, its inputs and outputs, where its
boundaries are, which problems are known, which notes belong to it. A map **links to** `notes/`; it
does not restate them. That discipline is its main job.

**Why separate from `notes/`.** A map changes slowly and is often edited collectively; a note is
atomic and nearly immutable. Mixing them produces files everyone edits at once.

Proposed map set (file = `areas/<slug>.md`):

| File | Subject |
|---|---|
| `shader-translation.md` | console AMD GFX10 → DXIL: the translation pipeline, what breaks |
| `shaders-mesh.md` | mesh shaders as a separate path: counters, exports, dominance |
| `memory-commit.md` | memory, commits, reservation, limits |
| `pipelines-pso.md` | pipelines, PSO cache, compilation |
| `loader-pe.md` | loader and PE: how the image comes up |
| `hle.md` | high-level emulation: which calls are replaced by what |
| `gpu-commands.md` | GPU command translation, queues, synchronization |
| `performance-frametiming.md` | performance, ticks, frame timing |
| `gpu/intel-arc.md` | Intel Arc: what is stricter, what crashes (`gpu/amd.md`, `gpu/nvidia.md`) |

`areas/gpu/` is a subfolder because GPU specificity is the one axis along which forks genuinely
diverge in behavior given identical layer code.

## `experiments/` — reproducible experiments

**What goes in.** A test with a reproducible input and a recorded output: hypothesis → environment
and command → observed result → conclusion. Minimum: fork version/commit, GPU and driver, OS,
environment variables, command, what is seen.

**Why separate from `notes/`.** A note is a claim; an experiment is proof. An experiment can be
re-run and produce a different result (new driver), and then a second experiment appears with the
same `area` rather than an edit to the old one. An experiment confirmed many times produces a note —
and stays as the primary source.

**Naming:** `NNNN-slug.md`, numbering independent of `notes/`.

## `env-vars/` — environment variable catalog

**What goes in.** A single reference: name, allowed values, effect, where verified, who found it.
One variable, one row in the shared file (`VARS.md`) while there are few; once a variable grows
detail, it gets its own `env-vars/<NAME>.md` file linked from `VARS.md`.

**Why not in `notes/`.** Environment variables are the most frequent question ("is there a flag for
X?") and the most ageing section: a name lives for years while its behavior changes commit to
commit. They need a table, not a stream of notes.

**Rule.** An entry without "who found it and what it was verified on" is not accepted — otherwise a
month later nobody knows whether the flag works at all.

## `errata/` — refuted hypotheses

**What goes in.** The format "hypothesis → why it is wrong → how it was checked → what is true
instead". This is the most underrated section: most lost hours are spent circling a refuted idea.

**Why separate.** A refutation is knowledge with the opposite sign. Keeping it in `notes/` is
dangerous: an agent grepping for "mesh" pulls up the hypothesis and takes it for fact. A separate
folder plus `confidence: refuted` plus a mandatory `refuted_by` make that mistake impossible.

**Naming:** `NNNN-slug.md`, its own numbering. The `slug` describes the **hypothesis**, not the
conclusion: `0003-real-mesh-counts-from-sendmsg-is-the-only-fix` refutes more honestly than
`0003-why-not-sendmsg`.

## `glossary.md`

Layer and domain terms: GFX10, DXIL, mesh shader, `s_sendmsg`, PSO, HLE, `shaders.rpf`, lane/exec,
etc. One term, two or three lines, and a link to `areas/` when the topic is large. Terms in latin
only; explanations in English.

---

## Avoiding duplicates

1. **`id` is unique within its carrier.** `check.py` fails on a repeat. Before creating a file an
   agent must grep `notes/` for keywords and for `area`.
2. **One fact, one file.** If you are appending a second, unrelated conclusion to the end of a note,
   that is the signal that a second file is needed.
3. **`superseded_by`.** A stale note is never deleted or rewritten: set `status: superseded` and
   `superseded_by: notes/0042-...`. History is kept; the reader follows the link.
4. **`areas/` holds links, not copy-paste.** Restating a fact in a map guarantees divergence within
   a month.

## Resolving contradictions between forks

A contradiction is not an error, it is a signal: behavior depends on fork, GPU or version. We
resolve it **with fields, not arguments**:

- `fork`: `avatarmanz/VIctory`, `fxceless/victory-fork`, `Belobug/VIctory-Belobug-AMD`,
  `Marvisak/VIctory`, `codec-d`, `cool_fox`, `generic` (if it reproduces everywhere, write
  `generic` and list what was tested in `verified_on`). The allowed values live in
  `CONTRIBUTING.md`.
- `gpu`: `intel-arc-b570`, `amd-rdna3`, `nvidia-rtx40`, `generic`.
- `commit`: short hash or tag when known. If unknown, say so — do not invent one.
- `confidence`: `verified` (reproduced yourself, with command and result), `reported` (saw it
  elsewhere, link present, did not verify), `hypothesis` (inferred from reading code), `refuted`
  (only in `errata/`).
- `verified_on`: a list of `{ fork, gpu, driver, os, commit }` — **where exactly** it is confirmed.

Merging rules:

- Two files with the same `area` and different `fork`/`gpu` are **not** duplicates; they are two
  facts about different behavior. Link them with `see_also`.
- Two files with the same `area`, `fork` and `gpu` but different conclusions are a **conflict**.
  Resolve it only with an experiment: whoever resolves it writes an `experiments/` entry and marks
  both files `confidence: disputed` with mutual links. Silently overwriting someone's conclusion is
  not allowed.
- `verified` beats `reported`, `reported` beats `hypothesis`. But `verified` on Intel Arc does not
  cancel `verified` on NVIDIA — they are about different hardware.
- "Intel is stricter than AMD/NVIDIA" is a general principle, not an excuse: if something crashes
  only on Arc, it is still a layer bug that a strict validator merely exposes. Say exactly that.

## For agents: the fast route

1. `grep -r "^area: shaders/mesh" notes/ areas/ errata/` — what is already known.
2. `areas/shaders-mesh.md` — the map and its links.
3. `errata/` for the same `area` — what is already refuted (do not repeat).
4. Only then the fork code. And if you found something new: `scripts/check.py`, then an MR.

## Open work

- `scripts/index.py` to generate `INDEX.md` from frontmatter (`check.py` already has a `--list`
  table that would seed it).
- `area` as a closed, validated list in `check.py` — today only the `a/b` shape is checked.
- The rule "a map must link every note of its `area`" — worth enforcing once there are more than a
  hundred notes.
- Bilingual glossary. The community is mostly English-speaking, which is why this repo is in
  English; note that much raw research arrives in other languages and may need translation.
