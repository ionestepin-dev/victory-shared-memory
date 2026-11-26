# Glossary

Layer and domain terms. Terms in latin, explanations in English. Where a topic is large, a link to
`areas/`.

| Term | What it is |
|---|---|
| **Victory** | A Rust compatibility layer that translates console Xbox Series graphics into Windows calls (D3D12/DXIL). Open forks: `avatarmanz/VIctory`, `fxceless/victory-fork`, `Belobug/VIctory-Belobug-AMD`, `Marvisak/VIctory`, `codec-d`, `cool_fox`. |
| **GFX10** | The AMD GPU architecture (RDNA1/2) that Xbox Series shaders are compiled for. The layer takes GFX10 ISA and translates it to DXIL. |
| **DXIL** | D3D12's intermediate representation (LLVM-based). Validated by `dxil.dll` from the Windows SDK. Code that passes the validator but the driver rejects is its own bug class. |
| **Dominance** | A control-flow property: block A dominates B if every path from entry to B passes through A. DXIL requires the single `setMeshOutputCounts` to dominate **all** mesh shader output writes. |
| **Mesh shader** | A shader stage that produces vertices and primitives without input geometry. A separate translation path; implemented in the layer via `setMeshOutputCounts`. |
| **`setMeshOutputCounts`** | The DXIL mesh shader intrinsic that sets the actual vertex/primitive counts on output. |
| **`s_sendmsg`** | A GCN instruction that sends a message to the shader block. In console mesh shaders it carries the output counts. |
| **`MSG_GS_ALLOC_REQ`** | The `s_sendmsg` message with id 9: a GS output allocation request. `m0 = vertices \| (primitives << 12)`. |
| **`m0`** | The source register for an `s_sendmsg` message; in the mesh path it holds the packed counts. |
| **`v_readfirstlane_b32`** | A GCN instruction that reads a value from wave lane 0 and broadcasts it to all lanes. Precedes `s_sendmsg` in the mesh counter pattern (two of them). |
| **`v_cmpx_eq_u32`** | A vector compare that writes `exec`: the active-lane mask. `v_cmpx_eq_u32 exec, 0, v0` leaves only lane 0. |
| **`s_lshl_b32` / `s_or_b32`** | Scalar shift-left and bitwise OR: assembling `m0` from `vertices` and `primitives << 12`. |
| **`exec`** | The wavefront execution mask: which lanes are active. |
| **PSO** | Pipeline State Object: a compiled pipeline state (shaders + fixed stages). The PSO cache affects load time and "first frame". |
| **HLE** | High-Level Emulation: replacing console system calls with layer implementations. |
| **`shaders.rpf`** | The archive of console shaders. **Not** stored in this repository; referenced only as the object of study. |
| **`VICTORY_MESH_TEST`** | Environment variable: `skip` disables the mesh path. A diagnostic workaround, not a fix. See `env-vars/VICTORY_MESH_TEST.md`. |
| **`DXGI_ERROR_DEVICE_HUNG`** | `0x887A0006`: the GPU stopped responding within the timeout (TDR). In the layer's context, a frequent symptom of an invalid or unsupported shader. |
| **`confidence`** | Frontmatter field: `verified` / `reported` / `hypothesis` / `refuted` / `disputed`. See `CONTRIBUTING.md`. |
| **`verified_on`** | Frontmatter field: a list of `{fork, gpu, driver, os, commit}` where the fact was confirmed. |
| **`area`** | Frontmatter field: the subsystem. Search by it, not by folder. |
| **UTF-16LE** | The encoding of layer logs. Grepping them without conversion yields garbage — convert first or use a tool that understands UTF-16. |
| **TDR** | Timeout Detection and Recovery: the Windows mechanism that resets a hung GPU. Hence `DEVICE_HUNG` instead of a freeze. |
