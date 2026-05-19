# Secrets management

One flat rule: **a secret never appears in source code, a container image, a
log line, or version control.** Everything below is how to honor it.

## The hierarchy of where secrets live

| Context              | Where the secret lives |
|----------------------|------------------------|
| Local development    | `.env` (gitignored). Never committed. |
| CI                   | The CI provider's encrypted secret store. |
| AWS runtime          | AWS Secrets Manager / SSM Parameter Store (SecureString). |
| GCP runtime          | Secret Manager, referenced by Cloud Run / GKE. |
| Azure runtime        | Key Vault, referenced via managed identity. |
| Multi-cloud / on-prem| HashiCorp Vault. |
| Small teams          | Doppler — clean DX, syncs to all of the above. |

## Patterns

### Prefer identity over keys

The strongest pattern is no static secret at all. An IAM role (AWS), a service
account / workload identity (GCP/GKE), or a managed identity (Azure) lets the
workload authenticate by *what it is*, not by a key it holds. Use this for
Bedrock, Vertex, Azure OpenAI, and cloud resource access wherever possible.

### Fetch at runtime, never at build

Secrets are injected when the container starts (env from a Secret, a mounted
volume, a sidecar) — never baked into the image. An image is an artifact that
gets shared, scanned, and cached; treat it as public.

### Rotate, and assume breach

Every secret has a rotation plan. The model API keys created in
`deployments/terraform/main.tf` are rotatable without redeploying code because
the app reads them fresh from the secret manager.

### Scan continuously

`deployments/ci-cd/` runs `gitleaks` on every commit, full history. It is a
backstop for the rule above, not a substitute for following it.

## On an engagement

- Confirm where the client *already* manages secrets and use that — don't
  introduce a new system unless asked.
- The `.env.example` at the repo root documents every variable the code reads,
  with no values. That is the contract; the secret manager fills it.
