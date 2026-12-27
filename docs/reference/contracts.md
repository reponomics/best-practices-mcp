# Contracts

The `bestpractices-mcp` executable serves MCP over stdio. `--help` and `--version` print information and exit.

The server publishes input and output JSON Schemas in `tools/list`, tested against `tests/fixtures/contracts/schemas.json`.

## Common conventions

- Names use snake_case.
- Types are strict. A string is not accepted where a number is expected. [Schema compatibility](schema-compatibility.md#declared-schemas-and-accepted-input) describes the exceptions.
- An unknown argument is rejected.
- Every result is a JSON object with a `schema_version`. The value belongs to one tool and increases when that tool's result changes incompatibly. It is 2 for `get_criteria`, `validate_draft` and `prepare_update_url`, and 1 for the others.
- A result is returned as structured content and as the same JSON in text.
- A field that can be absent is present with the value `null`.
- Text from BadgeApp is returned unchanged.

## Shared objects

| Object | Fields |
| --- | --- |
| `project` | `project_id`, `name`, `repo_url`, `homepage_url` |
| `observation` | `project_id`, `source_url`, `fetched_at`, and the `attribution` and `license` that the project record states |
| `catalog` | `revision`, `source_url`, `generated_at`, `format_version` |
| `identity` | `association` (`storage_key`, `document_provenance` or `explicit_target`), `id_check` (`matched` or `absent`), `repo_check` (`matched`, `absent` or `not_checked`) |
| `draft_source` | `kind` (`explicit` or `stored`), `location` |

For validation without a project ID, the result has `project_id: null`, `association: "unassociated"`, and `repo_check: "not_checked"`. `id_check` is `"absent"` without an embedded ID, otherwise `"not_checked"`. An embedded ID must be a positive integer; it does not select a project.

## Drafts

A draft is a flat JSON object:

- `<criterion_id>_status`: `Met`, `Unmet`, `N/A` or `?`.
- `<criterion_id>_justification`: text.
- Project metadata: `name`, `description`, `license`, `implementation_languages`.
- Optional provenance: `id`, `repo_url`.

One draft holds answers across all levels. Stored drafts are [MCP-managed local files](architecture.md#draft-store) selected by project ID; explicit documents bypass them. Unknown fields are retained and reported in `issues`. In `changes`, a `null` value removes a field.

When a call selects a project, any document `id` must match. Proposal generation also checks repository provenance against the public project record. An embedded ID alone does not select a project.

## Tools

An argument with `?` is optional. Every result also has `schema_version`. Each project-specific call selects its own project ID.

### `get_criteria`

**Arguments:** `level?`, `criterion_ids?`, `category?`, `detail?`.

**Result fields:** `level`, `detail`, `levels`, `criteria`, `catalog`.

No arguments lists the six badge levels; a level returns an index of IDs, categories and requirement words. `criterion_ids` or `detail: "full"` returns full records. `category`, `criterion_ids` and `detail` require a level; `category` and `criterion_ids` are mutually exclusive. Results follow the pinned BadgeApp form order, including requests with `criterion_ids`. Categories appear once, at their first criterion. Criteria text is English.

### `find_project`

**Arguments:** `query`, `page?`.

**Result fields:** `query`, `query_kind`, `page`, `candidates`, `next_page`, `pagination_complete`, `observation`.

Searches by project ID, repository/homepage URL, or text. `query_kind` is `id`, `url` or `text`. Each candidate has a `project` and a `match_basis`. The tool returns candidates and does not choose one.

### `get_project_status`

**Arguments:** `project_id`.

**Result fields:** `project`, `badge_level`, `levels`, `updated_at`, `observation`.

Returns badge level, percentages, achievement dates and last update. Each entry of `levels` has `level`, `percentage`, `achieved_at` and `lost_at`.

### `get_project_answers`

**Arguments:** `project_id`, `level`, `criterion_ids?`, `statuses?`, `include_justifications?`.

**Result fields:** `project`, `level`, `answers`, `statuses_not_retrieved`, `level_criterion_count`, `observation`, `catalog`.

Returns saved statuses and justifications for a level. `answers` is in the draft format. `statuses` and `criterion_ids` narrow the result and can be combined. `statuses_not_retrieved` lists criteria whose status the response lacked. `answers` and `statuses_not_retrieved` follow the same edit-form order as `get_criteria`.

### `get_project_badge_svg`

**Arguments:** `project_id`, `family`.

**Result fields:** `project_id`, `family`, `image_url`, `project_url`, `markdown`, `artifact`, `observation`, `caveats`.

Returns a badge image and README snippet. `family` is `best_practices` or `baseline`. `artifact` has `svg`, `media_type`, `suggested_filename` and `encoded_size_bytes`.

### `build_draft`

**Arguments:** `draft`, `changes?`.

**Result fields:** `draft`, `issues`, `serialized_size_bytes`.

Applies changes to a caller-supplied document. Omit `changes` to inspect the document without modifying it.

### `update_draft`

**Arguments:** `project_id`, `changes`.

**Result fields:** `project_id`, `applied_patch`, `created`, `location`, `issues`, `serialized_size_bytes`, `identity`.

Applies changes to a project's local draft. `created` is true when the first draft is stored.

### `read_draft`

**Arguments:** `project_id`.

**Result fields:** `project_id`, `draft`, `location`, `issues`, `serialized_size_bytes`, `identity`.

Returns a project's local draft.

### `validate_draft`

**Arguments:** `section`, `draft?`, `project_id?` (required when `draft` is omitted).

**Result fields:** `project_id`, `section`, `draft_source`, `identity`, `catalog`, `findings`, `checked_criteria`, `skipped_criteria`, `warnings`.

Pass an explicit document, including `{}`, and a section to validate without registration or a project ID. Without `draft`, a positive `project_id` selects the stored draft. Omitting both is `invalid_arguments`; `draft: null` remains invalid. An optional `project_id: null` is treated as omitted under the common input convention. When a project ID is supplied, the existing ID consistency check still applies. A finding has `level`, `criterion_id`, `field`, `code`, `requirement` and `message`. The codes are `invalid_type`, `invalid_status`, `unknown_field`, `na_not_allowed`, `missing_required_justification` and `missing_required_url`. `skipped_criteria` gives the criteria that were not checked and the reason.

For each answered criterion, validation checks:

- Status is `Met`, `Unmet`, `N/A` or `?`.
- The criterion permits `N/A` when used.
- Required justification is a string of at least five characters.
- A required URL occurs in the justification and matches BadgeApp's case-sensitive URL-presence pattern `https?://[^/. ]+\.[^ ]`.

Both justification checks reject text beginning with `// ` (two slashes and a space) and use the supplied text without trimming whitespace. BadgeApp trims proposed justifications when filling the edit form; see [transfer rules](transfer-rules.md#what-goes-into-a-url).

### `prepare_update_url`

**Arguments:** `project_id`, `section`, `draft?`, `overrides?`.

**Result fields:** `project_id`, `section`, `catalog`, `draft_source`, `observation`, `identity`, `warnings`, `outcome`, `no_artifact_reason`, `transfer`, `overrides`, `effective_overrides`, `artifact`.

Builds an English BadgeApp edit URL after verifying the target with a public project read. It encodes every valid supplied field for the selected section. Use a badge level or `choose_section` to select the level in BadgeApp.

BadgeApp normally applies proposals to unanswered fields. `overrides` requests replacement of all or named fields. A proposed `?` cannot reset a saved answer and produces a warning.

`outcome` is `complete`, `partial`, `no_transferable_changes` or `no_supplied_transferable_answers`. Each row of `transfer` has `field`, `disposition`, `reason`, `override`, `applicable_levels` and `restrictions`. `artifact` has `url` and `encoded_size_bytes`, or is `null` with a `no_artifact_reason`. [Transfer rules](transfer-rules.md) explains the dispositions.

## Resources

Every resource is a Markdown document with the media type `text/markdown`. The resources hold the same data as the tools.

| URI | Content | Listed |
| --- | --- | --- |
| `criteria://levels` | The six levels with their criterion counts and categories | Yes |
| `criteria://{level}` | Every criterion of one level: its requirement word and description | Yes |
| `criteria://{level}/{category}` | The criteria of one category in full | Yes |
| `criteria://{level}/{criterion_id}` | One criterion in full | No. It is a template. |
| `project://{project_id}/{level}` | Each criterion of a level beside the status and justification that the project has saved | It is a template. It is also listed for a project that has a stored draft. |
| `project://{project_id}/{level}/{category}` | The same for one category | No. It is a template. |

- `{level}` is one of the six level names.
- `{category}` is the category name in lower case with each space replaced by a hyphen. "Change Control" becomes `change-control`.
- A listed resource appears in `resources/list`. A template appears in `resources/templates/list`, and a client reads it by building the URI.
- When `update_draft` stores the first draft of a project, the server adds that project's level documents to the list and announces that the list changed.
- A `project://` resource reads the project record from BadgeApp. The criteria resources use no network.
- The criteria and project documents present categories and criteria in the order of BadgeApp's edit form.
- In a document, upstream HTML is converted to Markdown. The tools return the upstream text unchanged.

A failed read is an MCP error with a message that states the problem and the allowed values. It does not use the result form of the next section.

## Errors

A failure is a tool result with `isError` set. Its content is `{schema_version: 1, error}`, and `error` has `code`, `message`, `details`, `recovery` and `retry_after_seconds`.

| Code | Meaning |
| --- | --- |
| `invalid_arguments` | An argument is missing, unknown or of the wrong form. `details.issues` names each argument and, where the values are few, lists them. It does not repeat the value that was sent. |
| `invalid_level`, `invalid_criterion`, `invalid_category`, `invalid_query`, `invalid_override`, `invalid_field` | A value is well formed but not acceptable, such as a criterion that the level does not define. For `invalid_criterion`, `details.other_levels` gives the levels that do define each refused name. |
| `invalid_document`, `document_too_large` | A draft is not a valid document, or exceeds a limit |
| `draft_not_found`, `draft_read_failed`, `draft_write_failed` | The stored draft is absent, or the store could not read or write it |
| `project_not_found` | BadgeApp has no project with that ID |
| `project_mismatch`, `project_identity_unresolved` | The identity in a draft, or in the record that BadgeApp returned, does not match the project of the call, or cannot be compared |
| `upstream_unavailable`, `upstream_invalid_response` | BadgeApp did not answer within the retry policy, or its answer was not in the expected form or exceeded the size limit |
| `rate_limited` | BadgeApp asked the server to wait. `retry_after_seconds` says how long. |
| `response_too_large` | The selected answers or the tool result exceed a size limit. Narrow the request. |
| `internal_error` | An unexpected failure |

An unknown tool name or a malformed request is an MCP protocol error and does not use this form.

## Limits

The values are constants in `documents.py` and `http.py`.

| Limit | Value |
| --- | --- |
| A draft or other JSON document | 1 MiB, and 64 levels of nesting |
| A tool result | 16 MiB |
| A JSON response from BadgeApp | 8 MiB |
| A badge image | 1 MiB |
| Requests to BadgeApp | One per second |
| Attempts for one read | 3, with 10 seconds for each attempt and 30 seconds in total |
| Statuses that are retried | 429, 502, 503, 504 |
