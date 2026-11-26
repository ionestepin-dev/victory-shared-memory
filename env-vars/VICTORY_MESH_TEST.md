---
title: "VICTORY_MESH_TEST — disabling the mesh path"
area: "shaders/mesh"
fork: ["generic"]
gpu: ["generic"]
date: "2026-11-27"
confidence: "reported"
sources:
  - "notes/0001-example-mesh-shaders-on-intel-arc.md"
  - "Community diagnostic runs on Intel Arc B570"
verified_on:
  - fork: "generic"
    gpu: "intel-arc-b570"
    driver: "not recorded"
    os: "windows-11"
    commit: "not recorded"
status: "active"
---

# `VICTORY_MESH_TEST`

## Values

| Value | Meaning |
|---|---|
| `auto` | default — the mesh path is enabled if the layer supports it |
| `skip` | the mesh path is disabled |

Unknown values behave like `auto` (not verified separately — `hypothesis`).

## Effect

`VICTORY_MESH_TEST=skip` **fully stabilizes** a session on Intel Arc B570: `DXGI_ERROR_DEVICE_HUNG`
(`0x887A0006`), which occurred 15–24 s after world entry, no longer reproduces.

The cost: geometry drawn by the mesh path is not output. So this is a diagnostic workaround, not a
fix.

## Why it matters

It separates "the mesh path crashes" from "everything else crashes": if `skip` is stable, the problem
is localized to mesh translation, not to memory, PSO or the loader.

## Verified on

- GPU: Intel Arc B570 (10 GB).
- Forks: reproduces in third-party builds too (codec-d / cool_fox), so the behavior is not
  fork-specific (see `notes/0001`).
- Driver and commit are not recorded — add them to `verified_on` on the next check.

## Related

- `notes/0001-example-mesh-shaders-on-intel-arc.md` — why the mesh path crashes.
- `areas/shaders-mesh.md` — the mesh subsystem map.
- `env-vars/VARS.md` — the full variable table.
