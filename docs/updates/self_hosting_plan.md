# ЖАР Self-Hosting Roadmap

## Motivation
- Accelerate language evolution by writing the compiler/tooling in ЖАР itself.
- Keep Rust as the "safety/performance" core (VM, runtime services, AOT/JIT), while moving high-level logic into ЖАР.
- Enable contributors to iterate entirely in the Bulgarian syntax without switching contexts.

## Phase 1 – Tooling in ЖАР
- **Targets:** formatter, lint/analyzer pipeline, initial LSP diagnostics.
- **Bootstrap:** existing Python/Rust components invoke ЖАР modules via FFI/CLI bridges.
- **Deliverables:**
  - Formatter prototype (`zhar fmt`) implemented in ЖАР.
  - Analyzer routines (AST walk, diagnostics) prototyped in ЖАР; Rust bridge exposes results to LSP.
  - Updated CLI commands using the ЖАР tooling modules.

## Phase 2 – Parser & Typed IR in ЖАР
- **Goal:** Implement ЖАР parser + typed IR generator in the language itself.
- **Rust role:** consume typed IR (from ЖАР) and handle IR → VM/AOT pipeline.
- **Steps:**
  1. Port grammar/lexer tables to ЖАР.
  2. Reproduce typed IR data structures and checks in ЖАР.
  3. Provide compatibility layer so Rust backend can accept IR emitted from ЖАР code.
- **Outcome:** "dual pipeline" – current Python frontend remains as fallback; ЖАР frontend becomes primary for tooling.

## Phase 3 – Full Toolchain Integration
- **Targets:**
  - LSP, formatter, CLI, docs tooling all rely on the ЖАР-based compiler.
  - Bridges/tooling that now live in Python (e.g., PHP bridge logic) progressively rewritten in ЖАР.
- **Rust remains** for performance-critical execution (VM, multi-core runtime, observability services).
- **Deliverables:**
  - ЖАР compiler artifacts (bytecode/IR) consumed by runtime.
  - Self-hosted build where `zhar build` uses ЖАР parser by default.

## Timeline & Dependencies
1. **Phase 1 (tooling)** – short-term (weeks). Dependencies: stable AST/IR representation, FFI hooks.
2. **Phase 2 (parser/IR)** – mid-term (months). Requires: finalized grammar docs, typed IR specs, robust test suite.
3. **Phase 3 (full toolchain)** – longer-term. Depends on successful rollout of Phase 1/2 and runtime integrations.

## Risks & Mitigations
- **Performance regression:** keep Rust fallback pipeline (feature flag) while optimizing ЖАР implementation.
- **Testing coverage:** reuse golden tests + LSP diagnostics to validate ЖАР toolchain.
- **Contributor ramp-up:** provide docs/examples for writing compiler modules in ЖАР.

## Next Actions
- Freeze list of components for Phase 1 and open issues/RFCs for each module.
- Define FFI/binding contract for ЖАР tooling modules.
- Start migrating formatter/analyzer logic to ЖАР with per-module validation.
