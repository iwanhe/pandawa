# PANDAWA Repository Baseline Audit

**Audit snapshot:** 9 December 2026  
**Repository:** `iwanhe/pandawa`  
**Branch reviewed:** `main`  
**Head reviewed:** `068a6f44b9db795f1864c4bb8de64d36a3b47939`

## 1. Repository facts

| Item | Observed value |
|---|---|
| Visibility | Public |
| Default branch | `main` |
| License declared by GitHub | MIT |
| Stars / forks | 2 / 1 |
| Open issues | 0 |
| Git tree entries | 5,260 (recursive tree response, not file count) |
| Last push reported by repository API | 12 Nov 2026 |
| Latest commit message | Accessibility improvements; axe-core reported 0 violations |
| Branches returned | `main`, `docs/readme-sync-2026-10` |

Popularity metrics are a snapshot and are not a quality or production-readiness score.

## 2. Existing capabilities confirmed in repository

- Oracle EBS R12.2 customizations, scripts and documentation across AP, FA, GL, INV, OPM, PO, OPC, SLA and E-Business Tax.
- Oracle APEX applications and exports including FRITS, P-Track/PERMADI and Incident Tracking.
- A React/Vite portal with Oracle ORDS and PL/SQL backend.
- ADT-based APEX/EBS deployment standards and FNDLOAD documentation.
- Oracle development standards, naming conventions, implementation methodology and upstream change-management policy.
- Claude skill assets for ADT, APEX, APEX QA, REST/ORDS, APEX security, SQLcl, Oracle DB and general engineering/business functions.
- APEX Component Modifier directory with a skill entry point, patterns, templates, tools and an evals directory.
- Community health files under `.github/` (security policy, contribution guidance, issue templates, PR template and code of conduct).

## 3. Structural findings

| Finding | Evidence from main | Implication |
|---|---|---|
| Claude Code project-level entry point absent | Root `CLAUDE.md` returned 404 | Add one canonical instruction file |
| Active `.claude/` configuration absent at root | Root `.claude/` returned 404 | Add reviewed agents incrementally |
| No workflow directory found | `.github/workflows/` returned 404; recursive tree has no workflow paths | Establish repository-level validation CI |
| Skills have mixed packaging | `.skill`, ZIP archives and directories coexist | Registry and provenance are needed before consolidation |
| Historical backups coexist with active skills | `skills/_backup_*` | Explicitly mark snapshots as non-active |
| Existing standards overlap with skill guidance | Root standards plus skill bundles | Define precedence and avoid contradictory rules |
| Third-party license obligations vary | Root MIT does not automatically relicense all bundled third-party skills | Record per-skill provenance and license before reuse |

## 4. Risks and cautions

1. Do not mass-convert binary `.skill` or ZIP assets without understanding their format and consumers.
2. Do not delete backups until active references and reproducibility are verified.
3. Do not assume every skill is current for the target APEX, ORDS, SQLcl or Database version.
4. Do not run Oracle database or deployment tools from an agent without environment allowlisting and human approval.
5. The root MIT license applies to the repository's own material subject to its terms; third-party assets retain their applicable licenses and notices.
6. The latest commit metadata shows Claude Opus 5.5 as a co-author in commit text. That is evidence of prior Claude-assisted work, not proof that the current repository is configured for Claude Code.

## 5. Audit confidence and remaining work

**Verified:** repository metadata, default branch, recent commit list, recursive tree, README, absence of root `CLAUDE.md`, absence of root `.claude/`, and absence of `.github/workflows/` in the inspected tree.

**Not yet audited:** every individual skill body, ZIP archive contents, dependency security, full CI behavior, runtime compatibility of Oracle scripts, and production deployment controls. These require focused review and executable tests.

## 6. Baseline decision

Keep the existing Oracle and general skill library intact. Add governance, Claude Code agent definitions, a skill registry, evaluation conventions and staged CI on an isolated branch. Promote only after review and validation.
