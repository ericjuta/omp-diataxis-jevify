# Install in Oh My Pi

This guide installs `@ericjuta/omp-diataxis-jevify` into Oh My Pi and proves both skills load.
It assumes you have a working `omp` command.

## Install a tagged release

```sh
omp plugin install 'git+https://github.com/ericjuta/omp-diataxis-jevify.git#v0.3.1'
```

Add `--force` to replace an existing installation, including one pinned to a different tag.

## Install a local checkout

Use this when you are editing the plugin and want your changes live:

```sh
omp plugin install /path/to/omp-diataxis-jevify
```

A path install links the directory, so edits apply to new sessions without reinstalling.

## Prove discovery in a fresh process

Start a new session — a running one keeps the skills it started with — and ask for a skill file:

```sh
omp -p --no-session "Use read on skill://omp-diataxis-jevify/SKILL.md and reply with only its name." < /dev/null
```

The reply names `omp-diataxis-jevify`. Repeat with `skill://diataxis/SKILL.md` for the vendored
skill.

## Check the pin

```sh
grep omp-diataxis-jevify ~/.omp/plugins/package.json
```

The line ends with the tag you installed. `~/.omp/plugins/omp-plugins.lock.json` records the
resolved version under `plugins`.

## Use the skills

- Ask for the job ("audit this docs folder against Diátaxis") and the model picks a skill from
  its description.
- Type `/skill:omp-diataxis-jevify` or `/skill:diataxis` to inject one directly.
- Load the helper in an eval cell with
  `%load skill://omp-diataxis-jevify/diataxis_jevify.py`.

If a fresh session cannot see the skill, check `package.json` still carries the `"omp": {}` field;
without it the plugin installs but nothing reports an error.
