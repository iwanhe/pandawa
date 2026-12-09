# Claude Code Operating Model for PANDAWA

## Configuration layers

| Mechanism | Use in PANDAWA | Do not use it for |
|---|---|---|
| Root `CLAUDE.md` | Stable repository-wide constraints and engineering principles | Large reference manuals or task-specific instructions |
| `.claude/agents/*.md` | Specialized architecture, Oracle, QA and security reviews | Granting privileged production access |
| Skills under `skills/` | Reusable domain playbooks and supporting references | Duplicating all repository standards |
| Hooks | Deterministic checks and guardrails after they are tested | Replacing authorization, human approval or CI |
| MCP | Narrowly scoped access to external tools and systems | Broad, always-on credentials |
| CI | Repeatable validation and release gates | Unreviewed autonomous deployment |

## Suggested working sequence

1. Start with repository context and task outcome.
2. Ask the architect agent for cross-domain changes.
3. Load the relevant existing PANDAWA skill(s).
4. Implement on a feature branch.
5. Ask QA and security agents for independent reviews.
6. Run deterministic local checks and CI.
7. Submit a PR with acceptance evidence and rollback notes.

## Tool permissions

- Begin with read-only repository and documentation access.
- Allow local edits only within the task scope.
- Use branch-scoped repository writes; no direct writes to `main`.
- Keep database and cloud credentials out of project settings and source files.
- Do not grant production database, deployment, secrets, or destructive-operation permissions to a general-purpose coding agent.
- Require an authorized human to approve privileged operations.

## MCP integration checklist

Before adding an MCP server, document:
- Business purpose and data classification.
- Server/package provenance and version pinning.
- Authentication method and minimum scopes.
- Read/write actions exposed.
- Network and environment boundaries.
- Audit/logging behavior.
- Owner, review date and removal procedure.

## Agent output contract

For substantive work, return:
- Summary and affected paths.
- Assumptions and decisions.
- Tests/checks executed and their actual results.
- Security and compatibility notes.
- Risks, open questions and rollback approach.
