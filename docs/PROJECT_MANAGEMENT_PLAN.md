# 🗂️ Project Management Plan (Public)

## 1. Projects / Boards

- **Board name:** `Public Roadmap`
- **Columns:** `Backlog → Ready → In Progress → Review → Blocked → Done`
- **Automation:**
  - New issues with labels `bug`, `enhancement`, `tech-debt` enter **Backlog**
  - PR merged with `Fixes #ID` moves linked issue to **Done**
  - Issues tagged `blocked` auto-move to **Blocked**
- **Views:** Saved filters for `Milestone = v2.3.0`, `Label = zpm`, `Label = lsp`, `Label = docs`

## 2. Milestones

| Milestone | Target date | Goal | Candidate issues |
|-----------|-------------|------|------------------|
| `v2.3.0-alpha` | 2025-12-10 | MVP 0.1 end-to-end + Rust/C++ stability | #201, #202, #205 |
| `ZPM Launch` | 2026-01-15 | Public registry + policies + packages | #210, #211, #212 |
| `LSP Production` | 2026-01-30 | VS Code/Neovim extensions с cross-file анализ | #220, #221 |
| `Docs 80% Coverage` | 2026-02-15 | ≥80% работещи примери, README/Guides обновени | #230, #231 |

> 🔁 Milestone naming pattern: `vX.Y.Z-alpha`, `vX.Y.Z-beta`, `vX.Y.Z-rc`, `vX.Y.Z`. Non-version initiatives (`ZPM Launch`, `LSP Production`) stay open-ended until completion.

## 3. Backlog (proposed issues)

| # | Title | Labels | Milestone | Project column | Owner |
|---|-------|--------|-----------|----------------|-------|
| #201 | `ZPM: Bootstrap registry.zhar.bg (API + auth)` | `zpm`, `backend`, `infra` | `ZPM Launch` | Ready | Registry squad |
| #202 | `ZPM: SemVer & signing policy validation service` | `zpm`, `security`, `tech-debt` | `ZPM Launch` | Backlog | Registry squad |
| #203 | `ZPM: Publish ≥10 официални пакета извън stdlib` | `zpm`, `docs`, `examples` | `ZPM Launch` | Backlog | Libraries squad |
| #205 | `MVP 0.1: Smoke тестове за 10 examples (lexer→runtime)` | `mvp`, `testing` | `v2.3.0-alpha` | In Progress | Core team |
| #206 | `Release: автоматизирай docker digest upload към ghcr + registry.zhar.bg` | `releng`, `automation`, `tech-debt` | `v2.3.0-alpha` | Ready | RelEng |
| #210 | `Playground: v3 backend върху C++ core v3` | `playground`, `backend`, `performance` | `v2.3.0-beta` | Backlog | Web squad |
| #211 | `Playground: публичен deploy + DNS (playground.zhar-lang.org)` | `playground`, `infra` | `v2.3.0-beta` | Backlog | DevOps |
| #220 | `LSP: Cross-file symbol resolution + go-to-definition` | `lsp`, `performance` | `LSP Production` | Backlog | Tools squad |
| #221 | `LSP: VS Code marketplace release + telemetry` | `lsp`, `release` | `LSP Production` | Backlog | Tools squad |
| #230 | `Docs: Examples migration ≥80% (завършване на 186 теста)` | `docs`, `examples` | `Docs 80% Coverage` | Backlog | Documentation |
| #231 | `Docs: Type annotations & usage примери в stdlib` | `docs`, `tech-debt` | `Docs 80% Coverage` | Backlog | Documentation |

> 📌 Issue numbers above are placeholders for quick reference. When creating real GitHub issues, reuse the same titles/labels and let GitHub assign actual IDs.

## 4. Issue Workflow & Commit Linking

1. **Create issue** using the appropriate template (Bug / Feature / Tech Debt) and assign:
   - Milestone (from section 2)
   - Project column (board automation)
   - Labels (`zpm`, `lsp`, `docs`, etc.)
2. **Reference issues in commits/PRs** with keywords:
   - `Fixes #123` (auto-close on merge)
   - `Closes #123`, `Resolves #123`
   - `Refs #123` for partial progress
3. **Pull Requests** must list the issue IDs in the description (`## Linked Issues: Fixes #123`) to keep the board in sync.
4. **Milestone burndown**: before each release phase (alpha/beta/rc/stable), ensure all blocking issues in the milestone are moved to `Done` or explicitly deferred with comments.

## 5. Migration plan

- ✅ `README.md`, `docs/RELEASE_PROCESS.md`, `rust_core/README.md`, `core/native/cpp/README.md` now mention latest work — create issues for remaining TODOs listed there.
- ⚠️ Legacy todo files (`WARNINGS_SUMMARY.md`, `TEAM_FEEDBACK_ACTION_PLAN.md`) still contain actionable items; convert each bullet into an issue referencing the tables above.
- 📣 Announce the new workflow in `#vi-lab` Slack channel with link to this document to ensure every commit ties back to a public issue.

---

Обновявайте този документ при всяка промяна на борда, milestone датите или ключови инициативи, за да остане синхронизиран с публичния прогрес.

