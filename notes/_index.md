# notes/ — atomic findings

One finding, one file. Format and rules: `../CONTRIBUTING.md`. What goes where: `../STRUCTURE.md`.

## How to read

```bash
# everything about mesh shaders
grep -rl '^area: "shaders/mesh"' .

# everything verified on Intel Arc
grep -rl 'intel-arc-b570' .

# everything refuted
grep -rl '^confidence: "refuted"' ../errata/
```

Search runs over frontmatter, not folder names — `area` is more precise than the tree.

## Numbering

`NNNN-slug.md`; the number is unique within this folder and never reused. Free number — `ls notes/
| sort | tail -1` and take the next one, or claim a block of ten for parallel work.

## State

| id | title | area | confidence | status |
|---|---|---|---|---|
| 0001 | Mesh shaders on Intel Arc B570 lead to `DEVICE_HUNG` | `shaders/mesh` | verified | active |

Add a row yourself when you add a file (until `scripts/index.py` generates this). Links are
relative: `[0001](0001-example-mesh-shaders-on-intel-arc.md)`.
