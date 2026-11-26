# areas/ — subsystem maps

A map is a living document: how the subsystem is built, where its boundaries are, which problems are
known, which notes belong to it. A map **links to** `notes/`; it does not restate them.

## Why separate from notes/

A map is edited by everyone, often; a note is atomic and nearly immutable. Mixing them produces a
file everyone edits at once and nobody owns.

## Planned and existing maps

| File | Subsystem | State |
|---|---|---|
| `shader-translation.md` | console AMD GFX10 → DXIL | planned |
| `shaders-mesh.md` | mesh shaders as a separate path | planned |
| `memory-commit.md` | memory, commits, reservation | planned |
| `pipelines-pso.md` | pipelines, PSO cache | planned |
| `loader-pe.md` | loader and PE | planned |
| `hle.md` | high-level emulation | planned |
| `gpu-commands.md` | GPU command translation, queues | planned |
| `performance-frametiming.md` | performance, ticks | planned |
| `gpu/intel-arc.md` | Intel Arc | planned |
| `gpu/amd.md` | AMD | planned |
| `gpu/nvidia.md` | NVIDIA | planned |

`planned` means the map is not written yet; it is an invitation, not a promise. If you know a
subsystem better than most, writing its map is the most valuable contribution after a refutation.

## Requirements for a map

- Frontmatter per `../CONTRIBUTING.md` (`id` is optional for `areas/`).
- Sections: subsystem boundaries · how it is built · inputs/outputs · known problems · links to
  notes · open questions.
- Every fact is either linked to `notes/` or marked "not verified".
- No copy-paste from notes: a link plus one line about what it says.
