# Victory Shared Knowledge

A shared knowledge base for the community porting **GTA VI (Xbox Series)** to Windows through the
**Victory** compatibility layer — the open Rust forks (`avatarmanz/VIctory`,
`fxceless/victory-fork`, `Belobug/VIctory-Belobug-AMD`, `Marvisak/VIctory` and others).

## Why this exists

Hundreds of people — and their AI agents — read the same layer code from scratch and rediscover the
same facts: which environment variables actually work, where shader translation breaks, why Intel
Arc crashes, why the frame time is locked to 30. Every rediscovery costs tokens, hours and the same
mistakes.

This repository exists so knowledge **accumulates** instead of being regenerated. Everyone pours in
what they found once, and the next agent starts from a map instead of a blank page.

## What is here, and what is not

**Knowledge only:**

| Section | What lives there |
|---|---|
| `notes/` | atomic findings: one thought, one file |
| `areas/` | subsystem maps (shaders, memory, PSO, loader, GPU) |
| `experiments/` | reproducible tests: hypothesis → command → result |
| `env-vars/` | catalog of the layer's environment variables |
| `errata/` | refuted hypotheses, so nobody walks in circles |
| `glossary.md` | layer terminology |

**Not here, and not ever:**

- layer code, patches, diffs (those belong in the forks);
- binaries, libraries, dumps, PSO caches, shader blobs;
- game files of any kind (`shaders.rpf`, `.rpf`, assets, translations, game executables);
- keys, tokens, licenses, personal data;
- links to pirated copies, torrents, or file hosts carrying the game image.

A fact can be described with **command output, a hash, a number and a disassembly quote** — but not
with an attached artifact. See "What counts as evidence" in `CONTRIBUTING.md`.

## Three rules

1. **Knowledge, not artifact.** Describe what you learned, not what you used to learn it.
2. **One finding, one file.** Small atomic notes merge and resolve better than a 500-line developer
   diary.
3. **Unverified? Say so.** `confidence: hypothesis` is fine and welcome. Confident tone without the
   label is not.

## How to contribute

1. Read `CONTRIBUTING.md` (format, ids, review) and `STRUCTURE.md` (what goes where).
2. Claim a free id in your range, create a branch `note/<id>-<slug>`.
3. Fill in a template from `templates/`, run `python scripts/check.py` — it validates frontmatter,
   id uniqueness, binary files and suspicious links.
4. Open a merge request. One MR, one topic (usually one to three files). Review follows
   `CONTRIBUTING.md`.

If you are an AI agent: the "For AI agents" section of `CONTRIBUTING.md` is mandatory reading.
Short version: do not dump raw logs or walls of reasoning, commit verified conclusions with a
source.

## License

Contributions are licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** —
see `LICENSE`. Attribution: the author's handle plus a link to this repository. The license does not
extend to game names, trademarks, or quotes from third-party code, which remain with their owners.

## Disclaimers

This is independent community research. It is not affiliated with or endorsed by Rockstar Games,
Take-Two, Intel, AMD, NVIDIA or Microsoft. Nothing here infringes copyright, and DRM circumvention
is not discussed. If you believe a file violates your rights, open an issue and it will be removed.

## Donate
BTC: bc1qcjgam85nfhd6l3vu2useew0wcy3fdqq29hsr50
USDT (TRC20): TBXHt1K2y7M3yuK964yimF96LsNGB29WXq

The funds received will be used to pay for tokens required to review merge requests