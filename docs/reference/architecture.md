# Architecture

An MCP host starts the Python server as a local stdio process. The official MCP SDK handles the protocol; the server reads BadgeApp's public API, manages local draft files, and builds proposal URLs. The host opens those URLs for review and saving in BadgeApp.

## Components

| Module | Responsibility |
| --- | --- |
| `server.py`, `__main__.py` | Startup, tool registration and dispatch, server instructions |
| `models.py`, `contracts.py`, `sdk_adapter.py` | Input and result models, published schemas, argument errors, conversion to MCP results |
| `criteria.py`, `data/` | The packaged [criteria catalog](catalog.md) |
| `resources.py` | Markdown resources for criteria and saved project answers |
| `http.py` | HTTP client: fixed routes, pacing, retries and size limits |
| `badgeapp.py`, `badges.py` | Project records, search results and badge images |
| `documents.py`, `drafts.py` | JSON parsing and limits, draft fields, patches |
| `validation.py`, `compatibility.py` | Criterion checks and compatibility warnings |
| `transfer.py`, `proposals.py` | Field reports and proposal URLs |
| `storage.py` | Local draft files |

Domain modules take and return plain Python values. `server.py` and `sdk_adapter.py` convert them to MCP results and enforce result-size limits.

## Data flows

- Criteria tools and resources read the packaged catalog offline.
- Project tools read through the shared HTTP client. Results include the source URL and fetch time; [upstream compatibility](upstream-compatibility.md) lists the routes.
- Draft tools operate on supplied documents or local files. Proposal generation verifies the target with a public project read, then encodes the selected answers and overrides. See [transfer rules](transfer-rules.md).
- Project resources combine saved answers with catalog text. Creating a project's first local draft adds its resources to the resource list.

## Constraints

- Calls select their own project; there is no session-wide selection.
- All BadgeApp requests share one client and rate limiter. URLs supplied in arguments or responses are never fetched.
- Domain failures return structured tool errors; malformed MCP requests return SDK protocol errors. See [contracts](contracts.md#errors).
- Standard output carries MCP messages; diagnostics go to standard error.

## Draft store

MCP-managed drafts are local files at `<data-directory>/projects/<project-id>/.bestpractices.json`. Only `update_draft` creates or writes them; explicit documents bypass these files.

Set `BESTPRACTICES_DATA_DIR` in your host's server configuration to use a different absolute directory (`~` is not expanded):

```json
"env": {"BESTPRACTICES_DATA_DIR": "/absolute/path/to/drafts"}
```

Otherwise the defaults are:

| Platform | Data directory |
| --- | --- |
| macOS | `~/Library/Application Support/bestpractices-mcp` |
| Linux | `$XDG_DATA_HOME/bestpractices-mcp` when XDG is absolute; otherwise `~/.local/share/bestpractices-mcp` |
| Windows | `%LOCALAPPDATA%/bestpractices-mcp` |

Changing the setting does not move existing drafts. Stop server instances before moving the `projects` directory, preserving any drafts already at the destination.

Updates lock the project, check document size, write a temporary file, and atomically replace the draft. The lock covers one process, so separate server processes or external editors can overwrite each other's changes. After an uncertain write result, read the draft before retrying.
