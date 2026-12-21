"""Cells/Java MCP endpoint: route-selected scope, isolated from other products and platforms."""
from __future__ import annotations

from unittest.mock import Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from adcs.api.apiref_symbol_query import ApiRefSymbolService
from adcs.api.mcp_gateway import router
from adcs.indexing.apiref_symbol_store import (
    ApiRefScope,
    ApiRefSymbol,
    InMemoryApiRefSymbolStore,
)
from adcs.mcp.tool_gateway import MCPToolGateway

ENDPOINT = "/cells/java/mcp/v1/streamable-http"
TEX_JAVA_ENDPOINT = "/tex/java/mcp/v1/streamable-http"
WORDS_JAVA_ENDPOINT = "/words/java/mcp/v1/streamable-http"
TOTAL_JAVA_ENDPOINT = "/total/java/mcp/v1/streamable-http"
TOOLS = {
    "resolve_product": {},
    "query_docs": {"query": "Workbook"},
    "get_symbol_doc": {"symbol_fqn": "com.aspose.cells.Workbook"},
    "list_breaking_changes": {"from_version": "26.1", "to_version": "26.11"},
    "list_latest_release_features": {},
    "aspose_lookup": {"query": "Workbook"},
    "get_symbol": {"symbol_fqn": "Workbook"},
    "list_members": {"parent_fqn": "Workbook"},
    "search_symbols": {"query": "Workbook"},
}


def _store():
    store = InMemoryApiRefSymbolStore()
    for language, fqn in (("java", "com.aspose.cells.Workbook"),
                          ("net", "Aspose.Cells.Workbook")):
        package = fqn.rsplit(".", 1)[0]
        snapshot = f"cells-{language}"
        store.upsert_symbols([
            ApiRefSymbol(
                snapshot_id=snapshot, product="aspose.cells", language=language,
                version="26.11", locale="en", kind="class", member_fqn=fqn, name="Workbook",
                parent_fqn=package, signature=f"public class Workbook /*{language}*/",
                summary="Represents a root object to create an Excel spreadsheet.",
                canonical_url=f"https://reference.aspose.com/cells/{language}/workbook/",
                is_deprecated=False, payload={},
            ),
            ApiRefSymbol(
                snapshot_id=snapshot, product="aspose.cells", language=language,
                version="26.11", locale="en", kind="method", member_fqn=f"{fqn}.save",
                name="save", parent_fqn=fqn, signature=f"save /*{language}*/",
                summary="Saves the workbook to the disk.",
                canonical_url=f"https://reference.aspose.com/cells/{language}/workbook/",
                is_deprecated=False, payload={},
            ),
        ])
        store.flip_active_snapshot(
            scope=ApiRefScope(product="aspose.cells", language=language, version="26.11"),
            snapshot_id=snapshot,
        )
    return store


def _client(public=None, store=None):
    app = FastAPI()
    app.include_router(router)
    service = ApiRefSymbolService(store=store) if store is not None else None
    app.state.apiref_symbol_service = service
    app.state.mcp_tool_gateway = MCPToolGateway(
        public_query_service=public if public is not None else Mock(),
        apiref_symbol_service=service,
        supported_revisions=("2025-11-25",), primary_revision="2025-11-25",
    )
    return TestClient(app)


def _rpc(client, method, params=None, path=ENDPOINT):
    response = client.post(path, json={
        "jsonrpc": "2.0", "id": 1, "method": method, "params": params or {},
    })
    assert response.status_code == 200
    return response.json()


def _call(client, name, arguments, path=ENDPOINT):
    return _rpc(client, "tools/call", {"name": name, "arguments": arguments}, path=path)


def test_initialize_and_manifest_are_fixed_to_cells_java():
    client = _client(store=_store())
    initialized = _rpc(client, "initialize")["result"]
    assert initialized["serverInfo"]["name"] == "aspose-cells-java-mcp"
    for tool in _rpc(client, "tools/list")["result"]["tools"]:
        schema = tool["inputSchema"]
        assert schema["properties"]["product_id"]["enum"] == ["aspose.cells"]
        assert schema["properties"]["language"]["enum"] == ["java"]
    content = _call(client, "resolve_product", {"query": "Aspose.Cells for .NET"})
    assert content["result"]["structuredContent"]["language"] == "java"
    assert "get" in client.app.openapi()["paths"][ENDPOINT]


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("override", [
    {"language": "net"}, {"language": "C#"}, {"language": "cpp"},
    {"product_id": "aspose.words"}, {"product_id": "aspose.tex"}, {"product_id": "aspose.total"},
])
def test_scope_overrides_are_rejected_before_retrieval(tool, override):
    public = Mock()
    result = _call(_client(public, _store()), tool, {**TOOLS[tool], **override})
    assert result["error"]["code"] == -32602
    assert not public.mock_calls


@pytest.mark.parametrize("product", ["aspose.cells", "Cells", "aspose cells"])
@pytest.mark.parametrize("language", ["java", "Java", "JVM"])
def test_product_and_java_aliases_are_accepted(product, language):
    content = _call(_client(store=_store()), "get_symbol", {
        "symbol_fqn": "com.aspose.cells.Workbook", "product_id": product, "language": language,
    })["result"]["structuredContent"]
    assert content["found"]


def test_structured_tools_return_only_java_and_resolve_partial_names():
    client = _client(store=_store())
    content = _call(client, "get_symbol", {"symbol_fqn": "Workbook.save"})
    overloads = content["result"]["structuredContent"]["overloads"]
    assert [o["signature"] for o in overloads] == ["save /*java*/"]
    members = _call(client, "list_members", {"parent_fqn": "com.aspose.cells.Workbook"})
    assert [m["signature"] for m in members["result"]["structuredContent"]["members"]] == [
        "save /*java*/"
    ]


def test_public_tools_receive_java_scope_without_language_fallback():
    public = Mock()
    public.query_docs.return_value.results = []
    public.query_docs.return_value.warnings = []
    public.query_docs.return_value.model_dump.return_value = {}
    assert "error" not in _call(_client(public), "query_docs", {"query": "excel to pdf"})
    kwargs = public.query_docs.call_args.kwargs
    assert (kwargs["request"].product_id, kwargs["request"].language) == ("aspose.cells", "java")
    assert kwargs["allow_language_fallback"] is False


@pytest.mark.parametrize("path", [WORDS_JAVA_ENDPOINT, TEX_JAVA_ENDPOINT])
def test_other_java_product_endpoints_cannot_reach_cells_content(path):
    content = _call(
        _client(store=_store()), "get_symbol",
        {"symbol_fqn": "com.aspose.cells.Workbook"}, path=path,
    )["result"]["structuredContent"]
    assert not content["found"]


def test_cells_is_not_a_built_in_total_java_member():
    # Deployments add Cells/Java through the catalog's aspose.total.java composition.
    result = _call(_client(store=_store()), "get_symbol",
                   {"symbol_fqn": "com.aspose.cells.Workbook", "product_id": "aspose.cells"},
                   path=TOTAL_JAVA_ENDPOINT)
    assert result["error"]["code"] == -32602
