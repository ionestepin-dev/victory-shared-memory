# experiments/ — reproducible experiments

A note is a claim. An experiment is proof. This is where proof lives.

## Format

Template: `../templates/experiment-template.md`. Skeleton:

```
hypothesis → environment → command → expectation → result → conclusion
```

Always record:

- fork and **commit/tag** (if unknown, honestly "not recorded");
- GPU, driver, OS;
- environment variables (which ones, which values);
- the exact launch command;
- what was observed: the error message, timing, counter — not "doesn't work".

## Rules

- **One experiment, one testable hypothesis.** Not "I tested everything".
- An experiment must be repeatable *in principle*: if it needs your machine and luck, say so under
  "Limits".
- Record the result even when the hypothesis is not confirmed. Especially then: an unconfirmed
  hypothesis goes to `../errata/`, and the experiment stays here as the primary source.
- An experiment confirmed several times on different hardware produces a `notes/` entry; repeat
  confirmations are added here as new files with the same `area`, not by editing the original.
- Do not attach dumps, whole logs or binaries. A quote + SHA-256 + the path on your machine.

## Numbering

`NNNN-slug.md`, numbering independent of `notes/` and `errata/`. Unique within this folder.

## Relationship to notes

An experiment links to the note (`see_also`); the note links to the experiment that confirms it. If
a note says `confidence: verified`, its `verified_on` must state what it was verified on, and
ideally link to the experiment.
