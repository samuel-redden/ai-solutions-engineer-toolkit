# Terraform — AI stack components

Infrastructure-as-code for the resources an AI workload commonly needs.

## Scope

`main.tf` is a **reference sketch**, not a turnkey stack. It provisions, with
the security posture each should ship with:

- A Secrets Manager secret for model API keys (value set out-of-band).
- A private, KMS-encrypted, versioned S3 bucket for the document corpus.
- A CloudWatch log group for audit logs with a retention period.

## Before using on an engagement

- [ ] Pin the provider version and any module versions.
- [ ] Configure a remote backend (S3 + DynamoDB lock) — never local state.
- [ ] Add the compute layer (ECS / EKS / Lambda) for the chosen deployment.
- [ ] Add networking — see `security/network-policies/` for egress control.
- [ ] Run `terraform plan` through review; never `apply` unreviewed.

## The principle

Every resource here is private and encrypted by default. Infrastructure is the
easiest place to get security right once and inherit it everywhere — and the
hardest place to retrofit it later.
