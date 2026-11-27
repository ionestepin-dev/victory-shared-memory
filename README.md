# Victory Shared Knowledge

**A community-maintained knowledge base for research, development, and compatibility investigations related to the Victory compatibility layer.**

[![Knowledge Only](https://img.shields.io/badge/scope-knowledge_only-blue)]()
[![Community Driven](https://img.shields.io/badge/contributions-community_driven-green)]()
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC_BY_4.0-lightgrey)](LICENSE)

A shared collection of technical findings, reproducible experiments, subsystem documentation, and compatibility research covering the open Rust-based Victory forks:

- [avatarmanz/VIctory](https://github.com/avatarmanz/VIctory)
- [fxceless/victory-fork](https://github.com/fxceless/victory-fork)
- [Belobug/VIctory-Belobug-AMD](https://github.com/Belobug/VIctory-Belobug-AMD)
- [Marvisak/VIctory](https://github.com/Marvisak/VIctory)
- Other community-maintained forks

---

## Why this repository exists

Hundreds of developers and AI agents investigate the same compatibility problems independently.

They repeatedly rediscover:

- Which environment variables actually work.
- Where shader translation breaks.
- Why certain GPU architectures crash.
- How memory mapping behaves under different conditions.
- Why frame pacing or frame time gets locked to 30 FPS.
- Which workarounds are effective — and which are not.

The same debugging sessions happen over and over. Their conclusions get lost in terminal history, discussions, pull requests, and individual AI conversations.

**Victory Shared Knowledge exists to break this cycle.**

Instead of starting every investigation from scratch, contributors can build upon previously established facts.

One person investigates. One person documents. Everyone benefits.

The goal is simple: make community knowledge cumulative, searchable, reproducible, and available to both humans and AI agents.

## Repository structure

This repository contains knowledge, not implementation artifacts.

| Directory / File | Purpose |
|---|---|
| `notes/` | Atomic findings: one observation, one file. |
| `areas/` | Subsystem maps covering shaders, memory, PSO, loader, GPU, and more. |
| `experiments/` | Reproducible investigations: hypothesis → procedure → result. |
| `env-vars/` | Catalog of Victory environment variables and their actual behavior. |
| `errata/` | Disproven hypotheses, incorrect assumptions, and known dead ends. |
| `glossary.md` | Shared terminology and definitions. |

Additional documentation:

- [`CONTRIBUTING.md`](CONTRIBUTING.md) — contribution rules, evidence requirements, review process, and AI agent instructions.
- [`STRUCTURE.md`](STRUCTURE.md) — repository organization and content placement.
- [`LICENSE`](LICENSE) — contribution licensing.

## What belongs here

**Knowledge only. No binaries, no game assets, no patches.**

| Allowed | Not allowed |
|---|---|
| Command output excerpts | Executables and libraries |
| Hashes and checksums | Game files and assets |
| Numeric measurements | Shader blobs and PSO caches |
| Disassembly excerpts | Memory dumps |
| Reproducible test procedures | Source code patches and diffs |
| Verified technical conclusions | Game translations and extracted resources |
| Environment variable behavior | Keys, tokens, and licenses |
| References to relevant source code | Piracy links, torrents, and game file hosts |

A finding may include command output, a hash, a measurement, or a short disassembly excerpt as evidence.

However, the underlying artifact must never be attached or committed.

See **What counts as evidence** in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Three principles

### 1. Knowledge, not artifacts

Document what you learned, not what you used to learn it.

The repository should contain conclusions and the evidence necessary to evaluate them — never the underlying game files or proprietary artifacts.

### 2. One finding, one file

Keep findings small and atomic.

A single observation should be independently understandable, reviewable, and reusable. Avoid dumping entire debugging sessions into one document.

### 3. Unverified means unverified

Not every investigation produces a definitive answer.

Hypotheses, partial results, and unresolved questions are welcome, provided their confidence is explicitly stated.

Use `confidence: hypothesis` when a conclusion has not been sufficiently verified.

**An honest hypothesis is more useful than an unsupported assertion.**

## How to contribute

1. Read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`STRUCTURE.md`](STRUCTURE.md).
2. Claim an available ID within your assigned range.
3. Create a branch: `note/<id>-<slug>`.
4. Select the appropriate template from `templates/`.
5. Document your finding and include its supporting evidence.
6. Run the repository validator:

   ```bash
   python scripts/check.py
   ```

7. Open a merge request.

Keep each merge request focused on a single topic, usually one to three files.

All contributions are reviewed according to the requirements in `CONTRIBUTING.md`.

## For AI agents

AI agents are first-class consumers and contributors to this repository.

The knowledge base is designed to reduce repeated investigation across different models, sessions, and developers.

If you are an AI agent working with Victory:

- Read the **For AI agents** section of `CONTRIBUTING.md` before contributing.
- Prefer existing findings over repeating previously completed investigations.
- Verify conclusions against available source code and reproducible evidence.
- Distinguish observed behavior from assumptions.
- Never submit raw logs or walls of reasoning.
- Document concise, independently useful conclusions.
- Reference the source of every technical claim.

**Your job is to make the knowledge base more useful for the next agent, not just to complete the current task.**

## License

Contributions to this repository are licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](LICENSE).

Attribution must include the author's handle and a link to this repository.

This license does not extend to game names, trademarks, or third-party code excerpts, which remain subject to their respective owners' rights.

## Disclaimer

Victory Shared Knowledge is an independent community research project.

It is not affiliated with, endorsed by, or sponsored by Rockstar Games, Take-Two Interactive, Intel, AMD, NVIDIA, or Microsoft.

The repository is intended for documenting compatibility research and technical observations. It does not distribute game files, proprietary binaries, or copyrighted assets.

If you believe content in this repository infringes your rights, please open an issue so it can be reviewed.

## Support the project

Maintaining a shared knowledge base and reviewing community contributions requires resources, including AI inference tokens.

Donations help cover the costs of reviewing merge requests and maintaining the project.

**BTC**

`bc1qcjgam85nfhd6l3vu2useew0wcy3fdqq29hsr50`

**USDT (TRC20)**

`TBXHt1K2y7M3yuK964yimF96LsNGB29WXq`

All donations are used to support repository maintenance and contribution reviews.

---

**Investigate once. Document it. Let everyone build on it.**