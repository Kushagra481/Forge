output "s3_bucket_arn" {
  value       = aws_s3_bucket.forge_artifacts.arn
  description = "ARN of the S3 artifacts bucket"
}

output "sqs_queue_url" {
  value       = aws_sqs_queue.forge_jobs.url
  description = "URL of the SQS agent jobs queue"
}

output "sqs_dlq_arn" {
  value       = aws_sqs_queue.forge_jobs_dlq.arn
  description = "ARN of the Dead-Letter Queue"
}
