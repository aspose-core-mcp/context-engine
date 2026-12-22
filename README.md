# Aspose Context Engine

Shared ingestion, indexing, and retrieval infrastructure for documentation-backed AI assistants. The engine normalizes extracted content, builds searchable indexes, resolves API symbols, and serves citation-backed context through REST and MCP.

This repository contains the engine. External product plugins supply extraction and retrieval policies; server repositories pin and configure those components. The default catalog is empty, and no product corpus or published indexes are bundled.

[Documentation](docs/README.md) · [Quick start](quick-start-guide.md) · [Product repositories](docs/product-repositories.md) · [MCP reference](MCP-SERVER.md)

## Start here

| Goal | Guide |
| --- | --- |
| Use a Words, TeX, Cells, or Total server | Choose a platform in the [product directory](docs/product-repositories.md), then follow that server's setup and client instructions |
| Develop the shared engine | [Quick start](quick-start-guide.md) and [contributing](CONTRIBUTING.md) |
| Integrate an external plugin | [Plugin integration](docs/engine-only.md) and [extraction contracts](docs/product-platform-plugins.md) |
| Deploy and operate the engine | [Deployment](DEPLOYMENT.md) |
| Connect an MCP client | [Endpoints, tools, and access model](MCP-SERVER.md) |

## How the components fit together

```text
Source repositories → external extraction plugin → engine ingestion and indexes
                                                         ↓
AI client ← MCP / REST interface ← retrieval and API-symbol lookup
```

The engine provides hybrid dense/lexical retrieval, citation metadata, structured API lookup, snapshot publication, background jobs, and an optional admin UI. Results depend on configured stores, registered plugins, and published content.

Product routes cover Words, TeX, Cells, and Total for .NET, C++, and Java. The [endpoint reference](MCP-SERVER.md#product-endpoints) defines their scopes and Total composition behavior. A route's presence does not establish that its data is available or that a companion deployment has updated its engine pin.

## Developer setup

Use Python 3.12 or newer from the repository root:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
PYTHONPATH=src python -m pytest -q tests/test_engine_only_catalog.py
```

This checks empty-catalog behavior without downloading product sources. See [contributing](CONTRIBUTING.md) for broader checks. Do not recursively initialize legacy source submodules for the external-plugin workflow.

## Repository map

| Path | Responsibility |
| --- | --- |
| `src/adcs/plugins/` | Manifest loading, extraction contracts, ingestion CLI, queued jobs |
| `src/adcs/ingestion/`, `src/adcs/indexing/` | Normalization, staging, embeddings, publication |
| `src/adcs/retrieval/` | Retrieval planning, ranking, context packing |
| `src/adcs/api/`, `src/adcs/mcp/` | REST and MCP gateways |
| `src/adcs/worker/` | Background tasks |
| `config/` | Catalogs and runtime policies |
| `frontend/admin/` | Optional administration UI |
| `infra/` | Deployment templates and runbooks |
| `tests/` | Regression and integration tests |
| [docs/](docs/README.md) | Guides, reference material, and design records |

## Compatibility and provenance

New deployments should use [external plugins](docs/engine-only.md). The [source-registry/submodule workflow](scripts/README.md#sources--registry-legacy-workflow) remains for existing deployments. Its configuration is separate from plugin manifests.

An empty catalog does not disable routes or erase indexed data. Plugin installation does not dynamically register routes, download sources, or publish content. Some integration tests skip when external plugins are absent; engine tests do not establish live retrieval readiness.

The engine derives from the MIT-licensed Aspose Context Engine / ADCS project. Historical design and showcase records remain for provenance; they do not establish current product coverage or deployment status. This checkout supplies no hosted endpoint.

## License

[MIT](LICENSE) © Aspose Pty Ltd. Preserve existing attribution and bundled third-party notices. Source corpora and downloaded examples retain their upstream terms. Aspose and GroupDocs product names remain trademarks of their respective owners.
