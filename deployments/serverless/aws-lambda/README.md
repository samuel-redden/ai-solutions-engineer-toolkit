# AWS Lambda deployment

RAG query as a serverless function. `handler.py` is the entry point.

## When to use serverless here

Good for spiky, low-baseline traffic — pay per invocation, not for idle. Less
good for steady high throughput (a long-running container is cheaper) or
hard low-latency SLAs (cold starts).

## Deploy options

1. **Container image** — reuse `deployments/docker/api-service/Dockerfile` as
   a base, swap the CMD for the Lambda runtime interface. Best when deps are
   heavy (they usually are here).
2. **SAM / Serverless Framework** — zip-based; fine if the dependency set is
   small.

## Things to get right

| Concern      | Action |
|--------------|--------|
| Cold starts  | Lean package; provisioned concurrency for latency-sensitive paths. |
| Timeout      | Set above the model's worst-case latency; mind the API Gateway 29s cap. |
| Secrets      | AWS Secrets Manager or KMS-encrypted env vars — never plaintext. |
| State        | No local disk persistence — point `CostTracker` at CloudWatch/DynamoDB. |
| Egress       | If in a VPC, the function needs a NAT path to reach model APIs — see `security/network-policies/`. |
