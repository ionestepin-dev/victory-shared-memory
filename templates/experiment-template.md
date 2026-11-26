---
# --- REQUIRED -------------------------------------------------------------
id: "0000"                     # number = filename prefix, numbering separate from notes/
title: "Experiment: testing the hypothesis about X"
area: "shaders/mesh"
fork: ["generic"]
gpu: ["intel-arc-b570"]
date: "YYYY-MM-DD"
confidence: "verified"         # for an experiment usually verified or reported
sources:
  - "own run, session YYYY-MM-DD"
verified_on:                   # REQUIRED: where and on what
  - fork: "generic"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
# --- OPTIONAL -------------------------------------------------------------
status: "active"
tags: ["mesh", "repro"]
see_also:
  - "notes/0001-example-mesh-shaders-on-intel-arc.md"
author: "anonymous"
---

# <title>

## Hypothesis

One testable statement. Phrase it so it can be **falsified**: "if X, then Y happens within Z
seconds", not "X is related to Y".

## Environment

| Parameter | Value |
|---|---|
| Fork | |
| Commit / tag | not recorded |
| GPU | |
| GPU driver | not recorded |
| OS | windows-11 |
| RAM | |
| Build | `release` / `diag` (`--profile diag --features diagnostics`) |

## Environment variables

| Variable | Value |
|---|---|
| | |

If you set none, say so: that is a result too.

## Command

```bash
<exact command you can copy>
```

Setup (if needed): <steps, tool versions>.

## Expectation

What should happen if the hypothesis holds. Record it **before** the run — it protects against
fitting the result afterwards.

## Result

What actually happened. For crashes, the exact code (`DXGI_ERROR_DEVICE_HUNG (0x887A0006)`) and the
timing (15–24 s); for success, what is visible and for how long.

```
<quote of the output, 3–10 lines>
```

Repeatability: N runs out of M.

## Conclusion

Hypothesis confirmed / refuted / inconclusive. Why.

- If confirmed — link to the `notes/` entry where the fact is recorded.
- If refuted — an `errata/` entry is mandatory, linking back to this experiment.

## Limits

What may have influenced it: driver, commit, cache state, temperature, other running software. If
the result is unstable, how many runs and how they differed.

## Artifacts

Not attached. If you need to reference a specific file, a SHA-256 and a description:

```
sha256:<hex>  <what it is, size, origin>
```
