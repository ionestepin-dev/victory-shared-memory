---
# --- REQUIRED -------------------------------------------------------------
id: "0000"                     # number = filename prefix, always quoted
title: "Short name of the finding"   # 10-120 chars, single line
area: "shaders/mesh"           # closed top-level list, see CONTRIBUTING.md
fork: ["generic"]              # generic | avatarmanz/VIctory | fxceless/victory-fork |
                               # Belobug/VIctory-Belobug-AMD | Marvisak/VIctory | codec-d | cool_fox
gpu: ["generic"]               # generic | intel-arc-b570 | intel-arc-a770 | amd-rdna2 |
                               # amd-rdna3 | nvidia-rtx30 | nvidia-rtx40
date: "YYYY-MM-DD"             # not in the future
confidence: "hypothesis"       # verified | reported | hypothesis | refuted | disputed
sources:                       # 1+ items: what exactly you read/ran
  - "command or log: what and where"
# --- OPTIONAL -------------------------------------------------------------
status: "active"               # active | superseded | stale
verified_on:                   # REQUIRED with confidence: verified (1+ entries)
  - fork: "generic"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
commit: "not recorded"         # short hash/tag
driver: "not recorded"
os: "windows-11"
tags: ["mesh", "dxil"]         # max 8, lowercase
see_also:                      # existing files in this repo, relative paths
  - "areas/shaders-mesh.md"
superseded_by: ""              # only with status: superseded
refuted_by: ""                 # only with confidence: refuted
author: "anonymous"
---

# <title on one line>

## What we observe

One paragraph. The fact, not the search history. A reader should get the point without scrolling.

## Details

- Numbers, values, timings.
- A disassembly quote (3–10 lines) or command output:

```
<minimal quote>
```

- If this is a guess from reading code, mark it here: **hypothesis: ...**.

## How to verify

The exact command and the expected result. If it was verified on specific hardware, say so.

```bash
<command>
```

Expected: <what should be visible if the fact holds>.

## What it means

Interpretation and consequences. If a consequence is itself a hypothesis, say so.

## Limits

What it was **not** verified on, which conditions could change the result, what remains unknown.

## References

- `see_also` — files in this repository.
- External — a commit-pinned permalink, not `main`.
