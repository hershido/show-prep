# Show Prep

An agent skill for live audio engineers. Start with a rider, a stage plot or an existing session. Review patching, splits, groups and surface layout before requesting an export.

## Install

Use a machine with Git, Node.js and access to this private repository. Authenticate Git for GitHub first. Run this command on the machine that runs the agent.

```sh
npx skills add hershido/show-prep --skill show-prep -g -a codex claude-code -y
```

For just one agent, keep only its name after `-a`. Omit `-y` to review the installation interactively. Open a new session and invoke `$show-prep` in Codex or `/show-prep` in Claude Code.

Try “Prepare a mixer preview from the attached rider. Ask about ambiguous splits and stop before export.”

## What is included

Workflow guidance, interviews, routing checks and transfer helpers. Python 3.10+ runs the bundled scripts. The agent can research an unfamiliar desk. Native file support depends on the desk, firmware and available tools. Installation does not install vendor software or connect to live hardware.

## Optional knowledge

The [technical library](https://github.com/hershido/show-prep-knowledge) is a separate private repository. With read access and authenticated GitHub CLI, run `python3 scripts/catalog.py enable` from the installed skill directory to refresh observations on lookup. This downloads data only. Review executable adapters before installing them. See [library setup](skills/show-prep/references/knowledge.md).

Keep artist profiles, project files, editor binaries, credentials and templates outside this repository.

## Development

Run `python3 -B skills/show-prep/scripts/selftest.py` from the repository root. Tests cover generic planning logic. Validate native exports separately.
