# External Benchmark — Claude and AI Engineering

**Reviewed:** 9 December 2026

External repositories are reference implementations, not dependencies to copy wholesale. Re-check upstream licenses, versions, security posture and compatibility at adoption time.

## Selected references

| Repository | What to learn | PANDAWA decision |
|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | Agent Skills packaging conventions and examples | Benchmark format and documentation; verify license per asset |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) | Claude Code plugins, skill/agent/hook patterns | Use official patterns for Claude-specific integration |
| [mattpocock/skills](https://github.com/mattpocock/skills) | Engineering skills and practical workflows | Selectively benchmark workflow quality |
| [obra/superpowers](https://github.com/obra/superpowers) | Structured problem-solving and implementation workflow | Adopt concepts after checking fit with existing PANDAWA change management |
| [github/spec-kit](https://github.com/github/spec-kit) | Specification-driven development | Use as reference for discovery, spec, plan and task artifacts |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Production engineering and code quality practices | Benchmark review and implementation checklists |
| [trailofbits/skills](https://github.com/trailofbits/skills) | Security engineering and verification | Use for threat modeling and security review patterns |
| [microsoft/playwright](https://github.com/microsoft/playwright) | Browser automation and end-to-end testing | Candidate standard for web app E2E where suitable |
| [oracle/skills](https://github.com/oracle/skills) | Source-backed Oracle technology guidance and Claude plugin marketplace | Benchmark Oracle DB/ORDS/SQLcl/OCI guidance; inspect APEX domain maturity before adoption |

## Verified observations and caveats

- GitHub API snapshot from the research pass showed high activity and popularity for `mattpocock/skills`, `obra/superpowers`, `anthropics/skills`, `github/spec-kit`, `addyosmani/agent-skills` and `microsoft/playwright`. Stars are volatile and should not be treated as a rank or quality guarantee.
- `oracle/skills` README documents installable domains and a Claude Code plugin marketplace. At the time of review, the README described `db/` as the active Oracle Database domain, while `apex/` was a future domain root. Do not assume it already replaces PANDAWA's APEX skills.
- Claude Code supports project instructions, skills, subagents, hooks and MCP integration. Choose each mechanism based on its responsibility rather than putting all policy into one prompt.
- Hooks are suitable for deterministic local checks and guardrails; they do not replace tests, review or authorization.
- External assets must not be copied into the MIT-licensed repository without checking their individual licenses and attribution requirements.

## Adoption rules

1. Benchmark behavior and quality, not only star count.
2. Prefer upstream links and pinned versions over copying large bundles.
3. Record source commit/date and license before vendoring.
4. Run representative evals against PANDAWA tasks.
5. Document any local adaptation and keep an update path.
