# ADR 0007: Validate documents without project identity

Status: Accepted.

## Context

Validating supplied answers needs the criteria and document, not a BadgeApp project ID. Requiring an ID forces callers preparing unregistered projects to invent one.

## Decision

Accept an explicit `draft` and `section` without `project_id`. Return `project_id: null` and an `unassociated` identity. An embedded ID does not select a project; a supplied project ID retains the existing consistency check.

MCP-managed local files and website proposals still require a project ID. Unregistered drafts remain caller-managed documents.

## Consequences

Callers can validate before registration without provisional-ID mappings. Existing calls retain their behavior; clients using the new path must handle an unassociated result.
