# Security

| Practice | Implementation |
|---|---|
| Static analysis | CodeQL (Python, TypeScript, Actions) on every push and weekly |
| Secret scanning | gitleaks on full history; GitHub secret scanning |
| Dependencies | Dependabot (pip, npm, Actions, Docker); pip-audit and npm audit |
| Supply chain | SBOM (SPDX) for every release image |
| Least privilege | Workflows declare minimal `permissions`; containers run non-root, read-only |
| Authentication | Signed tokens with issuer and audience checks; RBAC; SCIM deprovisioning |
| Input handling | XML parsed with `defusedxml`; strict validation on every field |
| No secrets in code | `JWT_SECRET` from the environment (Key Vault in Azure, Secret in Kubernetes); refuses to start in production without it |

Report a vulnerability privately - see `SECURITY.md` in the repository.

<!-- SPDX-License-Identifier: MIT -->
