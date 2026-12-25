
import os
import boto3
from datetime import datetime, timedelta, timezone

REGION = os.getenv("AWS_REGION", "ap-south-1")
LOG_GROUP = os.getenv(
    "CLOUDWATCH_LOG_GROUP",
    "/aws/lambda/cloudsentry-demo-api"
)
LAMBDA_FUNCTION = os.getenv(
    "LAMBDA_FUNCTION_NAME",
    "cloudsentry-demo-api"
)


def fetch_recent_logs(minutes=120, limit=200):
    client = boto3.client("logs", region_name=REGION)

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(minutes=minutes)

    response = client.filter_log_events(
        logGroupName=LOG_GROUP,
        startTime=int(start_time.timestamp() * 1000),
        endTime=int(end_time.timestamp() * 1000),
        limit=limit
    )

    return response.get("events", [])


def fetch_lambda_metrics(minutes=60):
    client = boto3.client("cloudwatch", region_name=REGION)

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(minutes=minutes)

    metric_names = [
        "Invocations",
        "Errors",
        "Throttles",
        "Duration"
    ]

    metrics = {}

    for name in metric_names:
        response = client.get_metric_statistics(
            Namespace="AWS/Lambda",
            MetricName=name,
            Dimensions=[
                {
                    "Name": "FunctionName",
                    "Value": LAMBDA_FUNCTION
                }
            ],
            StartTime=start_time,
            EndTime=end_time,
            Period=60,
            Statistics=["Average"] if name == "Duration"
            else ["Sum"]
        )

        datapoints = sorted(
            response.get("Datapoints", []),
            key=lambda point: point["Timestamp"]
        )

        metrics[name] = [
            {
                "timestamp": point["Timestamp"].isoformat(),
                "value": point[
                    "Average" if name == "Duration" else "Sum"
                ]
            }
            for point in datapoints
        ]

    return {
        "source": "AWS CloudWatch Metrics",
        "function": LAMBDA_FUNCTION,
        "region": REGION,
        "period_seconds": 60,
        "window_minutes": minutes,
        "metrics": metrics
    }
