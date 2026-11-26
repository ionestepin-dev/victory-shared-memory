# areas/gpu/ — maps for specific GPUs

GPU is its own axis because it is the one dimension along which forks genuinely diverge in behavior
**given identical layer code**. The same DXIL passes on NVIDIA, passes on AMD, and crashes on Intel
Arc. Knowing what each vendor forgives is not a detail — it is the difference between "works" and a
black screen.

## Files

| File | GPU | State |
|---|---|---|
| `intel-arc.md` | Intel Arc (Alchemist, Arc B-series) | planned |
| `amd.md` | AMD (RDNA2/RDNA3) | planned |
| `nvidia.md` | NVIDIA (RTX 30/40) | planned |

## What to put in a GPU map

- Which validator checks are stricter than elsewhere, with an example shader and the error text.
- What crashes on this hardware and after how long.
- Drivers: version, date, known regressions.
- Links to `notes/` with `area: gpu` and to `experiments/` where it was reproduced.

The confirmed general principle: **Intel is stricter than AMD/NVIDIA** — what they forgive, Arc
rejects. This does not mean the bug is "Intel-only": it means the layer has a validation hole that
Arc simply does not forgive. Phrase it that way.
