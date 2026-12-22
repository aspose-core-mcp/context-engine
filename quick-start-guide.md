# Quick start

## Choose a starting point

Choose your product and platform from the [product directory](docs/product-repositories.md): Words, TeX, Cells, or Total for .NET, C++, or Java. Follow that server's setup, ingestion, and client instructions. Its pinned components and registration catalog do not automatically provision runtime stores or publish a corpus.

Continue below for shared-engine development or a custom deployment.

## Verify the engine checkout

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
PYTHONPATH=src python -m pytest -q tests/test_engine_only_catalog.py
```

No product plugin is registered by default. Start with the [external-plugin guide](docs/engine-only.md) when you are ready to ingest content.

## Local API development

From the activated environment:

```sh
cp .env.example .env.local
make infra-up
make run
```

Review and configure `.env.local` and the Compose environment before starting services. Run `make run-worker` in a separate activated terminal when using background ingestion. The API uses port 8080 by default; check `/healthz`. A healthy API can have empty indexes.

For containers on a Linux VM, use [deployment setup](docs/linux-vm-deployment.md). Do not use local development defaults as production credentials.

## Query published content

After plugin installation and publication, send requests to your configured endpoint. Configure client authentication according to [deployment guidance](DEPLOYMENT.md). Product-scoped MCP route details are documented in [MCP-SERVER.md](MCP-SERVER.md).

Use the selected server's client guide for product-specific configuration. Check an actual query and its citations after publication; successful initialization alone does not prove content is available.
