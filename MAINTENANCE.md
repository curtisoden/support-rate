# Maintaining this private library

During extraction, the committed library directory in `curtisoden/Synthetic-Truth`
is the authoritative source. `PROVENANCE.json` identifies the snapshot and its
file mappings. Change that source, test it, commit it, then prepare an opt-in
maintenance export. Review the destination diff against its current head and
apply it as a new commit without rewriting history. Reconcile direct standalone
edits before exporting again. Source ownership transfers need an explicit record.

`ci/check_package.py` verifies mapped input bytes, builds wheel/sdist distributions,
rebuilds the sdist and compares every wheel member. A fresh environment installs
the exact package/dependency wheels and pinned pytest tools offline. Tests disable
the source `pythonpath`. `package-check.json` records observed distributions,
hashes and installed test output. Model/study calls are outside these checks.

Use Python 3.12. Download all tools in `ci/requirements-ci.txt` as wheels, then
install those tools in the build environment. For a library with dependencies,
check out `DEPENDENCY_SOURCES.json`'s source repository at its exact commit into
`../dependency-source`. Run:

```sh
python ci/check_package.py --package . --dependency-source ../dependency-source --tools-wheelhouse ../tool-wheels --output ../package-check
```

The output directory must be new. The build/check steps use no network access.
Dependency sources are hash-checked before building their exact versions.
Framework Actions requires `ST_SOURCE_READ_TOKEN` with read-only Contents access
to the private authoritative source repository. The five dependency-free jobs
use their default repository-scoped token. The workflow fails explicitly when
required source access is absent. No credential value belongs in source or logs.

Before a release, require successful package CI, reviewed provenance and exact
consumer dependency pins. Record the source commit, destination commit, version,
input mappings and distribution hashes in a new release journal; preserve the
initial export registry. New behavior needs a version increase; maintenance-only
CI/docs changes do not imply a runtime API release. Never move an existing version
tag or overwrite a published distribution. Tagging, private release assets and
public package-index publication are separate explicit operations. A later study
instrument selects tested releases, records all component identity and completes
its qualification/lock/execution prerequisites. BioASQ study refactoring remains
deferred.
