# Design decisions

## Prepare changes; leave the final save to the human

The server uses BadgeApp's recommended [proposal interface](../../vendor/badgeapp/docs/automation-proposals.md), allowing users to review and edit answers in the site's form without giving the server credentials. Opening the browser and saving are handled by the user or host. Adding an authenticated save tool would require a new ADR.

## Follow documented procedures, not internal save behavior

The server follows BadgeApp's documented automation interfaces and pinned criteria. It encodes supplied values and requested overrides, including values that match saved answers, rather than reproducing BadgeApp's internal save logic.

[Upstream compatibility](upstream-compatibility.md) identifies the source documents. Differences between documentation and observed behavior are recorded explicitly, as in [ADR 0005](../adr/0005-proposal-intent-and-compatibility-warnings.md).
