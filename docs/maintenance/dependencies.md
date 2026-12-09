# Dependencies

Keep runtime dependencies few: a new package should meet a need that the standard library and existing dependencies do not. Choose maintained packages, explain their purpose and license in the PR, and require CI's vulnerability and license checks to pass. License exceptions need review.

Direct dependencies are pinned in [pyproject.toml](../../pyproject.toml); [uv.lock](../../uv.lock) records the resolved versions and hashes. The build backend declares a minimum for consumers; releases use the locked development version. `make setup` installs runtime dependencies and the `dev` group into `.venv`. Optional fuzz, release and verification tools stay in their own groups.

## Updates

The routine process is **Dependabot PR → review the diff and existing CI results → merge**. [Dependabot's configuration](../../.github/dependabot.yml) defines the update schedule and groups for Python packages and GitHub Actions. Check the lockfile diff as well as direct version changes; updates can introduce new transitive packages.

For a manual direct dependency change, edit `pyproject.toml`, then run:

```sh
make lock
make setup
make validate
```

Commit the manifest and lockfile changes together. For a transitive-only update, use `uv lock --upgrade-package PACKAGE`, then `make setup` and `make validate`; a lockfile-only PR is sufficient. A normal `make lock` preserves compatible locked versions rather than upgrading everything.

## uv

Local uv must satisfy `[tool.uv].required-version`. CI installs the exact version pinned in `audit-tools` and recorded in `uv.lock`; that group also makes uv visible to security scans without installing it into the development environment. uv enforces compatibility, and `make lock-check` checks the lockfile.

Update the CI uv pin like any other dependency. The SHA-pinned `setup-uv` action supplies archive checksums; if it does not yet support the new uv release, update the action or defer the uv update. The minimum supported version changes only when compatibility or security requires it, not with every CI pin update.

## Scanning

The [OSV workflow](../../.github/workflows/osv-scanner.yml) checks the committed lockfile for vulnerabilities and allowed licenses on PRs, pushes to `main`, and weekly. A finding or scanner error fails the check. The [release workflow](../../.github/workflows/release.yml) repeats the scans and also scans fresh wheel and source-distribution installations before publication. [SECURITY.md](../../SECURITY.md#dependency-and-code-scanning-findings) covers remediation and suppressions.

Local scanning is optional: install the workflow's OSV-Scanner version and run `make -k scan-vulnerabilities scan-licenses`.

The license allowlist is `OSV_LICENSES` in the [Makefile](../../Makefile), with matching lists in both scan workflows; change them together. [osv-scanner.toml](../../osv-scanner.toml) records version-specific third-party license corrections and the development-only Docutils exception. Recheck their evidence when affected packages change. The first-party correction follows this checkout and is checked by `make license-check`. License corrections and exceptions never suppress vulnerabilities.

See [CI](ci.md) for workflow maintenance and [upstream updates](upstream-updates.md) for vendored BadgeApp material.
