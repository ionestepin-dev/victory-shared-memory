# Contributing

We accept **knowledge only**: notes, maps, experiments, references, refutations. No code, no
binaries, no game files — see "Forbidden" below.

What goes where: `STRUCTURE.md`. This document is about format and process.

---

## 1. Quick start

```bash
git clone <repo> victory-knowledge
cd victory-knowledge
git checkout -b note/0042-mesh-counts-dominance
cp templates/note-template.md notes/0042-mesh-counts-dominance.md
# fill it in, then:
python scripts/check.py
git add -A && git commit -m "notes: 0042 mesh counts do not dominate exports"
```

Branch names: `note/<id>-<slug>`, `area/<slug>`, `experiment/<id>-<slug>`, `errata/<id>-<slug>`,
`env/<name>`, `fix/<what>`.

---

## 2. File names

- `notes/`, `experiments/`, `errata/`: `NNNN-slug.md`.
- `NNNN` is four digits, **globally unique** within the folder, with no placeholder like `0000`.
- `slug` is latin, lowercase, `[a-z0-9-]`, 3–60 characters, no spaces or underscores.
- A number is never reused, even after a file is deleted.
- Picking a number: `ls notes/ | sort | tail -1`, take the next one. Working in parallel? Claim a
  block of ten (`0040`–`0049`) and say so in the MR; `check.py` catches collisions anyway.
- `areas/`: `<slug>.md` without a number. `areas/gpu/<slug>.md` for GPU maps.
- `env-vars/`: `VARS.md` shared table; `env-vars/<UPPER_NAME>.md` for a variable card.
- `glossary.md`: one file.

---

## 3. Frontmatter (YAML)

Every file in `notes/`, `experiments/`, `errata/`, `areas/`, `env-vars/` starts with a YAML block
between `---` lines. The block is machine-checked: `scripts/check.py` validates it against the
schema below.

### Schema

| Field | Type | Req. | Allowed values / format |
|---|---|---|---|
| `id` | string | yes* | for `notes/`, `experiments/`, `errata/` — `NNNN`, matching the filename prefix |
| `title` | string | yes | 10–120 characters, single line |
| `area` | string | yes | `subsystem` or `subsystem/sub`, latin, `[a-z0-9/-]` |
| `fork` | string[] | yes | see "Vocabularies" |
| `gpu` | string[] | yes | see "Vocabularies"; `generic` if GPU-independent |
| `date` | date | yes | `YYYY-MM-DD`, not in the future |
| `confidence` | string | yes | one of `verified`, `reported`, `hypothesis`, `refuted`, `disputed` |
| `sources` | string[] | yes | 1+ items; see "Evidence" |
| `status` | string | no | `active` (default), `superseded`, `stale` |
| `verified_on` | object[] | no** | list of `{fork, gpu, driver, os, commit}` |
| `commit` | string | no | short hash/tag when known |
| `driver` | string | no | GPU driver version |
| `os` | string | no | `windows-11-26100`, `windows-11-26300`, etc. |
| `tags` | string[] | no | lowercase, `[a-z0-9-]`, max 8 |
| `see_also` | string[] | no | paths to files in this repository |
| `superseded_by` | string | no | path; required with `status: superseded` |
| `refuted_by` | string | no | path or URL; **required** with `confidence: refuted` |
| `author` | string | no | handle; `anonymous` is fine |

\* `id` is not required for `areas/` and `env-vars/`.
\** required (at least one entry) with `confidence: verified`.

### Example

```yaml
---
id: "0001"
title: "Mesh shaders on Intel Arc B570 lead to DEVICE_HUNG"
area: "shaders/mesh"
fork: ["generic", "codec-d", "cool_fox"]
gpu: ["intel-arc-b570"]
date: "2026-11-27"
confidence: "verified"
sources:
  - "Layer log (UTF-16LE), session of 2026-11-2x, world entry"
  - "Diagnostic binary: shader-info --disasm across all 8865 mesh shaders"
verified_on:
  - fork: "generic"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
tags: ["mesh", "intel", "device-hung", "dxil"]
see_also: ["areas/shaders-mesh.md", "env-vars/VARS.md"]
---
```

### Vocabularies (closed lists)

**`fork`**: `generic`, `avatarmanz/VIctory`, `fxceless/victory-fork`,
`Belobug/VIctory-Belobug-AMD`, `Marvisak/VIctory`, `codec-d`, `cool_fox`.
A new fork is added by a dedicated MR that edits this list and `scripts/check.py`.

**`gpu`**: `generic`, `intel-arc-b570`, `intel-arc-a770`, `amd-rdna2`, `amd-rdna3`,
`nvidia-rtx30`, `nvidia-rtx40`.

**`area`** (closed top level): `shaders`, `shaders/mesh`, `memory`, `pipelines`, `loader`, `hle`,
`gpu-commands`, `performance`, `gpu`, `build`, `logging`, `input`, `audio`, `misc`.

**`confidence`** — see section 5.

---

## 4. Note body

Template: `templates/note-template.md`. Required sections:

1. **What we observe** — one paragraph, the fact, no search history.
2. **Details** — numbers, disassembly quotes, command output.
3. **How to verify** — a command someone else can repeat.
4. **What it means** — interpretation; if it is a guess, write "hypothesis: ..." here.
5. **References** — `see_also`, external sources.

Writing rules:

- Write in English. **Filenames and frontmatter fields are latin** (they are anyway).
- Identifiers, env variables, instructions (`s_sendmsg`, `VICTORY_MESH_TEST`), hashes and paths go
  in backticks.
- No "I think, probably". Either a fact with proof, or `confidence: hypothesis` and an explicit
  marker in the text.
- Do not paste whole logs. A quote is 3–10 lines; the rest is a conclusion and the path to your log
  (it need not be reproducible, but must not contain personal data).
- Link to fork code with a permalink pinned to a commit, not `main`, or the link lies within a
  month.

If you have raw research written in another language, translate it into English when submitting;
the community reads English.

---

## 5. `confidence`: what the levels mean

| Value | Meaning | Requirements |
|---|---|---|
| `verified` | reproduced yourself, with command and observed result | `verified_on` required (1+) |
| `reported` | seen elsewhere (log, issue, report), not verified yourself | a link in `sources` |
| `hypothesis` | inferred from reading code, not run | text marked as a hypothesis |
| `refuted` | checked and wrong | `errata/` only, `refuted_by` required |
| `disputed` | a contradicting fact exists, unresolved | link to the contradicting file in `see_also` |

`verified` without `verified_on` is a validation error. Lying in `verified_on` is pointless: the
next person arrives with another driver and sees the divergence.

---

## 6. What counts as evidence

Accepted:

- diagnostic binary output (`translate --validate`, `shader-info --disasm`);
- counters from the layer log, quoted 3–10 lines, noting that the log is UTF-16LE;
- disassembly: the instruction sequence and its offsets;
- numbers: "8865 shaders", "313 invalid", the category breakdown;
- a SHA-256 when you need to reference a specific file without attaching it;
- a permalink to fork code pinned to a commit.

Not accepted as sole evidence:

- "works for me" without fork version and GPU;
- a screenshot with no caption saying what it shows and in which build;
- a retelling of someone else's message with no link;
- an LLM conclusion with no run behind it (`confidence: hypothesis` is allowed, `verified` is not).

---

## 7. Forbidden (MR closed without discussion)

- Layer code, patches, diffs, game build scripts — those belong in the forks.
- Binaries of any kind: `.exe`, `.dll`, `.rpf`, `.pdb`, `.bin`, `.so`, `.dylib`, archives.
- Game files, assets, shader blobs, PSO caches.
- Keys, tokens, licenses, `.env`, cookies, private paths containing a username.
- Personal data: real names, addresses, email, IPs, account ids.
- Links to pirated copies, torrents, file hosts carrying the game image, or "where to download".
- DRM or anti-cheat circumvention, instructions for running an illegal copy.
- Files over 100 KiB (`check.py` enforces this); a text note that large is not a note.
- Generated noise: walls of agent reasoning, template echoes with no content.

Unsure? Ask in an issue before the MR. Removal on a rights-holder complaint is done without debate.

---

## 8. Review process

1. **Automated check.** CI (`.github/workflows/validate.yml`) runs `python scripts/check.py
   --strict`. Red CI means the MR is not reviewed.
2. **Content review.** One reviewer (rotation in `MAINTAINERS.md` once it exists) checks that:
   - the claim is a claim, not a retelling;
   - `confidence` is honest;
   - `area` and folder agree;
   - it is not a duplicate: the reviewer greps `area` plus keywords;
   - nothing forbidden is present.
3. **Changes** go in the same branch. Force-push is allowed only before the first review.
4. **Merge** is a squash with the message `notes: 0042 <title>`. After merge the number is taken
   forever.

Timelines: content review usually within a few days; this is a volunteer project. If an MR stalls,
ping in its issue rather than opening a second one for the same thing.

**Disputed facts.** Do not rewrite someone's `verified` to taste. Open an `experiments/` entry that
contradicts it and mark both files `confidence: disputed` with mutual `see_also`. Reproducibility
decides, not volume.

---

## 9. For AI agents

You are probably reading this as an agent. The rules are stricter for you, because your mistakes
scale.

1. **Read before writing.** `grep -r "^area: <your topic>" notes/ areas/ errata/`. If the fact
   already exists, extend it with a follow-up MR instead of creating a second file. A duplicate is
   worse than a gap: it creates two sources of truth.
2. **Check `errata/` before starting work.** Half the tokens saved is not walking a refuted path.
   If your hypothesis is in `errata/`, do not retest it without a new reason.
3. **One file, one fact.** Do not dump everything you learned in a session into one note. Five
   atomic notes beat one 400-line file.
4. **Do not present reading code as running it.** You read the emitter and concluded the counters
   are wrong — that is `confidence: hypothesis` until you ran the binary.
5. **Quote exactly.** Do not paraphrase disassembly or "improve" numbers. `8865` is `8865`, not
   "about 9000", unless you measured the rounding yourself.
6. **Do not insert secrets or paths with a username.** Replace `C:\Users\Developer\...` with
   `<repo>` or a relative path.
7. **Do not create files outside the allowed folders.** No `SUMMARY.md`, `REPORT.md`, `analysis/`.
   Anything that does not fit the schema goes into an issue as text.
8. **Run `python scripts/check.py` before the MR.** Read its output, not just the exit code.
9. **Mark uncertainty explicitly.** "Driver not recorded" is a valid value. An invented driver
   version is not.
10. **Do not touch someone else's `verified_on`.** Your confirmation is a new entry in the list.

---

## 10. Contribution license

By submitting an MR you agree that your contribution is licensed under **CC BY 4.0** (see
`LICENSE`) and that you have the right to license it that way. Attribution is the author's handle
plus a link to the repository. Quotes from third-party code and game names remain with their owners;
do not paste whole third-party texts.

---

## 11. Validation schema (`scripts/check.py`)

`check.py` is the only mandatory check. What it does:

- parses frontmatter **with no external dependencies** (its own mini-parser for a YAML subset), so
  it runs on a bare Python;
- checks required fields, types, closed vocabularies, date format, `id` == filename prefix;
- catches duplicate `id`s within a folder;
- requires `verified_on` for `verified`, `refuted_by` for `refuted`, `superseded_by` for
  `status: superseded`;
- rejects an unquoted numeric id (`0042` would become `42`, losing zeros);
- checks that `see_also` points at files that exist;
- finds binaries, files over 100 KiB, and suspicious download links;
- flags possible secrets (private keys, common token shapes).

Run:

```bash
python scripts/check.py              # validate the whole repository
python scripts/check.py --strict     # warnings fail too (what CI runs)
python scripts/check.py --list       # print every entry as a table
python scripts/check.py --json       # machine-readable output for tooling
```

Exit code `0` is clean, `1` has errors, `2` is a configuration problem with the script itself.
Warnings do not fail the build unless `--strict`.

**Do not run `check.py` against data you downloaded from elsewhere** and do not wire it into
someone else's repository without reading it: it reads the files you hand it, and its output is
meant for our own files.

---

## 12. Common mistakes

- `id: 42` instead of `id: "0042"` — YAML eats the leading zero. Always quote it.
- `area: shaders` on a file in `areas/gpu/` — mismatch; `check.py` warns.
- `confidence: verified` with an empty `verified_on` — error.
- A note about an env var in `notes/` instead of `env-vars/` — move it.
- A 200-character title — that is an abstract, not a title.
- Non-latin characters in a filename — rename it.
- A link to `github.com/.../blob/main/...` — replace with a commit-pinned permalink.
