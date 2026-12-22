# Specification

For exact arguments, results and limits, see [contracts](contracts.md). [Tool scenarios](tool-scenarios.md) provides examples.

## Tools

| Tool | What it does | Network | Writes |
| --- | --- | --- | --- |
| `get_criteria` | Returns packaged levels, a level's index, or full criterion text | No | No |
| `find_project` | Searches by project ID, repository/homepage URL, or text | Yes | No |
| `get_project_status` | Returns badge level, percentages, achievement dates and last update | Yes | No |
| `get_project_answers` | Returns saved statuses and justifications for a level | Yes | No |
| `get_project_badge_svg` | Returns a badge image and README snippet | Yes | No |
| `build_draft` | Applies changes to a caller-supplied document | No | No |
| `update_draft` | Applies changes to a project's local draft | No | One local file |
| `read_draft` | Returns a project's local draft | No | No |
| `validate_draft` | Checks supplied answers against criterion rules | No | No |
| `prepare_update_url` | Builds a proposal URL | One project read | No |

Project-specific calls take a numeric `project_id`; there is no session-wide selection. Criteria are bundled in English. Proposal links open BadgeApp's English edit forms.

## Resources

Criteria and saved project answers are also available as Markdown resources. [Contracts](contracts.md#resources) lists their URIs. The `guide://repository-file` resource explains BadgeApp's repository-file import procedure.

## Drafts

A draft is a flat JSON object in BadgeApp's `.bestpractices.json` format:

- `<criterion_id>_status`: `Met`, `Unmet`, `N/A` or `?`.
- `<criterion_id>_justification`: text.
- Project metadata: `name`, `description`, `license`, `implementation_languages`.
- Optional provenance: `id`, `repo_url`.

One draft holds answers across all levels. Supply it explicitly or use [MCP-managed local files](architecture.md#draft-store). An explicit document bypasses local storage. Unknown fields are retained and reported.

When a call selects a project, any document `id` must match. Proposal generation also checks repository provenance against the public project record. An embedded ID alone does not select a project.

## Validation

`validate_draft` accepts a section and an explicit document without a project ID, or a project ID to select a local draft. See [contracts](contracts.md#tools) for identity results and input requirements.

For each answered criterion, it checks:

- Status is one of the four allowed values.
- The criterion permits `N/A` when used.
- Required justification has at least five characters and does not begin with `// `.
- Required URLs use `http` or `https`; the URL is not fetched.

## Proposal URLs

`prepare_update_url` encodes every valid supplied field for the selected section. Use a level name, or `choose_section` to select the level in BadgeApp.

BadgeApp normally applies proposals to unanswered fields. `overrides` requests replacement of all or named fields. A proposed `?` cannot reset a saved answer and produces a warning. See [transfer rules](transfer-rules.md) for field and override handling.

## Running the server

`bestpractices-mcp` runs over stdio. `--help` and `--version` print information and exit. See the [quickstart](../../README.md#quickstart) for installation and [draft storage](architecture.md#draft-store) for configuration.
