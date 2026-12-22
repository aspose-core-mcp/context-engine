# External plugins and engine integration

> **Recommended ingestion workflow for new deployments**
>
> Use an external product plugin and the `adcs-platform-ingest` commands in this guide. The plugin manifest defines its source repositories and extraction settings, and an optional retrieval profile supplies product-specific retrieval policies. Choose a published product deployment below, or register a plugin in your own engine deployment.
>
> The built-in source-registry/submodule workflow is **legacy**, retained for existing deployments. Its `config/source-repositories.yaml`, JSON counterpart, and source entries in `.gitmodules` are separate from plugin manifests; editing those files does not update a plugin's source configuration. The legacy label does not announce removal or a change in support. See the [legacy source-registry tools](../scripts/README.md#sources--registry-legacy-workflow).

The default `config/product-platform-plugins.json` is intentionally empty. Plugins and compositions are deployed separately. This guide is the entry point for the standalone engine; older combined-repository examples may refer to bundled plugins that are no longer present.

## Choose a deployment or plugin

Choose a platform and product in the [product directory](product-repositories.md). Server repositories supply their own catalogs and setup/ingestion wrappers; use those guides for their workspace, interpreter, source, and example-cache paths. The shared engine's empty default catalog needs no changes.

For a custom deployment, use the manual registration example below. Keep member ingestion workspaces separate where manifests use the same relative source paths. Optional retrieval profiles are declared by the selected plugin, not inferred from the product name.

Use a pinned checkout of a plugin implementing `adcs.extraction.v1`. Install its interpreter dependencies in its own environment and prepare source repositories and any Gist cache according to that plugin's guide.

The engine catalog loader does not clone repositories or install packages. Source paths in a plugin manifest are relative to the ingestion workspace, not to the catalog.

## Optional: register a manifest with an existing engine

For a custom engine deployment, a deployment-specific catalog can contain:

```json
{
  "plugins": ["/absolute/path/to/net-plugin/plugin.json"],
  "compositions": []
}
```

Manifest paths may be absolute or relative to the catalog file. Add compositions only after registering all their members. Keep the checked-in default empty; use a deployment-specific catalog for your installation.

## Validate and publish

For the standalone Words example, activate the engine environment and replace all `/absolute/path/to/` values:

```sh
adcs-platform-ingest aspose.words.net \
  --catalog /absolute/path/to/catalog.json \
  --workspace /absolute/path/to/net-plugin \
  --python /absolute/path/to/net-plugin/.venv/bin/python
```

For TeX, use `aspose.tex.net` and the paths to your TeX plugin checkout and interpreter. For either product, prepare sources and Gist examples according to its plugin guide first.

Without `--stage` or `--publish`, the CLI validates extraction; it can still write operation/review metadata. `--stage` writes review staging. `--publish` explicitly publishes through configured runtime stores. These modes are mutually exclusive. Use `--source-kind docs` or `--source-kind apiref` to select one source; the default is both.

Configure backing stores and embeddings before publication. After validation succeeds, repeat the invocation with `--publish` when you intend to update published data. `--enqueue` submits durable jobs; inspect them with `--job-status OPERATION_ID` using the same workspace. See `adcs-platform-ingest --help` for the implemented options.

## Total composition

Total servers in the [product directory](product-repositories.md) supply deployment-specific compositions. For a custom .NET deployment, register both member plugin manifests and a composition file such as:

```json
{
  "composition_id": "aspose.total.net",
  "language": "net",
  "members": ["aspose.words.net", "aspose.tex.net"],
  "owns_sources": false
}
```

For C++ or Java, use `aspose.total.cpp` / `cpp` or `aspose.total.java` / `java` and member plugin IDs for that same platform. Cells can be added explicitly when its plugin is registered; it is not a built-in Total member.

Composition paths resolve relative to the catalog. Ingest Words and TeX independently into the runtime stores used by serving; do not invoke ingestion for `aspose.total.net`. The composition groups retrieval scopes without creating a third corpus. Use separate workspaces to preserve each plugin's source paths and operation state.

## Configure serving

- `ADCS_RETRIEVAL_PLUGIN_CATALOG`: absolute path to the deployment catalog from which optional retrieval profiles are loaded.
- `ADCS_PRODUCT_PLUGIN_CATALOG`: catalog used for composition configuration by the compatibility MCP scopes.

A plugin with no declared retrieval profile uses default engine retrieval behavior. Check the selected plugin manifest; profile availability differs by platform. A missing optional profile is not a registration failure.

Set both explicitly to the intended deployment catalog when using these features. Restart services after changing configuration. For containers, the catalog, plugin manifest and optional profile files, source checkout, and interpreter paths must be valid inside the relevant containers; host paths are not automatically available there.

An empty catalog does not disable compatibility routes or erase indexed data. Without an explicit product catalog, Total defaults to Words and TeX for each platform. With a catalog configured, a missing composition produces an empty Total group. Plugin registration does not dynamically create new HTTP routes.

## Validation boundaries

`tests/test_engine_only_catalog.py` exercises empty startup and external registration without product implementations. Product integration suites may skip when external plugins are absent. Run those suites with your pinned plugins and validate actual retrieved citations before releasing a product deployment.

## Product endpoints

Use the [MCP reference](../MCP-SERVER.md#product-endpoints) for the complete route and identity matrix across .NET, C++, and Java, including Cells. Individual endpoints enforce product/language scope. Publish the corresponding content separately and configure deployment ingress to expose the intended paths.
