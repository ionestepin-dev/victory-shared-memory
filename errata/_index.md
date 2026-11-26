# errata/ — refuted hypotheses

The most underrated section. Most lost hours are spent circling something already refuted. This is
where "that does not happen, we checked" lives.

## Format

`NNNN-slug.md`; the `slug` describes the **hypothesis**, not the conclusion:

- good: `0003-real-mesh-counts-are-enough-to-fix-device-hung`
- bad: `0003-why-sendmsg-does-not-work`

Required body structure:

1. **Hypothesis** — how it was stated (the one that turned out wrong).
2. **Why it looked plausible** — so the reader understands the temptation.
3. **Why it is wrong** — the fact that kills it.
4. **How it was checked** — the command, the number, the disassembly quote.
5. **What is true instead** — link to `notes/`.
6. **Under what conditions it could revive** — new layer version, another fork, other hardware.

## Frontmatter

- `confidence: "refuted"` — mandatory.
- `refuted_by` — mandatory: path to the refuting file or a link to the evidence.
- `sources` — where the hypothesis was floated (issue, chat, log), if known.

## Why a separate folder

If a refutation sits in `notes/` with ordinary `confidence`, an agent grepping for "mesh" pulls up
the hypothesis and takes it for fact. A separate folder plus a hard `refuted` field make that
mistake impossible: everything here is, by definition, wrong.

## Rules

- Refute with a **fact**, not an opinion. "I think this won't work" is not errata, it is a
  hypothesis.
- Do not delete errata when a hypothesis becomes true again — add `status: superseded` and a link to
  the new note. History matters.
- First thing on a new task: `grep -r` `errata/` for your hypothesis' keywords.
