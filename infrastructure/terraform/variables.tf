variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS region for deployment"
}

variable "environment" {
  type        = string
  default     = "dev"
  description = "Deployment environment"
}

variable "s3_bucket_name" {
  type        = string
  default     = "forge-artifacts-dev-bucket"
  description = "S3 bucket for FORGE artifacts"
}
