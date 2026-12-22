# Product repositories

This is the shared directory for the [Words](https://github.com/aspose-words-mcp), [TeX](https://github.com/aspose-tex-mcp), [Cells](https://github.com/aspose-cells-mcp), and [Total](https://github.com/aspose-total-mcp) organizations. Repository listings and server README entry points were checked on 2026-12-21. Availability here does not establish live deployment or indexed content readiness.

## Plugins, servers, and clients

A **plugin** extracts product documentation/API reference and can supply retrieval policies. A **server** pins the engine and plugins and provides configuration and setup/ingestion helpers. A **client** configures an assistant to consume a running server. Start at the server README for its current setup, ingestion, and client instructions; file layouts differ between repositories.

| Product | Platform | Plugin | Server / setup | Copilot client |
| --- | --- | --- | --- | --- |
| Words | .NET | [net-plugin](https://github.com/aspose-words-mcp/net-plugin) | [net-server](https://github.com/aspose-words-mcp/net-server) | [net-client-copilot-agent](https://github.com/aspose-words-mcp/net-client-copilot-agent) |
| Words | C++ | [cpp-plugin](https://github.com/aspose-words-mcp/cpp-plugin) | [cpp-server](https://github.com/aspose-words-mcp/cpp-server) | [cpp-client-copilot-agent](https://github.com/aspose-words-mcp/cpp-client-copilot-agent) |
| Words | Java | [java-plugin](https://github.com/aspose-words-mcp/java-plugin) | [java-server](https://github.com/aspose-words-mcp/java-server) | [java-client-copilot-agent](https://github.com/aspose-words-mcp/java-client-copilot-agent) |
| TeX | .NET | [net-plugin](https://github.com/aspose-tex-mcp/net-plugin) | [net-server](https://github.com/aspose-tex-mcp/net-server) | [net-client-copilot-agent](https://github.com/aspose-tex-mcp/net-client-copilot-agent) |
| TeX | C++ | [cpp-plugin](https://github.com/aspose-tex-mcp/cpp-plugin) | [cpp-server](https://github.com/aspose-tex-mcp/cpp-server) | [cpp-client-copilot-agent](https://github.com/aspose-tex-mcp/cpp-client-copilot-agent) |
| TeX | Java | [java-plugin](https://github.com/aspose-tex-mcp/java-plugin) | [java-server](https://github.com/aspose-tex-mcp/java-server) | [java-client-copilot-agent](https://github.com/aspose-tex-mcp/java-client-copilot-agent) |
| Cells | .NET | [net-plugin](https://github.com/aspose-cells-mcp/net-plugin) | [net-server](https://github.com/aspose-cells-mcp/net-server) | Not verified in organization listing |
| Cells | C++ | [cpp-plugin](https://github.com/aspose-cells-mcp/cpp-plugin) | [cpp-server](https://github.com/aspose-cells-mcp/cpp-server) | Not verified in organization listing |
| Cells | Java | [java-plugin](https://github.com/aspose-cells-mcp/java-plugin) | [java-server](https://github.com/aspose-cells-mcp/java-server) | Not verified in organization listing |
| Total | .NET | Member plugins; no Total extractor | [net-server](https://github.com/aspose-total-mcp/net-server) | Use the server client guide |
| Total | C++ | Member plugins; no Total extractor | [cpp-server](https://github.com/aspose-total-mcp/cpp-server) | Use the server client guide |
| Total | Java | Member plugins; no Total extractor | [java-server](https://github.com/aspose-total-mcp/java-server) | Use the server client guide |

Cells client links mentioned by some companion READMEs were not verified in the organization listing, so no client URL is asserted here. A generic MCP client can use the server's documented connection settings.

## Total composition and component pins

The Total/.NET deployment registers Words, TeX, and Cells in its deployment catalog. The C++ and Java Total server READMEs reviewed on 2026-12-21 describe Words and TeX for those platforms. Consult each server's current catalog and pinned revision for actual membership.

The .NET expansion is a [deployment composition change](https://github.com/aspose-total-mcp/net-server/pull/1), not a change to the engine's built-in defaults. Without a product catalog, the engine still defaults to Words and TeX. Cells has individual routes on all three platforms; adding it to another Total deployment requires an explicit composition change. See the [engine composition rules](../MCP-SERVER.md#total-composition).

On the updated Total/.NET deployment, an unfiltered call returns three product groups; `product_id=aspose.cells` selects Cells alone. Clients must not assume two groups. A merged configuration does not establish live availability: the deployment must update its pins, publish Cells content, restart with the catalog, and validate retrieved citations. See the [Total/.NET rollout guide](https://github.com/aspose-total-mcp/net-server/blob/main/docs/public-release.md#cells-rollout-and-rollback).

Server repositories pin component commits. A merge into engine `main` does not update those pins or deploy a server. Review and validate the server's component updates separately. Setup and fixture checks do not download all source corpora, provision stores, or prove successful publication.

## Source repositories

Use the selected plugin manifest and server ingestion guide to choose paths, branches, language subsets, and example caches. Do not assume that every source repository uses `main`.

| Product | Documentation | API reference | Additional source |
| --- | --- | --- | --- |
| Words | [docs](https://github.com/aspose-words-mcp/docs) | [reference](https://github.com/aspose-words-mcp/reference) | — |
| TeX | [docs](https://github.com/aspose-tex-mcp/docs) | [reference](https://github.com/aspose-tex-mcp/reference) | — |
| Cells | [docs](https://github.com/aspose-cells-mcp/docs) | [reference](https://github.com/aspose-cells-mcp/reference) | [reference-python-net](https://github.com/aspose-cells-mcp/reference-python-net) |

Source repository availability does not add an engine endpoint or register a plugin. For custom deployments, follow [external-plugin integration](engine-only.md).
