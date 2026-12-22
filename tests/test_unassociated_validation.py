"""Validate caller-owned documents without selecting or creating a project."""

import asyncio
import json
import sys
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError as SchemaValidationError
from mcp import Client, StdioServerParameters
from pydantic import ValidationError

from best_practices_mcp.contracts import (
    input_schema,
    output_schema,
    validate_input,
    validate_output,
)
from best_practices_mcp.errors import DomainError
from best_practices_mcp.models import LEVELS
from best_practices_mcp.server import create_server
from best_practices_mcp.validation import validate_draft


@pytest.mark.parametrize("section", [*LEVELS, "choose_section"])
@pytest.mark.parametrize("draft", [{}, {"description_good_status": "N/A"}])
def test_explicit_document_needs_only_section(section, draft):
    arguments = {"section": section, "draft": draft}
    Draft202012Validator(input_schema("validate_draft")).validate(arguments)
    assert "project_id" not in validate_input("validate_draft", arguments).model_dump()
    # Optional null arguments retain the existing omitted-value convention.
    assert (
        "project_id"
        not in validate_input("validate_draft", arguments | {"project_id": None}).model_dump()
    )
    result = validate_draft(None, section, draft)
    validate_output("validate_draft", result)
    assert result["project_id"] is None
    assert result["identity"] == {
        "association": "unassociated",
        "id_check": "absent",
        "repo_check": "not_checked",
    }
    associated = validate_draft(123, section, draft)
    for key in ("findings", "checked_criteria", "skipped_criteria", "warnings"):
        assert result[key] == associated[key]


@pytest.mark.parametrize(
    "arguments",
    [
        {"section": "passing"},
        {"section": "passing", "draft": None},
        {"draft": {}},
        {"section": "passing", "draft": {}, "project_id": 0},
        {"section": "passing", "draft": {}, "project_id": False},
    ],
)
def test_document_or_stored_project_is_required_in_both_contracts(arguments):
    with pytest.raises(ValidationError):
        validate_input("validate_draft", arguments)
    with pytest.raises(SchemaValidationError):
        Draft202012Validator(input_schema("validate_draft")).validate(arguments)


def test_embedded_id_is_provenance_not_an_implicit_target():
    draft = {"id": 456, "repo_url": "https://example.org/project", "name": "Example"}
    result = validate_draft(None, "passing", draft)
    validate_output("validate_draft", result)
    assert result["project_id"] is None
    assert result["identity"] == {
        "association": "unassociated",
        "id_check": "not_checked",
        "repo_check": "not_checked",
    }
    assert validate_draft(456, "passing", draft)["identity"]["id_check"] == "matched"
    with pytest.raises(DomainError) as error:
        validate_draft(123, "passing", draft)
    assert error.value.code == "project_mismatch"


@pytest.mark.parametrize("identifier", [None, False, "123", 0, -1, 1.5])
def test_unassociated_document_still_rejects_malformed_embedded_id(identifier):
    with pytest.raises(DomainError) as error:
        validate_draft(None, "passing", {"id": identifier})
    assert error.value.code == "project_identity_unresolved"


def test_unassociated_validation_never_reads_or_writes_storage_or_http(tmp_path):
    root = tmp_path / "untouched"

    def deny_http():
        raise AssertionError("HTTP must not be used")

    server = create_server(data_root=root, http_factory=deny_http)
    server.storage.read = AsyncMock(side_effect=AssertionError("No draft lookup"))
    server.storage.update = AsyncMock(side_effect=AssertionError("No draft write"))

    async def exercise():
        for draft in ({}, {"id": 123, "description_good_status": "N/A"}):
            result = await server.call_tool(
                "validate_draft", {"section": "passing", "draft": draft}
            )
            assert not result.is_error, result
            assert result.structured_content["project_id"] is None
        # Omitting both selectors is an input error, not a guessed local project.
        invalid = await server.call_tool("validate_draft", {"section": "passing"})
        assert invalid.structured_content["error"]["code"] == "invalid_arguments"
        # A document ID never substitutes for the explicit transfer target.
        proposal = await server.call_tool(
            "prepare_update_url", {"section": "passing", "draft": {"id": 123}}
        )
        assert proposal.structured_content["error"]["code"] == "invalid_arguments"

    asyncio.run(exercise())
    server.storage.read.assert_not_called()
    server.storage.update.assert_not_called()
    assert not root.exists()


def test_projectless_validation_over_stdio(tmp_path):
    root = tmp_path / "untouched"
    fixture = Path(__file__).parent / "fixtures/read_server.py"

    async def exercise():
        parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(fixture.resolve())],
            cwd=tmp_path,
            env={"BESTPRACTICES_DATA_DIR": str(root)},
        )
        async with asyncio.timeout(20), Client(parameters) as client:
            for section in ("passing", "choose_section"):
                result = await client.call_tool(
                    "validate_draft",
                    {"section": section, "draft": {"description_good_status": "N/A"}},
                )
                assert not result.is_error, result
                payload = result.structured_content
                Draft202012Validator(output_schema("validate_draft")).validate(payload)
                assert json.loads(result.content[0].text) == payload
                assert payload["project_id"] is None
                assert payload["draft_source"] == {"kind": "explicit", "location": None}
                assert payload["findings"]
            invalid = await client.call_tool("validate_draft", {"section": "passing"})
            assert invalid.is_error
            assert invalid.structured_content["error"]["code"] == "invalid_arguments"

    asyncio.run(exercise())
    assert not root.exists()
