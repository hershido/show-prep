# Show Prep

An agent skill for live audio engineers. Start with a rider, a stage plot or an existing session. Review patching, splits, groups and surface layout before requesting an export.

## Install

Install Git and Node.js on the machine that runs the agent. The public skill requires no GitHub account or access token. Run this command there.

```sh
npx skills add hershido/show-prep --skill show-prep -g -a codex claude-code
```

For just one agent, keep only its name after `-a`. Open a new session and invoke `$show-prep` in Codex or `/show-prep` in Claude Code.

Try “Prepare a mixer preview from the attached rider. Ask about ambiguous splits and stop before export.”

## What is included

Workflow guidance, interviews, routing checks and transfer helpers. Python 3.10+ runs the bundled scripts. The agent can research an unfamiliar desk. Native file support depends on the desk, firmware and available tools. Installation does not install vendor software or connect to live hardware.

## Optional knowledge

The [technical library](https://github.com/hershido/show-prep-knowledge) is a separate private repository. Catalog lookup is optional and disabled by default. For online access, set `SHOW_PREP_CATALOG=github` in the agent environment with authenticated GitHub CLI access. For offline use, set it to the absolute path of a verified catalog file. Both modes require the exact SHA-256 pinned in this release. The previous enable flag is ignored. See [library setup](skills/show-prep/references/knowledge.md).

Keep artist profiles, project files, editor binaries, credentials and templates outside this repository.

## Development

Run `python3 -B skills/show-prep/scripts/selftest.py` from the repository root. Tests cover generic planning logic. Validate native exports separately.
