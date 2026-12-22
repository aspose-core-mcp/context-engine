# Documentation

Start with the guide for your task. Product-specific commands belong in the linked server or plugin repository; this repository documents shared engine behavior.

| Audience / task | Start here | Next |
| --- | --- | --- |
| Client user | [Product repositories](product-repositories.md) | [MCP endpoints and tools](../MCP-SERVER.md) |
| Engine contributor | [Quick start](../quick-start-guide.md) | [Contributing](../CONTRIBUTING.md), [architecture](architecture.md) |
| Deployment operator | [Deployment](../DEPLOYMENT.md) | [Linux VM](linux-vm-deployment.md), [Helm](../infra/helm/adcs/README.md), [observability](../infra/observability/README.md) |
| Plugin author / integrator | [External plugins](engine-only.md) | [Plugin contracts](product-platform-plugins.md), [verification](plugin-evaluation-verification.md) |

## Operations and reference

- [MCP reference](../MCP-SERVER.md): authoritative route matrix, tool surface, scope rules, and client access model.
- [Product directory](product-repositories.md): verified plugin, server, client, and source repository links.
- [Scripts](../scripts/README.md): commands and maintenance utilities, including the legacy source-registry workflow.
- [Backup and restore](../infra/runbooks/dr-backup-restore.md) and [incident response](../infra/runbooks/incident-response-playbooks.md).
- [RBAC and audit](rbac-and-audit.md), [secrets handling](secrets-handling.md), [data protection](data-protection-and-pii.md), and [multi-tenancy](multi-tenancy.md).
- [Security reporting](../SECURITY.md) and [public-release preparation](public-release.md).

## Design and historical material

[Architecture decisions](adr/README.md) retain their recorded status; inclusion here does not mark a proposed decision accepted. [Orchestration boundaries](orchestration-boundaries.md), [quality-loop design](quality-loop.md), and [plugin workflow examination](plugin-workflow-examination.md) provide implementation context.

The [showcase](showcase/README.md) and [coverage matrix](test-coverage-matrix.md) retain historical examples and verification records. Their claims are not evidence of current hosted availability or a newly configured deployment's retrieval quality. Use current checks and actual citations for acceptance.

## Keeping documentation current

Keep product repository links in the directory and route details in the MCP reference; link to those pages from task guides. Retain existing document paths when possible. When adding routes, update the endpoint matrix and deployment ingress configuration as appropriate.

Run `make docs-check` before submitting changes. It checks Markdown files in the repository root, `docs/`, and `infra/` for local link targets, Markdown heading anchors, trailing whitespace, and unclosed fences, and compares the MCP endpoint table with registered GET/POST routes. External URLs, HTML anchors, and product deployments require separate verification.
