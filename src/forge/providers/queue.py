import json
import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from forge.core.config import settings

class JobQueue(ABC):
    @abstractmethod
    async def enqueue(self, queue_name: str, payload: Dict[str, Any]) -> str:
        """Enqueues job payload and returns job ID."""
        pass

    @abstractmethod
    async def dequeue(self, queue_name: str, timeout_seconds: int = 5) -> Optional[Dict[str, Any]]:
        """Dequeues next job payload."""
        pass

class LocalQueue(JobQueue):
    """In-memory & async task queue for zero-dependency local development."""
    def __init__(self):
        self.queues: Dict[str, asyncio.Queue] = {}

    def _get_queue(self, queue_name: str) -> asyncio.Queue:
        if queue_name not in self.queues:
            self.queues[queue_name] = asyncio.Queue()
        return self.queues[queue_name]

    async def enqueue(self, queue_name: str, payload: Dict[str, Any]) -> str:
        q = self._get_queue(queue_name)
        job_id = payload.get("run_id", f"job-{q.qsize() + 1}")
        await q.put(payload)
        return job_id

    async def dequeue(self, queue_name: str, timeout_seconds: int = 5) -> Optional[Dict[str, Any]]:
        q = self._get_queue(queue_name)
        try:
            return await asyncio.wait_for(q.get(), timeout=timeout_seconds)
        except asyncio.TimeoutError:
            return None

class SQSQueue(JobQueue):
    """AWS SQS Queue implementation for cloud deployment."""
    def __init__(self, queue_url: str = settings.AWS_SQS_QUEUE_URL, region: str = settings.AWS_REGION):
        self.queue_url = queue_url
        self.region = region
        try:
            import boto3
            self.sqs_client = boto3.client('sqs', region_name=region)
        except ImportError:
            self.sqs_client = None

    async def enqueue(self, queue_name: str, payload: Dict[str, Any]) -> str:
        if not self.sqs_client:
            raise RuntimeError("boto3 is required for SQSQueue provider")
        response = self.sqs_client.send_message(
            QueueUrl=self.queue_url or queue_name,
            MessageBody=json.dumps(payload)
        )
        return response.get("MessageId", "")

    async def dequeue(self, queue_name: str, timeout_seconds: int = 5) -> Optional[Dict[str, Any]]:
        if not self.sqs_client:
            raise RuntimeError("boto3 is required for SQSQueue provider")
        response = self.sqs_client.receive_message(
            QueueUrl=self.queue_url or queue_name,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=min(timeout_seconds, 20)
        )
        messages = response.get("Messages", [])
        if not messages:
            return None
        msg = messages[0]
        # Delete message from queue upon retrieval
        self.sqs_client.delete_message(
            QueueUrl=self.queue_url or queue_name,
            ReceiptHandle=msg["ReceiptHandle"]
        )
        return json.loads(msg["Body"])

_local_queue_instance = LocalQueue()

def get_queue_provider() -> JobQueue:
    if settings.QUEUE_PROVIDER == "sqs":
        return SQSQueue()
    return _local_queue_instance
