---
title: "Victory layer environment variables"
area: "build"
fork: ["generic"]
gpu: ["generic"]
date: "2026-11-27"
confidence: "reported"
sources:
  - "notes/0001-example-mesh-shaders-on-intel-arc.md"
  - "Community builds: diagnostic runs on Intel Arc B570"
status: "active"
---

# Layer environment variables

The table is the single source of truth for names. A row with no "verified on" is suspect.

| Variable | Values | Effect | Verified on | Found by | Card |
|---|---|---|---|---|---|
| `VICTORY_MESH_TEST` | `auto` (default), `skip` | `skip` disables the mesh path. On Intel Arc B570 `DXGI_ERROR_DEVICE_HUNG (0x887A0006)` no longer reproduces, but geometry is not drawn (empty) | fork: generic / codec-d / cool_fox; GPU: intel-arc-b570; OS: Windows 11; driver: not recorded | community (see `notes/0001`) | [VICTORY_MESH_TEST.md](VICTORY_MESH_TEST.md) |

## Unknown so far

- The full variable list has not been compiled. Open task: grep the fork sources for `env::var` /
  `std::env` and record findings as `confidence: reported` until someone runs them.
- Overlap with variables of DXVK/VKD3D-like layers (if the layer reads them) is untested.

## How to add

1. Take `../templates/note-template.md` → save as `env-vars/<NAME>.md`.
2. Fill "Verified on" with real values; write "not recorded" for unknowns.
3. Add a row to the table above.
4. `python ../scripts/check.py`.
