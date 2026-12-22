# Deployment

Choose a deployment model, configure the engine, then register and publish external product content. This checkout supplies no hosted endpoint, credentials, prepared corpus, or live indexes.

| Model | Entry point |
| --- | --- |
| Local development | [Quick start](quick-start-guide.md), `docker-compose.integration.yml` |
| Single Linux VM | [VM setup](docs/linux-vm-deployment.md), `docker-compose.vm.yml` |
| Kubernetes | Templates and runbooks in `infra/` |

## Runtime requirements

The supplied stack uses PostgreSQL, Valkey, RabbitMQ, Qdrant, and OpenSearch. Configure the corresponding connection settings, engine API credentials, hashing secret, and an embedding provider/model through the appropriate environment template. Keep the embedding model compatible with your indexes; changing it can require reindexing.

The admin UI is optional and has its own frontend environment configuration. Engine health and empty catalog tests do not establish that product content has been published.

## External plugins

Follow [external-plugin integration](docs/engine-only.md). Container deployments need explicit mounts or image provisioning for the deployment catalog and the external plugin's manifest, optional retrieval profile, interpreter, sources, and Gist cache. The engine images do not bundle product plugins. Ensure API and worker processes see the catalog/profile paths they use.

Choose a product/platform in the [product directory](docs/product-repositories.md), then follow its server's setup and ingestion guide. Those repositories supply pinned components and registration catalogs; use their actual workspace layouts and retrieval-profile declarations rather than assuming all plugins behave alike. Keep the shared engine catalog empty.

Total uses shared runtime stores but ingests each member independently. Separate workspaces prevent source-path collisions. Total owns no corpus; see [composition configuration](docs/engine-only.md#total-composition) and the [scope reference](MCP-SERVER.md#total-composition).

The optional `docker-compose.cpp-local.yml` is a local C++ development template. It maps PostgreSQL to local port 15432 and the API to 8080. Configure its paths and services for your installation; it does not install external plugins or publish their content.

## Expose the API

Configure TLS, exposed paths, and any gateway authentication for your environment. The engine does not enforce API-key authentication on standard MCP HTTP routes; `ADCS_API_KEY` protects the admin API. If access to MCP must be authenticated, enforce it in your reverse proxy or gateway and configure clients accordingly. See the [MCP access model](MCP-SERVER.md#access-model). Preserve MCP request headers and route paths; SSE requires streaming without proxy response buffering. The VM template binds the API to loopback by default. Do not expose the backing databases directly as part of the client setup.

Verify `/healthz`, MCP initialization through your configured access layer, and real retrieval results with citations after publication. Check the ingress paths explicitly: an engine route may exist without being exposed by a deployment. Use your own deployment URL in clients. Historical operational records and sample URLs elsewhere are not a hosted-service commitment.

## Operations

Retain source revisions, plugin revisions, prepared example cache provenance, and ingestion operation IDs with release records. Use the existing `infra/` runbooks for backup, monitoring, and recovery; validate them against your selected deployment. Do not reuse operation IDs or credentials from another environment.
