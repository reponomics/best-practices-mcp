# Best Practices MCP

[![OpenSSF Best Practices — project 16754](https://www.bestpractices.dev/projects/16754/badge.svg)](https://www.bestpractices.dev/en/projects/16754/passing) [![OpenSSF Baseline — project 16754](https://www.bestpractices.dev/projects/16754/baseline.svg)](https://www.bestpractices.dev/en/projects/16754/baseline-1) [![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/reponomics/best-practices-mcp/badge)](https://scorecard.dev/viewer/?uri=github.com/reponomics/best-practices-mcp)

An MCP server for exploring [OpenSSF Best Practices](https://www.bestpractices.dev/) criteria, checking project progress, and preparing badge assessments. It generates links that prefill the official assessment form for you to review and save.

Independent software maintained by Reponomics; not affiliated with OpenSSF.

## Quickstart

You need Python 3.11+, [uv](https://docs.astral.sh/uv/getting-started/installation/), and an MCP host with local stdio support. Add this server to your host's configuration:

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

> Show the Silver badge progress for https://github.com/reponomics/PolicyChecks and explain the remaining criteria.

No BadgeApp credentials are needed. To apply proposed answers, open the returned link and save the form in your browser.

If your host cannot find `uvx`, use its absolute path. For connection debugging, see the [Inspector guide](https://github.com/reponomics/best-practices-mcp/blob/main/docs/testing/inspector-qa.md).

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

Criteria are bundled from a pinned upstream revision; project data is fetched from BadgeApp. See [tool contracts](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/contracts.md) for arguments and results, or [examples](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/tool-scenarios.md) for common workflows.

### Optional draft storage

Your assistant can manage draft files itself or use the MCP's local draft tools. Set `BESTPRACTICES_DATA_DIR` to an absolute directory to choose where MCP-managed files live; otherwise the platform default is used. See [storage locations and setup](https://github.com/reponomics/best-practices-mcp/blob/main/docs/reference/architecture.md#draft-store).

## More information

- [Documentation](https://github.com/reponomics/best-practices-mcp/blob/main/docs/README.md)
- [Contributing and development setup](https://github.com/reponomics/best-practices-mcp/blob/main/CONTRIBUTING.md)
- [Verify a release](https://github.com/reponomics/best-practices-mcp/blob/main/docs/release/verification.md)
- [Report a bug or share your experience](https://github.com/reponomics/best-practices-mcp/issues)

## License

[MIT](https://github.com/reponomics/best-practices-mcp/blob/main/LICENSE). Bundled upstream material is covered by [third-party notices](https://github.com/reponomics/best-practices-mcp/blob/main/THIRD_PARTY_NOTICES.md).
