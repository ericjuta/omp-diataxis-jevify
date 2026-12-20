# Run the tests and cut a release

The suite is standard-library Python and finishes in under a second. This guide runs it, checks
the package, and produces a tagged release.

## Run the suite

```sh
python3 -m unittest discover -s tests -v
```

Requires Python 3.10 or newer; there is nothing to install. CI runs the same command on Python 3.10
and 3.14 on Linux, then compiles the skill modules, installs with `setup.sh` into a scratch
directory, and packs the npm package to check both skills, both licences and the `omp` field are
present.

## Change the vendored files? Do not

`skills/diataxis/` and `vendor/diataxis-agent-skill/` are an unmodified upstream copy. A test
compares the two reference copies byte for byte. Changes belong upstream at
`keithpatton/diataxis-agent-skill`.

## Bump the version

The version appears in four places that a test keeps in step:

1. `package.json` `version`
2. `skills/omp-diataxis-jevify/SKILL.md` front matter `metadata.version`
3. the install pin in `README.md` (the `#vX.Y.Z` in the `omp plugin install` line)
4. the install pin in `docs/how-to/install-in-omp.md`

Also add a `CHANGELOG.md` entry with a `## [X.Y.Z]` heading. `tests/test_omp_plugin.py` fails if
any of the five disagree.

## Commit, tag and push

```sh
git add -A
git commit -m "release: vX.Y.Z"
git tag -a vX.Y.Z -m "vX.Y.Z"
git push origin main
git push origin vX.Y.Z
```

Both the branch and the tag run CI.

## Watch CI and reinstall

```sh
gh run list -L 4 --json databaseId,headBranch,status,conclusion
gh run watch <id> --exit-status
printf 'y\n' | omp plugin install 'git+https://github.com/ericjuta/omp-diataxis-jevify.git#vX.Y.Z' --force
```

Then prove discovery from the installed copy in a fresh process:

```sh
omp -p --no-session "Use read on skill://omp-diataxis-jevify/SKILL.md and reply with only its name." < /dev/null
```

Compare the installed files against the tag if anything looks stale:

```sh
git show vX.Y.Z:skills/omp-diataxis-jevify/SKILL.md | sha256sum
sha256sum ~/.omp/plugins/node_modules/@ericjuta/omp-diataxis-jevify/skills/omp-diataxis-jevify/SKILL.md
```

## Check the packed contents before publishing

```sh
npm pack --pack-destination /tmp
tar -tzf /tmp/ericjuta-omp-diataxis-jevify-*.tgz | head -40
```

The tarball must contain both `skills/*/SKILL.md`, `LICENSE`, both files under `licenses/`, and no
`__pycache__` or symlinks. CI's `package` job asserts the same.
