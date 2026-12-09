# ADR 0006: Simplify dependency maintenance

Status: Accepted. Date: 2026-12-08. Supersedes the uv version-selection and validation decisions in [ADR 0002](0002-development-toolchain.md).

## Context

Requiring the same exact uv executable everywhere blocked Dependabot's older compatible version. Custom version checks and repeated upgrade instructions added maintenance disproportionate to this small MCP server.

## Considered options

- Keep the exact executable requirement and custom checks: preserves the Dependabot blockage and maintenance burden.
- Replace the dependency toolchain: introduces migration work without addressing a demonstrated need.
- Separate executable compatibility from CI reproducibility and rely on existing tools.

## Decision

We chose the third option. Local and Dependabot uv executables may satisfy a minimum requirement; CI uses the exact version in the lockfile. We removed the custom uv inventory validator and manual archive checksums in favor of uv's validation and the setup action's bundled checksums. Routine updates use the existing CI checks.

This reduces maintenance while retaining exact dependency resolution and security scanning. Different compatible uv executables may produce lockfile changes, which remain subject to review. The current operating procedure is documented in the [dependency guide](../maintenance/dependencies.md).
