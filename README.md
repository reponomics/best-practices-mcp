# Best Practices MCP

[![OpenSSF Best Practices — project 16754](https://www.bestpractices.dev/projects/16754/badge.svg)](https://www.bestpractices.dev/en/projects/16754/passing) [![OpenSSF Baseline — project 16754](https://www.bestpractices.dev/projects/16754/baseline.svg)](https://www.bestpractices.dev/en/projects/16754/baseline-1) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/reponomics/best-practices-mcp/badge)](https://scorecard.dev/viewer/?uri=github.com/reponomics/best-practices-mcp)

An MCP server that integrates with the Open Source Security Foundation's (OpenSSF) Best Practices application (BadgeApp) website and API. Access the descriptions for every criterion, check any project's assessment, and prepare edit proposals that open in the browser with the form pre-filled for you to review and submit.

Independent software built by Reponomics (not affiliated with OpenSSF).

## Quickstart

### Requirements:

- Python 3.11+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- an MCP host that supports stdio

Add this server to your host's configuration:

<!-- x-release-please-start-version -->
```json
{
  "mcpServers": {
    "bestpractices": {
      "command": "uvx",
      "args": ["--from", "best-practices-mcp==0.8.1", "bestpractices-mcp"]
    }
  }
}
```
<!-- x-release-please-end -->

Reload the host's MCP connections, then try:

> Can you tell me the current progress for reponomics/PolicyChecks?

## Tools

| Tool | Purpose |
| --- | --- |
| `find_project` | Find a project by URL, ID, or name. |
| `get_criteria` | Read badge criteria by level, category, or criterion. |
| `get_project_status` | Check badge levels and completion percentages. |
| `get_project_answers` | Read saved assessment answers. |
| `get_project_badge_svg` | Get badge images and Markdown embeds. |
| `build_draft` | Update a document supplied by the caller. |
| `read_draft` / `update_draft` | Read or update a project's local draft file. |
| `validate_draft` | Check answer formats and required justifications. |
| `prepare_update_url` | Generate a prefilled assessment link. |

Criteria are bundled from a pinned upstream revision; project data is fetched from [bestpractices.dev](https://www.bestpractices.dev). See [tool contracts](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/contracts.md) for arguments and results, or [examples](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/tool-scenarios.md) for common workflows.

### Optional draft storage

Your assistant can manage draft files itself or use the MCP's local draft tools. Set `BESTPRACTICES_DATA_DIR` to an absolute directory to choose where MCP-managed files live; otherwise the platform default is used. See [storage locations](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/architecture.md#draft-store).

## Resources

Resources expose criteria and project assessments as Markdown documents. Your assistant can read them by URI, and compatible hosts let you attach them to a conversation as context.

| Resource | Content |
| --- | --- |
| `criteria://levels` | Badge levels and their categories. |
| `criteria://{level}` | Criteria for one badge level. |
| `criteria://{level}/{category}` | Full criteria for one category. |
| `criteria://{level}/{criterion_id}` | One criterion in full. |
| `project://{project_id}/{level}` | Saved answers alongside the criteria for one level. |
| `project://{project_id}/{level}/{category}` | Saved answers and criteria for one category. |

For example, `criteria://silver/dco` describes the Silver DCO criterion, and `project://16754/passing` shows this project's saved Passing assessment.

## More information

- [Documentation](https://github.com/reponomics/best-practices-mcp/blob/main/docs/README.md)
- [Contributing and development setup](https://github.com/reponomics/best-practices-mcp/blob/main/CONTRIBUTING.md)
- [Verify a release](https://github.com/reponomics/best-practices-mcp/blob/main/docs/release/verification.md)
- [Report a bug or share your experience](https://github.com/reponomics/best-practices-mcp/issues)

## License

[MIT](https://github.com/reponomics/best-practices-mcp/blob/main/LICENSE). Bundled upstream material is covered by [third-party notices](https://github.com/reponomics/best-practices-mcp/blob/main/THIRD_PARTY_NOTICES.md).
