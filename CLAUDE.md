# PANDAWA — Claude Code Project Guidance

This repository is the engineering source of truth for PANDAWA. Preserve existing project conventions and domain-specific controls.

## Mission

Deliver maintainable, secure, testable enterprise software across:
- Oracle E-Business Suite R12.2, Oracle Database, PL/SQL, Oracle APEX, ORDS, SQLcl, ADT and integrations.
- High-code applications and services (TypeScript/JavaScript, Java, Python, Rust and related platforms).
- Architecture, product discovery, delivery management, QA, security, DevOps and operations.

## Repository-first rules

1. Inspect the relevant repository paths, current standards and recent history before proposing or changing implementation.
2. Treat `oracle-dev-standards-v1.1.md`, `naming-convention-oracle.md`, `apps-implementation-methodology.md`, `Kebijakan_Manajemen_Perubahan_IT_Upstream_Development.md`, and `ci-cd-oracle-apex-ebs/` as existing governance references where applicable.
3. Reuse existing skills under `skills/`. Do not duplicate, rename, delete, or bulk-replace skills without a documented migration plan and review.
4. Treat `skills/_backup_*/` as historical snapshots, not active skill sources.
5. Check the license and provenance of third-party material before copying or redistributing it. Preserve attribution and notices.
6. Do not assume that a skill, script, workflow, or generated artifact is correct merely because it exists.

## Engineering workflow

For non-trivial changes:
1. Clarify outcome, users, constraints, risk, and acceptance criteria.
2. Inspect the affected code, data model, interfaces, standards, and deployment path.
3. Write or update a concise implementation plan before broad edits.
4. Prefer small, reviewable changes. Preserve backward compatibility unless the task explicitly authorizes a breaking change.
5. Add or update tests, static checks, documentation, and operational notes.
6. Run the narrowest relevant checks, then broader checks when practical.
7. Report changed paths, commands run, results, limitations, and residual risks.

## Risk-based execution authorization

- Classify each skill/tool/action as R1–R4 using `ai-engineering/EXECUTION-RISK-POLICY.md` before execution.
- R3 hooks, MCP, network, browser, filesystem-write and cloud integrations are disabled by default until source, dependencies, permissions and destinations are reviewed and task-scoped approval is recorded.
- R4 production Oracle/EBS/ERP writes, DDL/DML, grants, imports, deployments and secrets/identity administration are denied to agents. Use read-only discovery; authorized human operators follow an approved runbook.
- Missing or ambiguous risk metadata, target environment, approval or tool provenance means deny.
- Registry risk labels and this policy are not a runtime sandbox. Never claim runtime enforcement unless the actual host/tool boundary has been implemented and negatively tested.
- Keep production credentials and personal/confidential data out of agent context, logs, fixtures and PRs.

## Oracle-specific safeguards

- Never assume direct writes to Oracle EBS base tables are acceptable. Prefer supported APIs, interfaces, public views and documented extension points.
- For EBS customizations, respect the repository's XTD_/XX_ naming conventions, application context, MOAC, security, transaction boundaries, and change-management controls.
- For APEX, identify target APEX/ORDS/Database versions before using APIs or component properties. Use SQLcl/ADT patterns already established in the repository.
- Treat production database operations, deployments, data migrations, grants, and destructive DDL as high-risk. Require an explicit plan, prechecks, backup/rollback strategy, and human approval.
- Never place credentials, wallets, connection strings with secrets, production data, or personal data in source control, prompts, logs, or test fixtures.

## High-code standards

- Follow KISS, YAGNI, DRY and SOLID pragmatically; optimize for readability and operability.
- Validate input at trust boundaries; enforce authorization server-side; use parameterized queries; handle errors without leaking secrets.
- Define API contracts, migrations, observability, health checks, and rollback behavior.
- Pin and review dependencies. Do not introduce frameworks or services without a clear requirement.

## Claude Code behavior

- Use specialized subagents for independent architecture, Oracle, QA, and security reviews when useful.
- Skills are task-specific playbooks; load only relevant skills instead of flooding context.
- Use hooks for deterministic checks and policy enforcement, not as a substitute for tests or human approval.
- MCP connections and external tools must use least privilege. Never infer that an MCP server is safe because it is available.
- Do not auto-approve deployment, production database changes, destructive actions, secrets access, or external communications.

## Definition of done

A task is not complete until:
- Acceptance criteria are addressed.
- Relevant checks and tests have been run or explicitly marked not run.
- Security, compatibility, migration and rollback implications are documented where relevant.
- Documentation and skill references match the implementation.
- The final report distinguishes verified facts from assumptions and unresolved items.
