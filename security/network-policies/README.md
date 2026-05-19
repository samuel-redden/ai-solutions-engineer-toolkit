# Network egress controls for AI workloads

An AI service is, by nature, a process that sends data to an external API.
That makes egress control the single most important network question: **where
is this workload allowed to send data, and what stops it sending data
anywhere else?**

## The threat

A compromised dependency, a prompt-injected agent, or a misconfigured loader
can attempt to exfiltrate the client's data. If the workload has unrestricted
outbound internet, nothing stops it. Egress control turns "send data anywhere"
into "send data to this short, known list."

## The pattern

1. **Default-deny outbound.** The workload's subnet/namespace denies all egress
   by default.
2. **Allowlist the model endpoints.** Permit exactly the provider API hostnames
   in use (`api.anthropic.com`, `api.openai.com`, the Bedrock/Vertex regional
   endpoints) — and nothing else.
3. **Keep internal traffic internal.** The vector store, database, and secret
   manager are reached over private networking, never the public internet.
4. **Force traffic through an egress proxy** where the client requires DLP
   inspection or a full audit of outbound payloads.

## Files

- `k8s-network-policy.yaml` — a default-deny + allowlist `NetworkPolicy`.

## Cloud equivalents

- **AWS** — security groups + a NAT with a domain allowlist, or AWS Network
  Firewall for hostname-based egress rules. VPC endpoints for Bedrock so that
  traffic never leaves AWS's network.
- **GCP** — VPC firewall egress rules + Cloud NAT; Private Service Connect for
  Vertex.
- **Azure** — NSGs + Azure Firewall application rules; Private Endpoints for
  Azure OpenAI.

## Review answer

> "The inference workload runs in a subnet with default-deny egress. It can
> reach only the model provider endpoints, over TLS, via an allowlist. The
> vector store and database are private. Outbound payloads are logged."

That sentence, backed by the policy file, is what a network security reviewer
wants to hear.
