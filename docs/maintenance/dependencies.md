# Dependencies

This document states the policy for third-party packages and describes how the project adds, updates and scans them. GitHub Actions are covered in [CI](ci.md). The BadgeApp material that the repository vendors is covered in [upstream updates](upstream-updates.md).

## Policy

- The server keeps its runtime dependencies few. A new runtime dependency needs a purpose that the standard library and the existing dependencies do not meet.
- A dependency must have an upstream project that publishes releases and fixes security problems.
- The license of a dependency must be on the project's license allowlist. The allowlist holds licenses that are compatible with distributing this project under MIT.
- A dependency must have no known vulnerability when it is added. The scan in CI enforces this.
- Every runtime and development dependency is pinned to an exact version in `pyproject.toml`. `uv.lock` records every package that the pins resolve to, with hashes. The build backend is declared as a minimum version, and a release is built with the pinned version of the `dev` group.

## Groups

`pyproject.toml` is the source of truth for names and versions.

| Group | Purpose |
| --- | --- |
| `[project].dependencies` | The packages that a user installs with the server |
| `dev` | Tests, lint, type checks, build and packaging checks |
| `fuzz` | Atheris, for the [fuzz targets](../testing/fuzzing.md). It installs only on Linux. |
| `audit-tools` | The exact uv version used by CI and recorded in the lockfile for security scanning. |
| `release-tools` | The tool that produces the release SBOMs |
| `verification-tools` | The tool that verifies PyPI attestations |

`make setup` installs the runtime dependencies and the `dev` group into `.venv`. The other groups are installed only by the commands and workflows that need them.

## Adding or changing a dependency

1. Check the package against the policy above. Read its license file if the registry metadata is missing or unclear.
2. Edit `pyproject.toml` with an exact version.
3. Run `make lock`, then `make setup`, then `make validate`.
4. Commit `pyproject.toml` and `uv.lock` together. State the purpose of the dependency and its license in the pull request.

The reviewer reads the lockfile diff. A change can add packages that the pull request does not name.

## Upgrading uv

`[tool.uv].required-version` specifies the minimum supported uv version. It lets contributors and Dependabot use a compatible executable independently of the exact CI version. The `audit-tools` group pins CI's uv version; `uv.lock` records it for scanning. CI installs that exact version through `setup-uv` with `version-file: uv.lock` and `require-checksums: true`.

The SHA-pinned `setup-uv` action supplies archive checksums for Linux, macOS and Windows. The workflows do not maintain separate copies. Before adopting a newer uv version, confirm that the selected action release includes its checksums for all three CI platforms; update the action to a released, SHA-pinned version or wait until it does. Updating the action alone does not change the locked uv version.

1. Update the exact uv pin in `audit-tools` in `pyproject.toml` and install that executable locally.
2. Run `make lock`, `make setup`, and `make validate`. `make tooling-check` verifies that the audit pin matches the lockfile and satisfies the minimum supported version.
3. Review the lockfile for unrelated upgrades and commit the manifest and lockfile together. Require the platform matrix and dependency scans to pass before merging.

Raise `required-version` only when the project needs a newer uv feature, and validate that minimum separately. It does not need to change for each CI uv upgrade.

## Updates

Dependabot opens pull requests for new versions each week, for the Python packages and for the GitHub Actions. `.github/dependabot.yml` holds the configuration. It groups minor and patch updates of Python packages into one pull request and opens a separate pull request for each major update. It groups the updates of actions into one pull request. It also opens a pull request when a security advisory affects a dependency.

Each update goes through the same checks as any other change.

## Scanning

The OSV dependency scan workflow runs on every pull request, on every push to `main`, and once a week. It runs two scans against `uv.lock`:

- A vulnerability scan against the OSV database.
- A license check against the allowlist.

The scans read the exact versions in the lockfile and resolve nothing else. A finding or a scanner error fails the job, and a pull request cannot merge while the job fails.

The release workflow repeats both scans. It also scans the packages that a fresh installation of the wheel and of the source distribution resolves. A finding or a scanner error stops the publication.

The weekly run can report a vulnerability in a dependency that the project already uses. [SECURITY.md](../../SECURITY.md#dependency-and-code-scanning-findings) states how quickly the project fixes a finding of each severity and how a finding may be suppressed.

To run the scans locally, install OSV-Scanner at the version that the workflow uses and run `make -k scan-vulnerabilities scan-licenses`.

## License allowlist

The allowlist is the `OSV_LICENSES` value in the `Makefile`. The OSV workflow and the release workflow each carry a copy of the same list. Change all three together.

Registry metadata is sometimes missing or does not use a standard license identifier. `osv-scanner.toml` holds a correction for each such package. A correction applies to one exact version and records the evidence for the license. When Dependabot updates the package, the correction no longer applies and the license must be checked again.

`osv-scanner.toml` also holds one exception, for Docutils. It is a development-only dependency of Twine and is not distributed with the server.

Corrections and exceptions affect only the license check. They never hide a vulnerability finding.

The maintainers reassess the allowlist and the corrections from time to time, and when the set of dependencies changes substantially. A license can stay on the allowlist while no current package uses it.
