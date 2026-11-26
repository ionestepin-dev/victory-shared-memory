---
id: "0001"
title: "Mesh shaders on Intel Arc B570 lead to DXGI_ERROR_DEVICE_HUNG"
area: "shaders/mesh"
fork: ["generic", "codec-d", "cool_fox"]
gpu: ["intel-arc-b570"]
date: "2026-11-27"
confidence: "verified"
sources:
  - "Layer logs (UTF-16LE) from world-entry sessions; the 15-24 s delay and code 0x887A0006 were observed"
  - "Diagnostic binary: shader-info <shaders.rpf> --disasm, survey of all 8865 mesh shaders"
  - "Diagnostic binary: translate <shaders.rpf> --validate (via dxil.dll from the Windows SDK)"
verified_on:
  - fork: "generic"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
  - fork: "codec-d"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
  - fork: "cool_fox"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
tags: ["mesh", "intel", "device-hung", "dxil", "sendmsg"]
see_also:
  - "env-vars/VICTORY_MESH_TEST.md"
  - "env-vars/VARS.md"
author: "anonymous"
---

# Mesh shaders on Intel Arc B570 lead to `DXGI_ERROR_DEVICE_HUNG`

## What we observe

The Victory layer translates console AMD GFX10 shaders to DXIL; mesh shaders take a **separate
translation path**. On Intel Arc B570 (10 GB) that path leads to `DXGI_ERROR_DEVICE_HUNG`
(`0x887A0006`) **15–24 seconds** after world entry. The cause is not specific to one fork: the
symptom reproduces in third-party builds (`codec-d`, `cool_fox`), so it is a project-level problem.
`VICTORY_MESH_TEST=skip` fully stabilizes the session, but with no geometry.

## Details

### 1. Symptom and localization

- Code: `DXGI_ERROR_DEVICE_HUNG` (`0x887A0006`), i.e. a TDR — the GPU did not answer in time.
- Timing: 15–24 s after world entry, a stable range, not an instant crash on load.
- `VICTORY_MESH_TEST=skip` (mesh path disabled) → the crash does **not** reproduce. So the mesh path
  is at fault, not memory, PSO or the loader.
- Reproduces on `codec-d` and `cool_fox` → not a single-fork bug.

### 2. What all mesh shaders have in common

All **8865** mesh shaders in `shaders.rpf` declare the same header:

```
threads=128, max_vertices=128, max_primitives=128, topology=2
```

Identical declared maxima, although the real counters are almost certainly different per shader.

### 3. How the console code reports the real counts

Output counts travel through `s_sendmsg` with id 9 (`MSG_GS_ALLOC_REQ`), where
`m0 = vertices | (primitives << 12)`. In the live game code the pattern is:

```
v_readfirstlane_b32  ...            ; (2 of them)
v_cmpx_eq_u32        exec, 0, v0    ; keep only lane 0
s_lshl_b32           s7, s7, 12
s_or_b32             s6, s7, s6
s_mov_b32            m0, s6
s_sendmsg            ...
```

So the counts are assembled from two registers and passed into `m0` for `s_sendmsg`.

### 4. Where exactly it breaks

In the current emitter, `setMeshOutputCounts` is set to the **declared maxima (128, 128)** rather
than the real counts. That is suspicious: DXIL expects the actual number from
`setMeshOutputCounts`.

The natural attempt is to take the real counts from the `GS_ALLOC_REQ` block. It hits a structural
limit:

- checked on **all 8865** shaders: `senders=1, exports=3, dominates=false`;
- the block containing that `s_sendmsg` does **not dominate** all exports;
- DXIL requires the single `setMeshOutputCounts` to dominate **all** output writes.

Consequence: you cannot simply "substitute the real counts" — first you must either prove dominance
or restructure the CFG so it holds (see the hypothesis below).

### 5. Validation

Running `translate <rpf> --validate` (via `dxil.dll` from the Windows SDK) yields ~**313** invalid
shaders:

| Category | Count | Text / cause |
|---|---|---|
| Address in an SGPR that is not a root parameter | 195 | `an address in an SGPR that is no root parameter` |
| Mesh shader outputs > 32768 | 71 | vertex + primitive output exceed the limit |
| Incompatible interpolation mode | ~44 | on one line of the signature |

### 6. Intel is stricter than the rest

What AMD and NVIDIA forgive, Arc rejects. So "it works on NVIDIA" does not refute the bug: on Intel
we see a DXIL/driver contract violation that other vendors simply do not check.

## How to verify

Build the diagnostic binary and run it against your `shaders.rpf`:

```bash
cargo build --profile diag --features diagnostics
<bin> translate   <shaders.rpf> --list        # list shaders
<bin> shader-info <shaders.rpf> --disasm      # disassembly: the v_readfirstlane -> s_sendmsg pattern
<bin> translate   <shaders.rpf> --validate    # validate via dxil.dll (Windows SDK)
```

Expected on Intel Arc B570:

- `--disasm` shows the identical header (`128/128/128, topology=2`) on mesh shaders and the `m0`
  assembly pattern via `s_lshl_b32`/`s_or_b32` before `s_sendmsg`;
- `--validate` reports ~313 errors with a breakdown close to the table above;
- running the game on B570 crashes with `0x887A0006` 15–24 s after world entry;
- with `VICTORY_MESH_TEST=skip` there is no crash and no geometry.

If you do not have `shaders.rpf`, this step cannot be run; then your confirmation is `reported`, not
`verified`.

## What it means

- The crash is not "a bad shader" but systemic: all 8865 mesh shaders are identical in their
  declarations, and the emitter sets the maxima instead of the real counts for all of them.
- The dominance constraint is a real blocker: `senders=1, exports=3, dominates=false` on every
  shader means you cannot just "take the counts from `s_sendmsg`".
- Part of the 313 invalid shaders (71 — outputs over the 32768 limit) is directly tied to the
  declared 128×128 maxima: if the real counts are smaller, the limit may stop being violated. This
  is a **hypothesis** to be tested once the dominance problem is solved.

**Hypothesis (untested):** the correct path is either to prove the `s_sendmsg` block dominates all
exports after CFG normalization (unlikely, given `dominates=false` on all 8865), or to insert a
single `setMeshOutputCounts` at a dominating point and feed it values computed from `GS_ALLOC_REQ`
through SSA forwarding rather than through the `m0` register. To be tested in `experiments/`.

## Limits

- The Intel driver and fork commits are **not recorded** — record them in `verified_on` when you
  reproduce.
- Third-party builds (`codec-d`, `cool_fox`) were checked on the same B570; other GPUs untested.
- The link between "71 shaders with outputs > 32768" and "counts of 128×128" is a hypothesis, not a
  measurement.
- Why this surfaces specifically as a TDR (rather than, say, silent drop) was not instrumented at
  the driver level.

## References

- `env-vars/VICTORY_MESH_TEST.md` — how to disable the mesh path.
- `env-vars/VARS.md` — the variable catalog.
- `areas/gpu/intel-arc.md` — what Arc checks more strictly (planned).
- `areas/shaders-mesh.md` — the mesh subsystem map (planned).
