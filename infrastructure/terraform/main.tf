terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "FORGE-AI"
      Environment = var.environment
      ManagedBy   = "Terraform"
      CostCenter  = "Student-Free-Tier"
    }
  }
}

# Cost-Conscious S3 Bucket for Artifacts
resource "aws_s3_bucket" "forge_artifacts" {
  bucket        = var.s3_bucket_name
  force_destroy = false
}

resource "aws_s3_bucket_lifecycle_configuration" "forge_artifacts_lifecycle" {
  bucket = aws_s3_bucket.forge_artifacts.id

  rule {
    id     = "expire-scratch-and-transition"
    status = "Enabled"

    expiration {
      days = 30
    }
  }
}

# Cost-Conscious Standard SQS Queue with DLQ
resource "aws_sqs_queue" "forge_jobs_dlq" {
  name                      = "forge-agent-jobs-dlq"
  message_retention_seconds = 1209600 # 14 days
}

resource "aws_sqs_queue" "forge_jobs" {
  name                       = "forge-agent-jobs"
  delay_seconds              = 0
  max_message_size           = 262144
  message_retention_seconds  = 345600
  receive_wait_time_seconds  = 10
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.forge_jobs_dlq.arn
    maxReceiveCount     = 3
  })
}
