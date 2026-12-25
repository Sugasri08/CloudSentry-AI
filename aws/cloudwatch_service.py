import os
import time
import boto3
from botocore.exceptions import BotoCoreError, ClientError

REGION = os.getenv("AWS_REGION", "ap-south-1")
LOG_GROUP = os.getenv("CLOUDWATCH_LOG_GROUP", "/aws/lambda/cloudsentry-demo-api")

def fetch_recent_logs(minutes=120, limit=200):
    if minutes < 1 or minutes > 10080:
        raise ValueError("minutes must be between 1 and 10080")
    client = boto3.client("logs", region_name=REGION)
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - minutes * 60 * 1000
    events, token = [], None
    try:
        while len(events) < limit:
            args = {"logGroupName": LOG_GROUP, "startTime": start_ms,
                    "endTime": end_ms, "limit": min(10000, limit-len(events))}
            if token:
                args["nextToken"] = token
            response = client.filter_log_events(**args)
            events.extend(response.get("events", []))
            new_token = response.get("nextToken")
            if not new_token or new_token == token:
                break
            token = new_token
        return [{"timestamp": e.get("timestamp"), "message": e.get("message", ""),
                 "event_id": e.get("eventId", "")} for e in events[:limit]]
    except (ClientError, BotoCoreError) as exc:
        raise RuntimeError(f"CloudWatch retrieval failed: {exc}") from exc
