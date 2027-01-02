# PANDAWA Risk-Based Skill and Execution Authorization

**Status:** Mandatory engineering policy; runtime enforcement is partial and must not be overstated.  
**Applies to:** Claude Code, specialist agents, skills, hooks, MCP servers, CI/CD and human-assisted workflows.

## 1. Core rule

A skill's presence in the repository or registry is not authorization to execute it. Risk metadata routes review and approval; it does not grant permissions. The executing host, operating-system account, database role, cloud IAM policy and tool permissions remain the actual enforcement boundaries.

Until a runtime policy adapter is implemented and tested, this document is an explicit operating rule and review gate, not a technical sandbox or access-control boundary.

## 2. Risk tiers

| Tier | Scope | Default |
|---|---|---|
| R1 — Advisory/local | Documentation, local analysis, isolated code suggestions with no sensitive data | Read and draft locally; tests may run in disposable workspace |
| R2 — Domain expert validation | Finance, HR, legal, regulated, personal-data or business-control logic | Draft and test only with synthetic/sanitized data; named domain owner validates business correctness |
| R3 — Security-sensitive / external integration | Shell hooks, MCP, network, filesystem writes, browser automation, cloud APIs, external services, credentials or personal-data transformations | Disabled by default; require reviewed source, explicit tool allowlist, sandbox, least privilege and per-task approval |
| R4 — Privileged / production | Production Oracle/EBS/ERP writes, DDL/DML, grants, imports, deployments, secrets/identity administration, financial/inventory postings | Deny production write by default; read-only discovery only. Any exception requires named human approval, approved runbook, prechecks, backup/rollback and monitored execution by an authorized operator |

## 3. Mandatory controls

1. **Before execution:** identify skill ID/path, risk tier, exact command/tool, data classification, target environment and side effects.
2. **R3:** inspect the exact hook/script/MCP source and dependency lock; pin version/hash; use synthetic data and isolated workspace; deny unlisted network destinations and filesystem paths.
3. **R4:** AI agents must not hold production credentials or execute production write operations. Human operators use their own approved access and change process after reviewing the plan.
4. **Approval:** approval is scoped to one operation, target and time window; it is not blanket approval for later actions.
5. **Secrets:** never place credentials, tokens, wallets, production data or personal data in prompts, logs, fixtures, PRs or agent-readable files.
6. **Evidence:** record the decision, reviewer, approved scope, command/tool, target environment, test result and rollback reference without recording secret values.
7. **Failure:** deny on missing/ambiguous risk metadata, unknown tool, unverified source, missing approval or inability to establish target environment.

## 4. Skill registry gate

- All existing registry entries remain `retain-pending-review`.
- `promotion_eligible` must remain `false` until semantic, provenance, license, source-security, dependency, compatibility, runtime/evaluation and human-review gates are complete.
- R3/R4 skills cannot be promoted based only on documentation review or CI schema validation.
- Archive contents are untrusted inputs; inspect non-executingly and preserve original bytes.

## 5. Platform-specific rules

### Oracle EBS / Oracle Database / APEX / ORDS
- No agent production DDL/DML, grants, FNDLOAD/WFLOAD, APEX import, concurrent request submission or interface posting.
- Use supported APIs and open interfaces; prohibit direct base-table DML unless an approved exception explicitly requires it.
- Use non-production environments and synthetic data for tests.
- Human owner validates MOAC, responsibility, authorization, transaction, reconciliation and rollback.

### GitHub and CI/CD
- Default GitHub permission is read-only.
- Branch-scoped write is allowed only for a task explicitly approved by the user.
- No repository administration, secret retrieval, auto-merge or production deployment.
- PRs remain Draft until tests, evidence and human review are complete.

### MCP, hooks and external tools
- No unreviewed MCP server or hook installation.
- Pin exact source revision and package integrity; inspect commands, permissions, environment variables, network destinations and file writes.
- Do not rely on prompt instructions as the only protection against a tool with broad OS or account permissions.

## 6. Current enforcement status

| Control | Status |
|---|---|
| Registry promotion remains disabled | CI-enforced |
| Registry risk/lifecycle values validated | CI-enforced |
| Archive metadata and bounded CRC audit | CI-enforced by audit script |
| PR review and merge approval | GitHub workflow / human gate |
| Agent tool allowlisting at runtime | Not yet implemented |
| OS-level sandbox and network egress policy | Environment-dependent; not implemented by this repository |
| Production Oracle/EBS write prevention | Policy and agent instructions; actual DB/IAM controls must enforce |
| Automatic R3/R4 runtime interception | Not yet implemented |

A future runtime adapter must fail closed, emit audit evidence and have negative tests proving blocked actions cannot execute. Do not mark runtime enforcement complete until those tests pass in the actual host integration.
