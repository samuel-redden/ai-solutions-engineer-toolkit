# Reference Terraform for common AI-stack components.
#
# This is a STARTING POINT, not a turnkey stack. It sketches the resources an
# AI workload typically needs and the security posture they should ship with.
# Adapt per engagement; pin provider and module versions before any real use.

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  # Use a remote backend in any real engagement so state is shared and locked.
  # backend "s3" { ... }
}

provider "aws" {
  region = var.region
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "project" {
  type        = string
  description = "Short project/engagement name, used as a resource prefix."
}

# --- Secrets ----------------------------------------------------------------
# Model API keys live in Secrets Manager, never in Terraform variables or
# state. Create the secret here; set its value out-of-band (CLI / console).
resource "aws_secretsmanager_secret" "model_keys" {
  name        = "${var.project}/model-api-keys"
  description = "Provider API keys for the AI workload."
}

# --- Document storage -------------------------------------------------------
# Private, encrypted, versioned bucket for the document corpus.
resource "aws_s3_bucket" "documents" {
  bucket = "${var.project}-ai-documents"
}

resource "aws_s3_bucket_public_access_block" "documents" {
  bucket                  = aws_s3_bucket.documents.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "documents" {
  bucket = aws_s3_bucket.documents.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
  }
}

resource "aws_s3_bucket_versioning" "documents" {
  bucket = aws_s3_bucket.documents.id
  versioning_configuration {
    status = "Enabled"
  }
}

# --- Audit logging ----------------------------------------------------------
# CloudWatch log group for application + audit logs. Retain for the period the
# client's compliance regime requires.
resource "aws_cloudwatch_log_group" "audit" {
  name              = "/${var.project}/audit"
  retention_in_days = 365
}

output "documents_bucket" {
  value = aws_s3_bucket.documents.id
}

output "model_keys_secret_arn" {
  value = aws_secretsmanager_secret.model_keys.arn
}
