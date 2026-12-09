# PANDAWA AI-Native Engineering Roadmap

## Outcomes

1. Claude Code can work consistently within PANDAWA repository conventions.
2. Existing Oracle expertise remains first-class while adding high-code delivery capabilities.
3. Skills and agents are discoverable, maintained, license-aware and testable.
4. AI-generated changes pass deterministic tests, independent review and human approval.
5. Delivery evidence is traceable from requirement to release.

## Workstreams

| Workstream | Scope | Priority |
|---|---|---|
| W1 — Governance | CLAUDE.md, contribution rules, risk classification, human gates | P0 |
| W2 — Skill inventory | Registry, provenance, license, duplicate/stale detection | P0 |
| W3 — Claude agents | Architecture, Oracle, QA and security specialists | P0 |
| W4 — Evaluation | Skill evals, fixtures, golden tasks, regression scoring | P0 |
| W5 — Oracle engineering | EBS, APEX, PL/SQL, ORDS, SQLcl, ADT, integration | P0 |
| W6 — High-code | TypeScript/Next.js, NestJS, Java, Python, Rust, PostgreSQL | P1 |
| W7 — SDLC | Spec → design → implementation → tests → review → release | P1 |
| W8 — DevSecOps | CI, secret scanning, dependency review, SBOM, artifact provenance | P1 |
| W9 — Observability | Runbooks, telemetry, release and incident feedback | P2 |

## Phases and acceptance criteria

### R0 — Baseline and safe foundation (current branch)

- [x] Verify current GitHub repository metadata and main head.
- [x] Inspect recursive repository tree and key README/skills paths.
- [x] Add canonical root Claude Code instructions.
- [x] Document baseline and external benchmark decisions.
- [x] Add initial specialist agent definitions.
- [ ] Review branch diff and open a draft PR.
- [ ] Run repository documentation and registry validation.

**Exit:** no existing project assets overwritten; branch changes are reviewable; Claude Code instructions and agents are discoverable.

### R1 — Skills inventory and quality

- Inventory active skill sources and archive snapshots.
- Record name, purpose, path, owner, source URL, source commit/version, license, last reviewed date, target tools, risk level and eval status.
- Detect duplicate skills and conflicting instructions.
- Select a small Oracle and engineering pilot set.
- Add task-based eval fixtures and expected outcomes.

**Exit:** every promoted skill has provenance, license review, owner, version policy and passing evals.

### R2 — Claude Code operating model

- Add role-specific agents and minimal shared instructions.
- Define read-only, local-write, repository-write and privileged-operation boundaries.
- Add safe hooks only after deterministic behavior is tested.
- Document approved MCP integrations and least-privilege scopes.
- Provide team onboarding and troubleshooting.

**Exit:** team can install/configure Claude Code reproducibly without exposing secrets or granting production privileges by default.

### R3 — AI-native SDLC

- Standardize discovery brief, requirements, architecture decision record, technical design, test plan and release checklist.
- Link tasks, commits, tests, reviews and deployment evidence.
- Add independent architecture, quality and security review gates.

**Exit:** a sample Oracle change and a sample high-code change both pass the same traceable SDLC with domain-specific test suites.

### R4 — High-code and integration expansion

- Pilot TypeScript/Next.js + NestJS, Java, Python and Rust as justified by product requirements.
- Standardize API contracts, schema migration, authN/authZ, observability and rollback.
- Keep Oracle integrations explicit through supported APIs, ORDS, OIC or approved integration mechanisms.

**Exit:** at least one end-to-end high-code sample has automated tests, security checks, deployment notes and rollback evidence.

### R5 — Continuous improvement

- Measure eval pass rate, escaped defects, review rework, lead time, deployment failure and skill usage.
- Refresh external benchmarks periodically.
- Deprecate skills with a migration path and retained provenance.

**Exit:** quarterly review process and measurable improvement backlog.

## Risk tiers

| Tier | Examples | Agent permission |
|---|---|---|
| T0 | Read docs, explain code, draft plans | Read-only |
| T1 | Edit local docs, tests, non-production code | Explicit task scope |
| T2 | Repository writes, dependency changes, schema migrations | Branch + tests + review |
| T3 | Production deploy, production data, grants, destructive DDL, secrets | Human approval and approved operational procedure only |

## Measures

- 100% of promoted skills have provenance and license status.
- 100% of production-impacting changes have human approval and rollback notes.
- Every code PR has applicable automated checks.
- Every skill release has eval results.
- Track rework and defect escape rate; do not use raw AI-generated line count as a productivity KPI.
