# MCP interfaces and product endpoints

ADCS is a **Model Context Protocol (MCP) server**. AI IDEs and assistants — Claude Code,
Cursor, Claude Desktop, VS Code, Codex CLI, Qwen Code and any other MCP-compatible
client — connect to it to get versioned, citation-backed Aspose and GroupDocs
documentation in real time.

This page is a one-page locator: where the server lives in the code, which transports
and protocol revisions it supports, and which tools it exposes. For the project
overview, see [README.md](README.md).

Use the base URL of your own deployment. This checkout does not provide a hosted instance. Product content must be ingested separately; see [external-plugin setup](docs/engine-only.md).

## Server entry points

| Transport | Endpoint or command | Code |
|-----------|---------------------|------|
| Streamable HTTP | `/mcp/v1/streamable-http` | [`src/adcs/api/mcp_gateway.py`](src/adcs/api/mcp_gateway.py) |
| SSE | `/mcp/v1/sse/initialize`, `/mcp/v1/sse/tools/{tool_name}` | [`src/adcs/api/mcp_gateway.py`](src/adcs/api/mcp_gateway.py) |
| stdio (JSON-RPC over stdin/stdout) | `adcs-mcp-stdio` console script | [`src/adcs/mcp/stdio_server.py`](src/adcs/mcp/stdio_server.py) |

The HTTP transports are served by the API process (`make run`, the Docker images or the
Helm chart). All transports share one tool-dispatch core,
[`src/adcs/mcp/tool_gateway.py`](src/adcs/mcp/tool_gateway.py).

## Product endpoints

These are routes implemented by the engine, not a list of hosted services. Each supports GET (SSE) and POST (JSON-RPC). Choose a deployment from the [product directory](docs/product-repositories.md); its pinned engine, installed plugins, published data, and ingress determine what clients can actually use.

| Product | Platform | Streamable HTTP endpoint | MCP server identity |
| --- | --- | --- | --- |
| Words | .NET | `/words/net/mcp/v1/streamable-http` | `aspose-words-net-mcp` |
| TeX | .NET | `/tex/net/mcp/v1/streamable-http` | `aspose-tex-net-mcp` |
| Cells | .NET | `/cells/net/mcp/v1/streamable-http` | `aspose-cells-net-mcp` |
| Total | .NET | `/total/net/mcp/v1/streamable-http` | `aspose-total-net-mcp` |
| Words | C++ | `/words/cpp/mcp/v1/streamable-http` | `aspose-words-cpp-mcp` |
| TeX | C++ | `/tex/cpp/mcp/v1/streamable-http` | `aspose-tex-cpp-mcp` |
| Cells | C++ | `/cells/cpp/mcp/v1/streamable-http` | `aspose-cells-cpp-mcp` |
| Total | C++ | `/total/cpp/mcp/v1/streamable-http` | `aspose-total-cpp-mcp` |
| Words | Java | `/words/java/mcp/v1/streamable-http` | `aspose-words-java-mcp` |
| TeX | Java | `/tex/java/mcp/v1/streamable-http` | `aspose-tex-java-mcp` |
| Cells | Java | `/cells/java/mcp/v1/streamable-http` | `aspose-cells-java-mcp` |
| Total | Java | `/total/java/mcp/v1/streamable-http` | `aspose-total-java-mcp` |

Individual endpoints select product and language from the route, supply omitted scope arguments, and reject conflicting arguments. Scoped retrieval does not fall back to another language. The shared `/mcp/v1/streamable-http` endpoint retains its general-purpose selection behavior.

Canonical languages are `net`, `cpp`, and `java`. Accepted aliases include `C#`/`.NET`, `C++`, and `jvm`, respectively. See [scope definitions](src/adcs/mcp/product_scope.py) for the complete alias sets. Java API identities use packages such as `com.aspose.words.Document`; retrieval profiles accept preferred symbols under `<product>.` or `com.<product>.` while retaining product and exclusion validation.

### Total composition

Total is a serving group, not an extractor or a separate corpus. Omitting `product_id` queries members independently; specifying a member narrows the request. `aspose.total` is not a member filter. Unfiltered results are grouped by product in the selected language; selecting one member returns the normal single-product response.

Without `ADCS_PRODUCT_PLUGIN_CATALOG`, each Total route defaults to Words and TeX for its platform. With that catalog configured, membership comes from `aspose.total.net`, `aspose.total.cpp`, or `aspose.total.java`; a missing composition produces an empty group rather than restoring default members. Cells is not a built-in Total member. Register compatible member plugins and the composition explicitly when adding it.

Ingest and publish each member separately. An empty catalog does not remove individual routes or erase indexed data, and plugin registration does not create HTTP routes dynamically. See [plugin integration](docs/engine-only.md#total-composition).

## Custom JSON-RPC implementation — by design

ADCS implements the protocol directly over JSON-RPC and does not depend on the `mcp`,
`FastMCP` or `@modelcontextprotocol` SDKs:

- the tool surface is purpose-built for documentation retrieval — stable contracts rather
  than general-purpose dynamic capability discovery;
- the same dispatch core backs the REST API under `/v1/`, which keeps MCP and REST in
  functional parity;
- no MCP SDK dependency keeps the supply chain small.

Scanners that detect MCP servers by SDK imports will therefore not match this codebase;
the modules above are the server.

## Protocol revisions

| Revision | Notes |
|----------|-------|
| `2025-11-25` | Default primary revision in this engine |
| `2025-06-18` | Stable |
| `2024-11-05` | Backwards compatibility |

The revision is negotiated during the `initialize` handshake, with automatic fallback to
the nearest supported one — see
[`src/adcs/mcp/revision_negotiation.py`](src/adcs/mcp/revision_negotiation.py). The
supported set is configurable through `ADCS_MCP_SUPPORTED_REVISIONS`.

## Tools

Five core tools are always available:

| Tool | What it does | REST counterpart |
|------|--------------|------------------|
| `resolve_product` | Resolves a product name or alias to the canonical `product_id` and default SDK language. Call it first. | `POST /v1/products:resolve` |
| `query_docs` | Hybrid search over guides, how-to articles and API reference pages, filtered by product, language and version. | `POST /v1/docs:query` |
| `get_symbol_doc` | Exact signature, parameters, return type and examples for a class or method. | `POST /v1/symbols:get` |
| `list_breaking_changes` | Breaking API changes and deprecations between two versions. | `POST /v1/changes:list` |
| `list_latest_release_features` | New features, improvements and migration hints from the latest (or a given) release. | `POST /v1/releases:latest` |

Four more tools are backed by the structured API-reference symbol store in PostgreSQL.
Enable it with `APIREF_STRUCTURED_STORE_ENABLED=true`; when the service is not configured,
these tools are omitted from the advertised tool list. Direct calls cannot use an absent store:

| Tool | What it does | REST counterpart |
|------|--------------|------------------|
| `aspose_lookup` | One-shot lookup: a natural-language query returns grounded symbols with their signatures in a single call. | `POST /v1/symbols/structured:lookup` |
| `get_symbol` | All overloads of a fully qualified member, with signature, parameters, returns and examples. | `POST /v1/symbols/structured:get` |
| `list_members` | Direct members (methods, properties, fields, nested types) of a class or namespace. | `POST /v1/symbols/structured:members` |
| `search_symbols` | Prefix/fuzzy and full-text search over API symbols. | `POST /v1/symbols/structured:search` |

Tool names, descriptions and input schemas are declared in
[`src/adcs/api/mcp_gateway.py`](src/adcs/api/mcp_gateway.py). MCP and REST share the same
semantics and error model.

## Connecting a client

Claude Code:

```bash
claude mcp add --transport http aspose-docs https://YOUR_MCP_HOST/mcp/v1/streamable-http
```

Cursor (`.cursor/mcp.json`) and other clients that accept a JSON server list:

```json
{
  "mcpServers": {
    "aspose-docs": {
      "url": "https://YOUR_MCP_HOST/mcp/v1/streamable-http"
    }
  }
}
```

Replace `YOUR_MCP_HOST` with your deployment host and choose the route from the table above.
For local development, use `http://<host>:8080/mcp/v1/streamable-http`,
or run the stdio server locally with `"command": "adcs-mcp-stdio"`. The admin console's
**Integrations** page generates ready-to-paste configurations for several clients.

## Access model

The engine's standard MCP HTTP handlers do not enforce an API key. A deployment may add authentication at its reverse proxy or gateway; configure the client for that layer's requirements. `ADCS_API_KEY` is for the admin API, not a built-in MCP bearer token. Abuse protection is configured through `ADCS_ABUSE_GUARD_MODE`.

Standard MCP tools are read-only. Administrative writes use separate admin API authentication (`x-api-key`); the feature-flagged WebMCP write adapter also requires explicit confirmation. See [deployment access guidance](DEPLOYMENT.md#expose-the-api) and [RBAC](docs/rbac-and-audit.md).
