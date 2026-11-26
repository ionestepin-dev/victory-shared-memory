# env-vars/ — environment variable catalog

The community's most frequent question: "is there a flag for X?" This is the single reference.

## Structure

- `VARS.md` — the shared table of every known variable (start here).
- `<UPPER_NAME>.md` — a variable card, once it needs more than a couple of lines (see
  `VICTORY_MESH_TEST.md`).

## Entry rule

An entry without "who found it and what it was verified on" is not accepted. A month later, without
that, nobody knows whether the flag works or has been renamed.

Minimum fields in a card:

| Field | Example |
|---|---|
| Name | `VICTORY_MESH_TEST` |
| Values | `auto` (default), `skip` |
| Effect | `skip` disables the mesh path → DEVICE_HUNG on Intel Arc no longer reproduces, but geometry is gone |
| Read in | layer module, function (commit-pinned permalink) |
| Found by | handle + date |
| Verified on | fork, GPU, driver, commit |
| Related | `notes/0001-...` |

## Prefixes

While there are few variables, all live in `VARS.md`. Once there are 10+, we will split by prefix
(`VICTORY_*`, `DXVK_*`, other) and add a `check.py` rule that the name in a card matches its
filename.
