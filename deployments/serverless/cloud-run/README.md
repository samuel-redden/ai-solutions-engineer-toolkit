# Google Cloud Run deployment

Cloud Run is the path of least resistance for the FastAPI service on GCP: it
runs the **same container** as `deployments/docker/api-service/`, scales to
zero, and bills per request. No Kubernetes to operate.

## Why Cloud Run over Lambda for this workload

- Runs the existing container image unchanged — no handler rewrite.
- No 29s API Gateway ceiling; configure a request timeout up to 60 minutes,
  which comfortably covers long model calls.
- Scale-to-zero keeps idle cost at zero, like Lambda.

## Deploy

```bash
# Build and push the image
gcloud builds submit --tag REGION-docker.pkg.dev/PROJECT/ai/api .

# Deploy
gcloud run deploy ai-api \
  --image REGION-docker.pkg.dev/PROJECT/ai/api \
  --region REGION \
  --no-allow-unauthenticated \
  --set-secrets ANTHROPIC_API_KEY=anthropic-key:latest \
  --timeout 300 \
  --cpu 1 --memory 512Mi \
  --min-instances 0 --max-instances 10
```

## Notes

- `--no-allow-unauthenticated` by default — front it with IAP or an API
  gateway rather than exposing it open.
- Secrets via `--set-secrets` from Secret Manager — never `--set-env-vars`
  for credentials.
- `--min-instances 1` removes cold starts at the cost of always-on billing;
  decide per engagement based on the latency requirement.
