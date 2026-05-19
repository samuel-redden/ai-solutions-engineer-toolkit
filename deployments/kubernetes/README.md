# Kubernetes deployments

Kustomize-based manifests for the API service.

## Layout

```
base/                 # the deployment, service, kustomization
overlays/             # per-environment patches (dev / staging / prod)
  prod-patch.yaml     # replica count, resources, pinned image
```

## Apply

```bash
# base only (dev-ish)
kubectl apply -k deployments/kubernetes/base

# with a production overlay (create overlays/prod/kustomization.yaml first)
kubectl apply -k deployments/kubernetes/overlays/prod
```

## Security baseline (already wired into `base/`)

- `runAsNonRoot`, non-root UID, `seccompProfile: RuntimeDefault`.
- `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`,
  all Linux capabilities dropped.
- Liveness + readiness probes on `/health`.

These are the defaults a client security review expects. Overlays may scale
and re-resource; they should not relax the security context.

## Secrets

No `Secret` manifest with real values is ever committed. Wire secrets per
cluster via the external-secrets operator, sealed-secrets, or the cloud
provider's secret manager — see `security/secrets-management/`.
